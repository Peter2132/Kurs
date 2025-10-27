from django.db import models

class Roles(models.Model):
    id_role = models.AutoField(primary_key=True)
    role_name = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = 'roles'
        
    def __str__(self):
        return self.role_name


class Users(models.Model):
    id_user = models.AutoField(primary_key=True)
    login = models.CharField(max_length=50, unique=True)
    password_hash = models.CharField(max_length=255)
    firstname = models.CharField(max_length=100)
    surname = models.CharField(max_length=100)
    role = models.ForeignKey(Roles, on_delete=models.CASCADE, db_column='role_id')

    class Meta:
        db_table = 'users'
        
    def __str__(self):
        return f"{self.firstname} {self.surname}"


class Developers(models.Model):
    id_developer = models.AutoField(primary_key=True)
    developers_name = models.CharField(max_length=255, unique=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    founded_date = models.DateField(blank=True, null=True)

    class Meta:
        db_table = 'developers'
        
    def __str__(self):
        return self.developers_name


class Genres(models.Model):
    id_genre = models.AutoField(primary_key=True)
    genres_name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = 'genres'
        
    def __str__(self):
        return self.genres_name


class Games(models.Model):
    id_game = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    release_date = models.DateField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    developer = models.ForeignKey(Developers, on_delete=models.CASCADE, db_column='developer_id')
    main_image_url = models.CharField(max_length=500, blank=True, null=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)

    class Meta:
        db_table = 'games'
    
    @property
    def genres(self):
        """Возвращает все жанры игры"""
        return Genres.objects.filter(gamegenres__game=self)

    @property
    def image_url(self):
        """Возвращает URL для изображения игры"""
        if self.main_image_url:
            # Просто добавляем путь к папке games
            return f'/media/games/{self.main_image_url}'
        return '/media/games/default.jpg'  # или другая картинка по умолчанию

    def __str__(self):
        return self.title


class GameGenres(models.Model):
    id_gamegenres = models.AutoField(primary_key=True)
    game = models.ForeignKey(Games, on_delete=models.CASCADE, db_column='game_id')
    genre = models.ForeignKey(Genres, on_delete=models.CASCADE, db_column='genre_id')

    class Meta:
        db_table = 'gamegenres'
        unique_together = (('game', 'genre'),)


class SystemRequirements(models.Model):
    id_systemrequirement = models.AutoField(primary_key=True)
    os_rec = models.CharField(max_length=255, blank=True, null=True)
    processor_rec = models.CharField(max_length=255, blank=True, null=True)
    memory_rec = models.CharField(max_length=100, blank=True, null=True)
    graphics_rec = models.CharField(max_length=255, blank=True, null=True)
    storage_rec = models.CharField(max_length=100, blank=True, null=True)
    game = models.OneToOneField(Games, on_delete=models.CASCADE, db_column='game_id')

    class Meta:
        db_table = 'systemrequirements'


class Reviews(models.Model):
    id_review = models.AutoField(primary_key=True)
    game = models.ForeignKey(Games, on_delete=models.CASCADE, db_column='game_id')
    user = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='user_id')
    rating = models.IntegerField()
    review_text = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reviews'
        unique_together = (('user', 'game'),)


class Wishlists(models.Model):
    id_wishlist = models.AutoField(primary_key=True)
    user = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='user_id')
    game = models.ForeignKey(Games, on_delete=models.CASCADE, db_column='game_id')
  

    class Meta:
        db_table = 'wishlists'
        unique_together = (('user', 'game'),)


class Cart(models.Model):
    id_cart = models.AutoField(primary_key=True)
    user = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='user_id')
    game = models.ForeignKey(Games, on_delete=models.CASCADE, db_column='game_id')

    class Meta:
        db_table = 'cart'
        unique_together = (('user', 'game'),)


class Orders(models.Model):
    id_order = models.AutoField(primary_key=True)
    user = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='user_id')
    ordercreated_at = models.DateTimeField(auto_now_add=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'orders'


class OrderItems(models.Model):
    id_orderitem = models.AutoField(primary_key=True)
    order = models.ForeignKey(Orders, on_delete=models.CASCADE, db_column='order_id')
    game = models.ForeignKey(Games, on_delete=models.CASCADE, db_column='game_id')
    price_at_time_of_purchase = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'orderitems'

class ActivationKeys(models.Model):
    id_key = models.AutoField(primary_key=True)
    game = models.ForeignKey(Games, on_delete=models.CASCADE, db_column='game_id')
    order_item = models.ForeignKey('OrderItems', on_delete=models.CASCADE, db_column='order_item_id')
    key_code = models.CharField(max_length=100, unique=True)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    activated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'activationkeys'

    def __str__(self):
        return f"{self.game.title} - {self.key_code}"

class UserActivityLog(models.Model):
    ACTION_CHOICES = [
        ('login', 'Вход в систему'),
        ('logout', 'Выход из системы'),
        ('register', 'Регистрация'),
        ('view_game', 'Просмотр игры'),
        ('add_to_cart', 'Добавление в корзину'),
        ('remove_from_cart', 'Удаление из корзины'),
        ('add_to_wishlist', 'Добавление в вишлист'),
        ('create_order', 'Создание заказа'),
        ('add_review', 'Добавление отзыва'),
        ('edit_review', 'Редактирование отзыва'),
        ('delete_review', 'Удаление отзыва'),
        ('update_profile', 'Обновление профиля'),
        ('change_password', 'Смена пароля'),
        ('download_receipt', 'Скачивание чека'),
        ('search', 'Поиск'),

    ]

    id_log = models.AutoField(primary_key=True)
    user = models.ForeignKey(Users, on_delete=models.CASCADE, db_column='user_id', null=True, blank=True)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    additional_data = models.JSONField(null=True, blank=True)  # Для хранения дополнительных данных

    class Meta:
        db_table = 'user_activity_logs'
        ordering = ['-created_at']

    def __str__(self):
        username = self.user.login if self.user else 'Анонимный пользователь'
        return f"{username} - {self.get_action_display()} - {self.created_at}"