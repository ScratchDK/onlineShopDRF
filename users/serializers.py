from rest_framework import serializers
from django.utils.crypto import get_random_string
from .models import CustomUser
from .tasks import send_verification_email


class CustomUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = CustomUser
        fields = [
            'id', 'email', 'username', 'password',
            'phone_number', 'country', 'mailing_confirmation'
        ]

    def create(self, validated_data):
        password = validated_data.pop('password')

        # Генерируем токен подтверждения
        confirmation_token = get_random_string(64)

        user = CustomUser(
            **validated_data,
            email_confirmation_token=confirmation_token,
            is_active=False,  # Не активен до подтверждения
            is_verified=False
        )

        # Устанавливаем пароль (хеширование!), чтобы не хранить пароль в БД в открытом виде!
        # По умолчанию родительские метод так и сохраняет.
        user.set_password(password)
        user.save()

        return user


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = [
            'id', 'email', 'username', 'phone_number',
            'avatar', 'country', 'mailing_confirmation',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'email', 'created_at', 'updated_at']

# Уровни валидации:
# 1. Field-level (сериализатор)
# 2. Object-level (сериализатор)
# 3. Model.clean() (модель)
# 4. Model.constraints (БД)

# FastAPI/Pydantic: ВСЁ в схемах (один уровень)
# DRF: Много уровней, каждый со своей ролью
