from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from django.contrib.sessions.models import Session
from products.models import Product
from .models import Cart, CartItem
from .serializers import (
    CartSerializer, AddToCartSerializer,
    UpdateCartItemSerializer, RemoveCartItemSerializer
)


class CartViewSet(viewsets.GenericViewSet):
    """ViewSet для работы с корзиной"""
    serializer_class = CartSerializer
    permission_classes = [AllowAny]

    def get_cart(self, request):
        """Получить или создать корзину для текущего пользователя/сессии"""
        if request.user.is_authenticated:
            # Авторизованный пользователь — корзина привязана к user
            cart, created = Cart.objects.get_or_create(user=request.user)
        else:
            # Гость — корзина привязана к session_key
            session_key = request.session.session_key
            if not session_key:
                request.session.create()
                session_key = request.session.session_key
            cart, created = Cart.objects.get_or_create(session_key=session_key)
        return cart

    def list(self, request):
        """Получить содержимое корзины"""
        cart = self.get_cart(request)
        serializer = self.get_serializer(cart)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def add(self, request):
        """Добавить товар в корзину"""
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)  # raise_exception=True автоматически бросает ValidationError, который DRF превращает в HTTP 400 Bad Request с подробным описанием ошибок

        product_id = serializer.validated_data['product_id']
        quantity = serializer.validated_data['quantity']

        product = get_object_or_404(Product, id=product_id, is_active=True)

        # Проверка наличия на складе
        if product.stock < quantity:
            return Response(
                {"error": f"Недостаточно товара. В наличии: {product.stock}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart = self.get_cart(request)
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )

        if not created:
            # Если товар уже в корзине, увеличиваем количество
            if cart_item.quantity + quantity > product.stock:
                return Response(
                    {"error": f"Нельзя добавить больше {product.stock} шт."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            cart_item.quantity += quantity
            cart_item.save()

        return Response(
            {"message": f"{product.name} добавлен в корзину"},
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['post'])
    def update_item(self, request):
        """Обновить количество товара в корзине"""
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        item_id = serializer.validated_data['item_id']
        quantity = serializer.validated_data['quantity']

        cart = self.get_cart(request)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

        # Проверка наличия
        if cart_item.product.stock < quantity:
            return Response(
                {"error": f"Недостаточно товара. В наличии: {cart_item.product.stock}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item.quantity = quantity
        cart_item.save()

        return Response({"message": "Количество обновлено"})

    @action(detail=False, methods=['delete'])
    def remove_item(self, request):
        """Удалить товар из корзины"""
        serializer = RemoveCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        item_id = serializer.validated_data['item_id']

        cart = self.get_cart(request)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        cart_item.delete()

        return Response({"message": "Товар удален из корзины"}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['delete'])
    def clear(self, request):
        """Очистить всю корзину"""
        cart = self.get_cart(request)
        cart.items.all().delete()

        return Response({"message": "Корзина очищена"}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'])
    def merge(self, request):
        """Слияние гостевой корзины с корзиной пользователя (после логина)"""
        if not request.user.is_authenticated:
            return Response(
                {"error": "Только для авторизованных пользователей"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        session_key = request.data.get('session_key')
        if not session_key:
            return Response(
                {"error": "session_key обязателен"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            guest_cart = Cart.objects.get(session_key=session_key)
        except Cart.DoesNotExist:
            return Response({"message": "Гостевая корзина не найдена"})

        user_cart, _ = Cart.objects.get_or_create(user=request.user)

        # Переносим товары из гостевой корзины в пользовательскую
        for guest_item in guest_cart.items.all():
            cart_item, created = CartItem.objects.get_or_create(
                cart=user_cart,
                product=guest_item.product,
                defaults={'quantity': guest_item.quantity}
            )
            if not created:
                cart_item.quantity += guest_item.quantity
                cart_item.save()

        # Удаляем гостевую корзину
        guest_cart.delete()
        user_cart.save(update_fields=['updated_at'])

        return Response({"message": "Корзина объединена"})