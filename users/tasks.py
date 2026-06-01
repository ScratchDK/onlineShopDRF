from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import CustomUser


@shared_task
def send_verification_email(user_id, confirmation_token):
    """Отправка письма для подтверждения email"""
    try:
        user = CustomUser.objects.get(id=user_id)

        # Ссылка для подтверждения
        # verification_url = f"{settings.FRONTEND_URL}/confirm-email/{confirmation_token}"
        # Пока без фронта
        verification_url = f"{settings.SITE_URL}/api/auth/confirm-email/{confirmation_token}"

        subject = "Подтверждение регистрации"
        message = f"""
Здравствуйте, {user.email}!

Для завершения регистрации перейдите по ссылке:
{verification_url}

Если вы не регистрировались, проигнорируйте это письмо.

С уважением,
Команда проекта
        """

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return f"Verification email sent to {user.email}"

    except CustomUser.DoesNotExist:
        return f"User {user_id} not found"
