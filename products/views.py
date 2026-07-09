from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from django.db.models import Avg, Count, Q, F
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer, ProductListSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    """ViewSet для категорий (только чтение)"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = 'slug'  # это параметр, который указывает, по какому полю модели искать объект в URL вместо стандартного pk
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return super().get_queryset().annotate(
            products_count=Count('products', filter=Q(products__is_active=True))
        ).prefetch_related('children')  # Q потому что иначе Count не примет

    @action(detail=True, methods=['get'])
    def products(self, request, slug=None):
        """Получить все товары из категории"""
        category = self.get_object()
        products = category.products.filter(is_active=True)
        serializer = ProductListSerializer(products, many=True, context={'request': request})
        return Response(serializer.data)


class ProductViewSet(viewsets.ModelViewSet):
    """ViewSet для товаров"""
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category__slug', 'is_active', 'category__id']
    search_fields = ['name', 'description']
    ordering_fields = ['price', 'created_at', 'name']
    ordering = ['-created_at']
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """Аннотируем товары средним рейтингом и количеством отзывов"""
        queryset = super().get_queryset()

        # Добавляем аннотации для всех запросов
        if self.action == "list":
            queryset = queryset.annotate(
                avg_rating=Avg('reviews__rating'),
                reviews_cnt=Count('reviews')
            )

        return queryset

    def get_serializer_class(self):
        """Разные сериализаторы для списка и деталей"""
        if self.action == 'list':
            return ProductListSerializer
        return ProductSerializer

    def get_permissions(self):
        """Только админ может создавать/изменять/удалять товары"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticatedOrReadOnly()]

    @action(detail=False, methods=['get'])
    def popular(self, request):
        """Получить популярные товары (по заказам)"""
        # Временно просто последние 10 товаров
        products = self.get_queryset().filter(is_active=True)[:10]
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def discounted(self, request):
        """Получить товары со скидкой"""
        products = self.get_queryset().filter(
            is_active=True,
            discount_price__isnull=False
        ).exclude(discount_price__gte=F('price'))  # F ВСЕГДА происходит в БД
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)
