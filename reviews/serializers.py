from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'product', 'user', 'user_email', 'user_name',
            'rating', 'comment', 'created_at', 'updated_at', 'is_verified_purchase'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at', 'is_verified_purchase']


class ReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['product', 'rating', 'comment']

    def validate_product(self, value):
        """Проверка, что товар существует и активен"""
        if not value.is_active:
            raise serializers.ValidationError("Нельзя оставить отзыв на неактивный товар")
        return value

    def validate(self, data):
        """Проверка, что пользователь не оставлял отзыв на этот товар"""
        user = self.context['request'].user
        product = data['product']

        if Review.objects.filter(user=user, product=product).exists():
            raise serializers.ValidationError("Вы уже оставляли отзыв на этот товар")

        return data
