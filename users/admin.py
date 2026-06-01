from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'phone_number', 'country', 'is_active', 'mailing_confirmation')
    list_filter = ('country', 'is_active', 'mailing_confirmation', 'is_staff')
    search_fields = ('email', 'username', 'phone_number')

    fieldsets = UserAdmin.fieldsets + (
        ('Доп. информация', {
            'fields': ('phone_number', 'avatar', 'country', 'mailing_confirmation')
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2'),
        }),
    )  # форма создания нового пользователя
