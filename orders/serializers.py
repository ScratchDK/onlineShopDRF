from rest_framework import serializers
from .models import Order, OrderItem
from carts.models import Cart
from django.db import transaction
from products.models import Product


class OrderItemSerializer(serializers.ModelSerializer):
    """Сериализатор товара в заказе"""
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'product_price', 'quantity', 'total_price']


class OrderSerializer(serializers.ModelSerializer):
    """Сериализатор заказа"""
    items = OrderItemSerializer(many=True, read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'user', 'user_email', 'created_at', 'updated_at',
            'status', 'payment_status', 'full_name', 'phone', 'email',
            'address', 'city', 'postal_code', 'subtotal', 'discount',
            'delivery_price', 'total', 'comment', 'items'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'user']


class OrderCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания заказа"""

    class Meta:
        model = Order
        fields = [
            'full_name', 'phone', 'email', 'address',
            'city', 'postal_code', 'comment'
        ]

    @transaction.atomic
    def create(self, validated_data):
        user = self.context['request'].user

        # Получаем или создаем корзину пользователя (как было!)
        cart, created = Cart.objects.get_or_create(user=user)

        # Проверяем, есть ли товары
        if not cart.items.exists():
            raise serializers.ValidationError({"error": "Корзина пуста"})

        # 2. Загружаем товары из корзины с продуктами (оптимизация)
        cart_items = cart.items.select_related('product').all()

        # 3. Проверка остатков и подготовка данных
        order_items_data = []
        products_to_update = []
        subtotal = 0

        for cart_item in cart_items:
            product = cart_item.product

            # Проверка наличия на складе
            if cart_item.quantity > product.stock:
                raise serializers.ValidationError({
                    "error": f"Товара '{product.name}' недостаточно на складе. В наличии: {product.stock}"
                })

            # Получаем актуальную цену (с учетом скидок)
            price = product.get_current_price

            # Считаем сумму через Python (быстрее, чем агрегация в БД)
            subtotal += price * cart_item.quantity

            # Готовим объект OrderItem (пока без order, добавим позже)
            order_items_data.append(
                OrderItem(
                    # order=order,  # ← Пока пропускаем, добавим после создания заказа
                    product=product,
                    product_name=product.name,
                    product_price=price,
                    quantity=cart_item.quantity
                )
            )

            # Уменьшаем количество на складе (пока в памяти)
            product.stock -= cart_item.quantity
            products_to_update.append(product)

        # 4. Расчет финальных сумм
        discount = 0  # TODO: добавить логику скидок
        delivery_price = self._calculate_delivery_price(validated_data.get('city'), subtotal)
        total = subtotal - discount + delivery_price

        # 5. Создаем заказ
        order = Order.objects.create(
            user=user,
            subtotal=subtotal,
            discount=discount,
            delivery_price=delivery_price,
            total=total,
            **validated_data
        )

        # 6. Добавляем заказ в каждый OrderItem
        for item_data in order_items_data:
            item_data.order = order

        # 7. Сохраняем все OrderItem за 1 запрос
        OrderItem.objects.bulk_create(order_items_data)

        # 8. Обновляем склад за 1 запрос
        Product.objects.bulk_update(products_to_update, ['stock'])

        # 9. Очищаем корзину
        cart.items.all().delete()

        return order

    def _calculate_delivery_price(self, city, total):
        """
        Расчет стоимости доставки
        """
        # Бесплатная доставка от 3000 ₽
        if total >= 3000:
            return 0

        # Стоимость доставки по городам
        if city and city.lower() in ['москва', 'спб', 'казань', 'новосибирск']:
            return 300

        # Остальные города
        return 500
