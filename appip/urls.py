
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views


router = DefaultRouter()
router.register(r'roles', views.RolesViewSet)
router.register(r'users', views.UsersViewSet)
router.register(r'developers', views.DevelopersViewSet)
router.register(r'genres', views.GenresViewSet)
router.register(r'games', views.GamesViewSet)
router.register(r'gamegenres', views.GameGenresViewSet)
router.register(r'systemrequirements', views.SystemRequirementsViewSet)
router.register(r'reviews', views.ReviewsViewSet)
router.register(r'wishlists', views.WishlistsViewSet)
router.register(r'cart', views.CartViewSet)
router.register(r'orders', views.OrdersViewSet)
router.register(r'orderitems', views.OrderItemsViewSet)

# Добавьте эти маршруты для HTML-шаблонов
urlpatterns = [
    path('', views.home, name='home'),
    path('games/', views.games_list, name='games'),
    path('games/<int:game_id>/', views.game_detail, name='game_detail'),
    path('search/', views.search, name='search'),
    path('genres/', views.genres_list, name='genres'),
    path('genres/<int:genre_id>/', views.games_by_genre, name='games_by_genre'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/<int:game_id>/', views.game_detail, name='game_detail'),
    path('cart/', views.cart, name='cart'),
    path('orders/', views.orders, name='orders'),
    path('api/orders/create/', views.create_order, name='create_order'),
    path('profile/', views.profile, name='profile'),
    path('profile/update/', views.update_profile, name='update_profile'),
    path('profile/change-password/', views.change_password, name='change_password'),
    path('games/<int:game_id>/review/', views.add_review, name='add_review'),
    path('cart/', views.cart, name='cart'),
    path('api/wishlists/', views.toggle_wishlist_api, name='toggle_wishlist_api'),
    path('api/wishlists/<int:game_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('api/wishlists/', views.add_to_wishlist_api, name='add_to_wishlist_api'),
    path('api/cart/<int:game_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('orders/receipt/<int:order_id>/', views.download_receipt, name='download_receipt'),
    # В urls.py добавить этот маршрут
    path('password-reset/', views.password_reset_request, name='password_reset'),
    # В urls.py добавить
    path('password-reset/confirm/', views.password_reset_confirm, name='password_reset_confirm'),
    # Админ-панель
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/users/', views.admin_users, name='admin_users'),
    path('admin-panel/games/', views.admin_games, name='admin_games'),
    path('admin-panel/genres/', views.admin_genres, name='admin_genres'),
    path('admin-panel/reviews/', views.admin_reviews, name='admin_reviews'),
    path('admin-panel/orders/', views.admin_orders, name='admin_orders'),
    path('admin-panel/developers/', views.admin_developers, name='admin_developers'),
    path('admin-panel/system-requirements/', views.admin_system_requirements, name='admin_system_requirements'),
    path('admin-panel/wishlists/', views.admin_wishlists, name='admin_wishlists'),
    path('admin-panel/carts/', views.admin_carts, name='admin_carts'),
    path('admin-panel/logs/', views.admin_logs, name='admin_logs'),
    path('admin-panel/backup/', views.admin_backup, name='admin_backup'),
    path('admin-panel/backup/download/<str:filename>/', views.download_backup, name='download_backup'),
    path('admin-panel/backup/create/', views.create_backup_api, name='create_backup_api'),

    # Отзывы
    path('game/<int:game_id>/review/', views.add_review, name='add_review'),
    path('review/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    
    # API для отзывов - исправленные маршруты
    path('api/reviews/<int:review_id>/update/', views.update_review_api, name='update_review_api'),
    path('api/reviews/<int:review_id>/delete/', views.delete_review_api, name='delete_review_api'),
    

    
    path('admin-panel/activation-keys/', views.admin_activation_keys, name='admin_activation_keys'),
    
    # API маршруты
    path('api/', include(router.urls)),
    
]

