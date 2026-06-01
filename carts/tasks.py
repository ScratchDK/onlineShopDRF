from celery import shared_task
from datetime import timedelta
from django.utils import timezone
from carts.models import Cart


@shared_task
def cleanup_guest_carts():
    """Удаляет гостевые корзины старше 30 дней"""
    threshold = timezone.now() - timedelta(days=30)

    # Удаляем корзины без пользователя и не обновлявшиеся 30 дней
    deleted = Cart.objects.filter(
        user__isnull=True,
        updated_at__lt=threshold
    ).delete()

    print(f"Deleted {deleted[0]} guest carts")
