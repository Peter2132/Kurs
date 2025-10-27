import json
from django.utils import timezone
from ..models import UserActivityLog

class UserActivityLogger:
    @staticmethod
    def get_client_ip(request):
        """Получение IP адреса пользователя"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    @staticmethod
    def log_activity(request, action, description, additional_data=None):
        """Основной метод для логирования активности"""
        user_id = request.session.get('user_id')
        user = None
        if user_id:
            from ..models import Users
            try:
                user = Users.objects.get(id_user=user_id)
            except Users.DoesNotExist:
                pass

        # Создаем запись лога
        log_entry = UserActivityLog(
            user=user,
            action=action,
            description=description,
            ip_address=UserActivityLogger.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            additional_data=additional_data
        )
        log_entry.save()

    @staticmethod
    def log_login(request, user):
        """Логирование входа в систему"""
        description = f"Пользователь {user.login} вошел в систему"
        UserActivityLogger.log_activity(request, 'login', description)

    @staticmethod
    def log_logout(request):
        """Логирование выхода из системы"""
        user_login = request.session.get('user_login', 'Неизвестный пользователь')
        description = f"Пользователь {user_login} вышел из системы"
        UserActivityLogger.log_activity(request, 'logout', description)

    @staticmethod
    def log_register(request, user):
        """Логирование регистрации"""
        description = f"Зарегистрирован новый пользователь {user.login}"
        UserActivityLogger.log_activity(request, 'register', description)

    @staticmethod
    def log_view_game(request, game):
        """Логирование просмотра игры"""
        description = f"Просмотр игры: {game.title}"
        additional_data = {
            'game_id': game.id_game,
            'game_title': game.title
        }
        UserActivityLogger.log_activity(request, 'view_game', description, additional_data)

    @staticmethod
    def log_cart_action(request, game, action):
        """Логирование действий с корзиной"""
        description = f"{action} игры: {game.title}"
        additional_data = {
            'game_id': game.id_game,
            'game_title': game.title,
            'action': action
        }
        action_type = 'add_to_cart' if 'добавлен' in action else 'remove_from_cart'
        UserActivityLogger.log_activity(request, action_type, description, additional_data)

    @staticmethod
    def log_wishlist_action(request, game, action):
        """Логирование действий с вишлистом"""
        description = f"{action} игры: {game.title}"
        additional_data = {
            'game_id': game.id_game,
            'game_title': game.title,
            'action': action
        }
        action_type = 'add_to_wishlist' if 'добавлен' in action else 'remove_from_wishlist'
        UserActivityLogger.log_activity(request, action_type, description, additional_data)

    @staticmethod
    def log_order_creation(request, order):
        """Логирование создания заказа"""
        description = f"Создан заказ №{order.id_order} на сумму {order.total_cost} руб."
        additional_data = {
            'order_id': order.id_order,
            'total_cost': float(order.total_cost)
        }
        UserActivityLogger.log_activity(request, 'create_order', description, additional_data)

    @staticmethod
    def log_review_action(request, game, action, review_id=None):
        """Логирование действий с отзывами"""
        description = f"{action} отзыва для игры: {game.title}"
        additional_data = {
            'game_id': game.id_game,
            'game_title': game.title,
            'review_id': review_id
        }
        UserActivityLogger.log_activity(request, action, description, additional_data)

    @staticmethod
    def log_profile_update(request):
        """Логирование обновления профиля"""
        description = "Обновление данных профиля"
        UserActivityLogger.log_activity(request, 'update_profile', description)

    @staticmethod
    def log_password_change(request):
        """Логирование смены пароля"""
        description = "Смена пароля"
        UserActivityLogger.log_activity(request, 'change_password', description)

    @staticmethod
    def log_search(request, query):
        """Логирование поиска"""
        description = f"Поисковый запрос: {query}"
        additional_data = {
            'search_query': query
        }
        UserActivityLogger.log_activity(request, 'search', description, additional_data)

    @staticmethod
    def log_admin_action(request, action_description):
        """Логирование действий администратора"""
        description = f"Админ действие: {action_description}"
        UserActivityLogger.log_activity(request, 'admin_action', description)