from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product_name', 'product_price', 'quantity']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'full_name', 'status', 'payment_status', 'total', 'created_at']
    list_filter = ['status', 'payment_status', 'created_at']
    search_fields = ['id', 'user__email', 'full_name', 'phone']
    readonly_fields = ['created_at', 'updated_at', 'subtotal', 'discount', 'delivery_price', 'total']
    inlines = [OrderItemInline]

    fieldsets = (
        ('Информация о заказе', {
            'fields': ('user', 'status', 'payment_status')
        }),
        ('Данные покупателя', {
            'fields': ('full_name', 'phone', 'email', 'address', 'city', 'postal_code')
        }),
        ('Финансы', {
            'fields': ('subtotal', 'discount', 'delivery_price', 'total')
        }),
        ('Дополнительно', {
            'fields': ('comment', 'created_at', 'updated_at')
        }),
    )

    actions = ['mark_as_processing', 'mark_as_shipped', 'mark_as_delivered']  # Просто кнопки выбора в админке

    def mark_as_processing(self, request, queryset):
        updated = queryset.update(status='processing')  # Меняем поле status объекта модели
        self.message_user(request, f'{updated} заказ(ов) отмечен как "В обработке"')

    mark_as_processing.short_description = "Отметить как 'В обработке'"

    def mark_as_shipped(self, request, queryset):
        queryset.update(status='shipped')

    mark_as_shipped.short_description = "Отметить как 'Отправлен'"

    def mark_as_delivered(self, request, queryset):
        queryset.update(status='delivered')

    mark_as_delivered.short_description = "Отметить как 'Доставлен'"
