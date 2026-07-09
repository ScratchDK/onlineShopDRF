from django.contrib import admin
from .models import Category, Product, ProductImage


# Работает только с ForeignKey
class ProductImageInline(admin.TabularInline):  # встраивание связанных моделей
    model = ProductImage
    extra = 1  # Сколько пустых форм для добавления новых объектов будет показано по умолчанию
    fields = ['image', 'alt_text', 'is_main']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'parent', 'created_at']
    list_filter = ['parent', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'discount_price', 'stock', 'category', 'is_active', 'created_at']
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}  # автоматическое заполнение slug
    readonly_fields = ['created_at', 'updated_at']
    inlines = [ProductImageInline]
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'description', 'category', 'image')
        }),
        ('Цены и наличие', {
            'fields': ('price', 'discount_price', 'stock')
        }),
        ('Статус', {
            'fields': ('is_active',)
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)  # Свернуть по умолчанию
        }),
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'alt_text', 'is_main', 'uploaded_at']
    list_filter = ['is_main', 'uploaded_at']