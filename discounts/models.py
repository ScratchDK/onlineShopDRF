from django.db import models
from django.utils import timezone


class PromoCode(models.Model):
    """Промокод на скидку"""
    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(
        max_length=10,
        choices=[('percentage', 'Процент'), ('fixed', 'Фиксированная')],
        default='percentage'
    )
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_to = models.DateTimeField()
    used_count = models.PositiveIntegerField(default=0)
    max_uses = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    def is_valid(self):
        now = timezone.now()
        return (self.is_active and
                self.valid_from <= now <= self.valid_to and
                self.used_count < self.max_uses)
