from rest_framework import serializers
from .models import Category, Product, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор категории"""
    children = serializers.SerializerMethodField()  # ищет метод по имени
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'parent', 'children', 'product_count', 'created_at']
        read_only_fields = ['id', 'slug', 'created_at']

    def get_children(self, obj):
        """Возвращает дочерние категории"""
        if obj.children.exists():
            return CategorySerializer(obj.children.all(), many=True).data
            # Проблема N+1, prefetch_related во views get_queryset, предварительно загружает все связанные объекты одним запросом
            # и сохраняет их в кеше, чтобы при обращении к obj.children.all() не делать новые запросы к БД.
        return []

    def get_product_count(self, obj):
        """Возвращает количество товаров в категории"""
        if hasattr(obj, 'products_count'):
            return obj.products_count
        return obj.products.filter(is_active=True).count()


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'is_main']


class ProductSerializer(serializers.ModelSerializer):
    """Сериализатор товара"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    current_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    additional_images = ProductImageSerializer(many=True, read_only=True)  # ← images → additional_images

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'price', 'discount_price', 'current_price',
            'category', 'category_name', 'category_slug', 'stock', 'image', 'additional_images',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at', 'current_price']


class ProductListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка товаров (упрощенный)"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    current_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    average_rating = serializers.SerializerMethodField()
    reviews_count = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'current_price', 'price', 'discount_price',
            'category', 'category_name', 'image', 'stock', 'is_active',
            'average_rating', 'reviews_count'
        ]
