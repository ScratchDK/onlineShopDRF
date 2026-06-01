from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta
from orders.models import Order
from products.models import Product
from .models import ProductView


class DashboardStatsView(APIView):
    """Статистика для админ-панели"""
    permission_classes = [IsAdminUser]

    def get(self, request):
        today = timezone.now().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)

        # Заказы
        total_orders = Order.objects.count()
        today_orders = Order.objects.filter(created_at__date=today).count()
        week_orders = Order.objects.filter(created_at__date__gte=week_ago).count()

        # Выручка
        total_revenue = Order.objects.filter(status='delivered').aggregate(Sum('total'))['total__sum'] or 0
        today_revenue = Order.objects.filter(created_at__date=today, status='delivered').aggregate(Sum('total'))[
                            'total__sum'] or 0

        # Товары
        total_products = Product.objects.count()
        out_of_stock = Product.objects.filter(stock=0).count()

        # Просмотры
        total_views = ProductView.objects.count()
        popular_products = Product.objects.annotate(
            views_count=Count('views')
        ).order_by('-views_count')[:5]

        return Response({
            'orders': {
                'total': total_orders,
                'today': today_orders,
                'week': week_orders,
            },
            'revenue': {
                'total': str(total_revenue),
                'today': str(today_revenue),
            },
            'products': {
                'total': total_products,
                'out_of_stock': out_of_stock,
            },
            'views': {
                'total': total_views,
            },
            'popular_products': [
                {'id': p.id, 'name': p.name, 'views': p.views_count}
                for p in popular_products
            ],
        })
