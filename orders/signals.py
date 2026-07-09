from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order
from .tasks import send_order_confirmation_email, send_order_notification_to_admin


@receiver(post_save, sender=Order)
def send_order_notifications(sender, instance, created, **kwargs):
    """
    Отправляет уведомления после создания заказа.
    Триггер: post_save (после сохранения заказа в БД)
    Условие: created == True (заказ только что создан)
    """
    if created:
        send_order_confirmation_email.delay(instance.id)
        send_order_notification_to_admin.delay(instance.id)
