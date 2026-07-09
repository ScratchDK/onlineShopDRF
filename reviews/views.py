from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Avg
from .models import Review
from .serializers import ReviewSerializer, ReviewCreateSerializer
from products.models import Product


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet для отзывов"""
    queryset = Review.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        if self.action == 'create':
            return ReviewCreateSerializer
        return ReviewSerializer

    def get_queryset(self):
        """Фильтрация отзывов по товару"""
        queryset = Review.objects.all()
        product_id = self.request.query_params.get('product')
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        return queryset

    def perform_create(self, serializer):
        """При создании отзыва проверяем, покупал ли пользователь товар"""
        user = self.request.user
        product = serializer.validated_data['product']

        # Проверка: покупал ли пользователь этот товар?
        from orders.models import Order, OrderItem
        has_purchased = OrderItem.objects.filter(
            order__user=user,
            order__status='delivered',
            product=product
        ).exists()

        serializer.save(
            user=user,
            is_verified_purchase=has_purchased
        )

    @action(detail=False, methods=['get'])
    def my_reviews(self, request):
        """Отзывы текущего пользователя"""
        reviews = self.get_queryset().filter(user=request.user)
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
