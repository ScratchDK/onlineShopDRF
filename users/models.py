from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.core.validators import RegexValidator


class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email обязателен")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    COUNTRIES_CHOICES = [
        ("Russia", "Россия"),
        ("Belarus", "Беларусь"),
        ("Kazakhstan", "Казахстан"),
        ("Armenia", "Армения"),
    ]

    username = models.CharField(
        max_length=150,
        unique=True,
        blank=True,
        null=True,
        verbose_name="Имя пользователя"
    )

    email = models.EmailField(unique=True, verbose_name="Электронная почта")

    email_confirmation_token = models.CharField(
        max_length=64,
        blank=True,
        null=True,
        verbose_name="Токен подтверждения"
    )

    phone_number = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        validators=[RegexValidator(r'^\+?1?\d{9,15}$', 'Введите корректный номер телефона')],
        verbose_name="Номер телефона"
    )

    avatar = models.ImageField(
        upload_to='users/avatars/%Y/%m/%d/',
        blank=True,
        null=True,
        verbose_name="Аватар"
    )

    country = models.CharField(
        max_length=20,
        choices=COUNTRIES_CHOICES,
        blank=True,
        verbose_name="Страна"
    )

    mailing_confirmation = models.BooleanField(
        default=False,
        verbose_name="Согласие на рассылку"
    )

    # Поля для аудита
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    # is_verified = models.BooleanField(default=False, verbose_name="Email подтвержден") - не нужно, используем is_active
    is_active = models.BooleanField(default=False)
    is_premium = models.BooleanField(default=False, verbose_name="Премиум-пользователь")

    objects = CustomUserManager()

    # Аутентификация по email
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ['-date_joined']

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        # Автоматически генерируем username, если он пустой
        if not self.username and self.email:
            base_username = self.email.split('@')[0]
            username = base_username
            counter = 1  # Защита от разных доменов по типу: @mail, @gmail, @inbox и т.д.
            while CustomUser.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
            self.username = username
        super().save(*args, **kwargs)  # Вызываем родительский метод для сохранения изменений
