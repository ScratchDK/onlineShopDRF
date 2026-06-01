from django.db import models
from django.conf import settings
from products.models import Product


class Review(models.Model):
    """Отзыв на товар"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)  # Только купившие могут оставить

    class Meta:
        unique_together = ['product', 'user']  # Один отзыв на товар от пользователя
