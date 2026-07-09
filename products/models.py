from django.db import models
from django.db.models import Avg
from django.utils.text import slugify  # преобразует строку, чтобы она содержала только латинские буквы, цифры, дефисы и подчеркивания, удаляя или заменяя всё остальное


class Category(models.Model):
    """Категория товаров"""
    name = models.CharField(max_length=100, unique=True, verbose_name="Название")
    slug = models.SlugField(max_length=100, unique=True, blank=True, verbose_name="Slug")
    description = models.TextField(blank=True, verbose_name="Описание")
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name="Изображение")
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='children',
        verbose_name="Родительская категория"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    """Товар"""
    name = models.CharField(max_length=200, verbose_name="Название")
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name="Slug")
    description = models.TextField(verbose_name="Описание")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    discount_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        blank=True, null=True,
        verbose_name="Цена со скидкой"
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name="Категория"
    )
    stock = models.PositiveIntegerField(default=0, verbose_name="Количество на складе")
    image = models.ImageField(blank=True, upload_to='products/%Y/%m/%d/', verbose_name="Главное изображение")
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    @property
    def average_rating(self):
        if hasattr(self, 'avg_rating'):
            avg = self.avg_rating
            return round(avg, 1) if avg is not None else 0
        avg = self.reviews.aggregate(Avg('rating'))['rating__avg']  # aggregate - медленно, мно запросов к БД
        return round(avg, 1) if avg else 0

    @property
    def reviews_count(self):
        if hasattr(self, 'reviews_cnt'):
            return self.reviews_cnt
        return self.reviews.count()

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    def get_current_price(self, user=None, promo_code=None):
        """ Возвращает цену с учетом всех скидок. Например:
        user: Пользователь (для персональных скидок)
        promo_code: Промокод (для скидок по промокоду)
        """
        price = self.price

        # Скидка товара
        if self.discount_price and self.discount_price < price:
            price = self.discount_price

        # Скидка по промокоду
        if promo_code:
            price = price * (1 - promo_code.discount_percent / 100)

        # Скидка для премиум-пользователей
        if user and hasattr(user, 'is_premium') and user.is_premium:
            price = price * 0.95  # 5% скидка

        return round(price, 2)  # Округляем до 2 знаков

    @property
    def current_price(self):
        """Актуальная цена (без учета промокодов и персональных скидок)"""
        return self.get_current_price()


class ProductImage(models.Model):
    """Дополнительные изображения товара"""
    product = models.ForeignKey(
        'Product',
        on_delete=models.CASCADE,
        related_name='additional_images',
        verbose_name="Товар"
    )
    image = models.ImageField(upload_to='products/gallery/%Y/%m/%d/', verbose_name="Изображение")
    alt_text = models.CharField(max_length=200, blank=True, verbose_name="Alt текст")
    is_main = models.BooleanField(default=False, verbose_name="Главное изображение")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата загрузки")

    class Meta:
        verbose_name = "Изображение товара"
        verbose_name_plural = "Изображения товаров"

    def __str__(self):
        return f"Image {self.id}"
