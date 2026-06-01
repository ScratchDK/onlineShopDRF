from django.urls import path
from .views import CustomUserCreateAPIView, ConfirmEmailAPIView, UserProfileAPIView

app_name = 'users'

urlpatterns = [
    path('register/', CustomUserCreateAPIView.as_view(), name='register'),
    path('confirm-email/<str:token>/', ConfirmEmailAPIView.as_view(), name='confirm-email'),
    path('profile/', UserProfileAPIView.as_view(), name='profile'),
]
