class AdminAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Проверяем доступ к админ-панели
        if request.path.startswith('/admin-panel/'):
            # Импортируем необходимые модули внутри метода
            from django.shortcuts import redirect
            from django.contrib import messages
            
            if not request.session.get('user_id'):
                messages.error(request, 'Требуется авторизация')
                return redirect('login')
            
            # Проверяем роль пользователя
            from .models import Users
            try:
                user = Users.objects.get(id_user=request.session.get('user_id'))
                # Используем role_id вместо role_name для проверки
                if user.role_id not in [1, 3]:  # 1 - Администратор, 3 - Менеджер
                    messages.error(request, 'Недостаточно прав для доступа')
                    return redirect('home')
            except Users.DoesNotExist:
                messages.error(request, 'Пользователь не найден')
                return redirect('login')
        
        return self.get_response(request)