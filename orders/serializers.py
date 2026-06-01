from rest_framework import serializers
from .models import Order, OrderItem
from django.shortcuts import get_object_or_404
from .tasks import send_order_confirmation_email, send_order_notification_to_admin
from carts.models import Cart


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

    def create(self, validated_data):
        user = self.context['request'].user

        # Получаем или создаем корзину пользователя
        cart, created = Cart.objects.get_or_create(user=user)

        if not cart.items.exists():
            raise serializers.ValidationError("Корзина пуста")

        # Расчет сумм
        subtotal = cart.total_price
        discount = 0  # TODO: добавить логику скидок
        delivery_price = 500  # Фиксированная стоимость доставки
        total = subtotal - discount + delivery_price

        # Создаем заказ
        order = Order.objects.create(
            user=user,
            subtotal=subtotal,
            discount=discount,
            delivery_price=delivery_price,
            total=total,
            **validated_data
        )

        # Переносим товары из корзины в заказ
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                product_name=cart_item.product.name,
                product_price=cart_item.product.current_price,
                quantity=cart_item.quantity
            )

        # Очищаем корзину (но не удаляем саму корзину)
        cart.items.all().delete()

        # Отправляем уведомления (асинхронно)
        send_order_confirmation_email.delay(order.id)
        send_order_notification_to_admin.delay(order.id)

        return order
