from rest_framework import serializers
from .models import *

class RolesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Roles
        fields = '__all__'

class UsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = '__all__'

class DevelopersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Developers
        fields = '__all__'

class GenresSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genres
        fields = '__all__'

class GamesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Games
        fields = '__all__'

class GameGenresSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameGenres
        fields = '__all__'

class SystemRequirementsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemRequirements
        fields = '__all__'

class ReviewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reviews
        fields = '__all__'

class WishlistsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wishlists
        fields = '__all__'

class CartSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cart
        fields = '__all__'

class OrdersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Orders
        fields = '__all__'

class OrderItemsSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItems


class UserActivityLogSerializer(serializers.ModelSerializer):
    user_login = serializers.CharField(source='user.login', read_only=True)
    user_name = serializers.SerializerMethodField()
    action_display = serializers.CharField(source='get_action_display', read_only=True)

    class Meta:
        model = UserActivityLog
        fields = [
            'id_log', 'user', 'user_login', 'user_name', 'action', 'action_display',
            'description', 'ip_address', 'user_agent', 'created_at', 'additional_data'
        ]

    def get_user_name(self, obj):
        if obj.user:
            return f"{obj.user.firstname} {obj.user.surname}"
        return 'Анонимный пользователь'