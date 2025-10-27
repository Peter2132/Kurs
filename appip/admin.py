from django.contrib import admin
from .models import *

@admin.register(Roles)
class RolesAdmin(admin.ModelAdmin):
    list_display = ('id_role', 'role_name')

@admin.register(Users)
class UsersAdmin(admin.ModelAdmin):
    list_display = ('id_user', 'login', 'firstname', 'surname', 'role')

@admin.register(Developers)
class DevelopersAdmin(admin.ModelAdmin):
    list_display = ('id_developer', 'developers_name', 'country', 'founded_date')

@admin.register(Genres)
class GenresAdmin(admin.ModelAdmin):
    list_display = ('id_genre', 'genres_name')

@admin.register(Games)
class GamesAdmin(admin.ModelAdmin):
    list_display = ('id_game', 'title', 'release_date', 'price', 'developer', 'rating')

@admin.register(GameGenres)
class GameGenresAdmin(admin.ModelAdmin):
    list_display = ('id_gamegenres', 'game', 'genre')

@admin.register(SystemRequirements)
class SystemRequirementsAdmin(admin.ModelAdmin):
    list_display = ('id_systemrequirement', 'game', 'os_rec', 'memory_rec')

@admin.register(Reviews)
class ReviewsAdmin(admin.ModelAdmin):
    list_display = ('id_review', 'game', 'user', 'rating', 'created_at')

@admin.register(Wishlists)
class WishlistsAdmin(admin.ModelAdmin):
    list_display = ('id_wishlist', 'user', 'game')

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id_cart', 'user', 'game')

@admin.register(Orders)
class OrdersAdmin(admin.ModelAdmin):
    list_display = ('id_order', 'user', 'ordercreated_at', 'total_cost')

@admin.register(OrderItems)
class OrderItemsAdmin(admin.ModelAdmin):
    list_display = ('id_orderitem', 'order', 'game', 'price_at_time_of_purchase')