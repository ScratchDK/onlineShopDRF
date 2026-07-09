from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Order


@shared_task
def send_order_confirmation_email(order_id):
    """Отправка письма с подтверждением заказа ТОЛЬКО если нужно"""
    try:
        # С select_related (1 запрос к БД), а не 2 как в случае с order = Order.objects.get(id=order_id), user = order.user
        # order = Order.objects.select_related('user').get(id=order_id) - Возможная проблема в будущем при добавлении связей
        order = Order.objects.select_related('user').prefetch_related('items').get(id=order_id)  # Исправленная версия
        # SELECT * FROM orders
        # INNER JOIN users ON orders.user_id = users.id
        # WHERE orders.id = 1

        # ✅ Проверяем, нужно ли отправлять письмо
        if not should_send_email_notification(order):
            return f"Email not sent for order {order_id} - user opted out or is guest"

        # Формируем письмо
        items_list = "\n".join([
            f"- {item.product_name} x{item.quantity} = {item.total_price} ₽"
            for item in order.items.all()
        ])

        subject = f"Заказ #{order.id} подтвержден"
        message = f"""
Здравствуйте, {order.full_name}!

Ваш заказ #{order.id} успешно оформлен.

Состав заказа:
{items_list}

Сумма: {order.subtotal} ₽
Доставка: {order.delivery_price} ₽
Итого: {order.total} ₽

Статус: {order.get_status_display()}

Спасибо за покупку!
        """

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[order.email],
            fail_silently=False,
        )

        return f"Email sent for order {order_id}"

    except Order.DoesNotExist:
        return f"Order {order_id} not found"


def should_send_email_notification(order):
    """
    Проверяет, нужно ли отправлять email уведомление

    Правила:
    1. Гости (неавторизованные) — всегда отправляем (нет другого способа связи)
    2. Авторизованные пользователи:
       - Если email подтвержден и согласен на рассылку → отправляем
       - Если email подтвержден, но отказался от рассылки → НЕ отправляем
       - Если email НЕ подтвержден → отправляем (надо подтвердить)
    """
    user = order.user

    # Гость (не авторизован) — отправляем обязательно
    if not user or not user.is_authenticated:
        return True

    # Авторизованный пользователь
    # Если email подтвержден
    if user.is_active:
        # Отправляем только если согласен на рассылку
        return user.mailing_confirmation

    # Если email не подтвержден — отправляем (надо подтвердить)
    return True


@shared_task
def send_order_notification_to_admin(order_id):
    """Отправка уведомления админу в Telegram"""
    try:
        order = Order.objects.get(id=order_id)

        # TODO: Добавить отправку в Telegram
        # Для начала просто выведем в лог
        print(f"🔔 NEW ORDER #{order.id} from {order.full_name} - {order.total} ₽")

        # Позже добавим реальную отправку в Telegram:
        # send_telegram_message.delay(f"Новый заказ #{order.id} на сумму {order.total} ₽")

        return f"Admin notified for order {order_id}"
    except Order.DoesNotExist:
        return f"Order {order_id} not found"