from django.db import models
from django.conf import settings
from products.models import Product
from orders.models import Order


class ProductView(models.Model):
    """Просмотр товара"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='views')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    session_key = models.CharField(max_length=40, blank=True, null=True)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-viewed_at']


class UserActivity(models.Model):
    """Активность пользователя"""
    ACTIVITY_TYPES = [
        ('login', 'Вход'),
        ('logout', 'Выход'),
        ('add_to_cart', 'Добавление в корзину'),
        ('create_order', 'Создание заказа'),
        ('view_product', 'Просмотр товара'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "User activities"
