# Online Shop API

Интернет-магазин на Django REST Framework с JWT аутентификацией, корзиной, заказами и фоновыми задачами.

## 🚀 Технологии

- Django 6.0
- Django REST Framework
- JWT аутентификация
- PostgreSQL
- Redis / Celery
- Docker / Docker Compose
- Telegram бот (уведомления)

## 📋 Функционал

- ✅ Регистрация и аутентификация (JWT)
- ✅ Подтверждение email
- ✅ Управление профилем пользователя
- ✅ Категории и товары (CRUD)
- ✅ Корзина (гость + авторизованный)
- ✅ Оформление заказов
- ✅ Email уведомления (Celery)
- ✅ Telegram уведомления админу
- ✅ Swagger документация

## 🐳 Запуск через Docker

1. Клонировать репозиторий
    ```bash
    git clone https://github.com/your-username/onlineShopDRF.git
    cd onlineShopDRF

2. Создать файл .env на основе .env.example:
    ```bash
    cp .env.example .env

3. Запустить контейнеры
    ```bash
    docker-compose up --build -d
   
4. Применить миграции
    ```bash
    docker-compose exec web python manage.py migrate

5. Создать суперпользователя
    ```bash
    docker-compose exec web python manage.py createsuperuser

6. Остановить контейнеры
    ```bash
    docker-compose down

## 🌐 API Эндпоинты

| Method   | Endpoint                   | Description        |
|----------|----------------------------|--------------------|
| POST     | `/api/auth/register/`      | User registration  |
| POST     | `/api/auth/token/`         | Obtain JWT token   |
| POST     | `/api/auth/token/refresh/` | Refresh JWT token  |
| GET      | `/api/auth/profile/`       | User profile       |
| GET      | `/api/products/`           | List of products   |
| GET      | `/api/categories/`         | List of categories |
| GET/POST | `/api/cart/`               | Shopping cart      |
| POST     | `/api/orders/`             | Place order        | 

## 📚 Документация API

- Swagger UI: http://localhost:8000/swagger/
- ReDoc: http://localhost:8000/redoc/
- Админка: http://localhost:8000/admin/

## 📁 Структура проекта
```
onlineShopDRF/
├── config/              # Настройки проекта
├── users/               # Пользователи и аутентификация
├── products/            # Товары и категории
├── carts/               # Корзина
├── orders/              # Заказы
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env
```

## 📝 TODO (в процессе)

- Отзывы на товары
- Промокоды и скидки
- Панель аналитики для админа
- Экспорт заказов (CSV/PDF)
