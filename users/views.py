from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import CustomUser
from .serializers import CustomUserSerializer, UserProfileSerializer
from .tasks import send_verification_email


class CustomUserCreateAPIView(generics.CreateAPIView):
    serializer_class = CustomUserSerializer
    queryset = CustomUser.objects.all()
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)  # Выбросит исключение при ошибке

        # Создаем пользователя
        user = serializer.save()

        # Отправляем письмо
        send_verification_email.delay(user.id, user.email_confirmation_token)

        return Response(
            {
                "message": "Пользователь создан. Пожалуйста, подтвердите email.",
                "user_id": user.id,
                "email": user.email
            },
            status=status.HTTP_201_CREATED
        )


class UserProfileAPIView(APIView):
    """Получение и обновление профиля пользователя"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

    def patch(self, request):
        serializer = UserProfileSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ConfirmEmailAPIView(generics.GenericAPIView):
    """Подтверждение email по токену"""
    permission_classes = [AllowAny]

    def get(self, request, token):
        user = get_object_or_404(CustomUser, email_confirmation_token=token)

        # Активируем пользователя
        user.is_active = True
        user.email_confirmation_token = None  # Очищаем токен
        user.save()

        return Response(
            {"message": "Email успешно подтвержден. Теперь вы можете войти."},
            status=status.HTTP_200_OK
        )
