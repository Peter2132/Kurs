from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from rest_framework import viewsets
from .models import *
from .serializers import *
from django.db.models import Avg
from rest_framework.decorators import action
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count
from datetime import datetime, timedelta
from .models import Users, Games, Orders, Reviews, Roles, Developers, Genres
from django.contrib.auth.hashers import check_password
from django.contrib.auth.hashers import make_password
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Sum
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
import json
from docx import Document
from docx.shared import Inches
from django.http import HttpResponse
from django.template.loader import render_to_string
import io
from .utils.logger import UserActivityLogger
from django.http import JsonResponse, HttpResponse
from .utils.backup import BackupManager
import os
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse  # Добавьте этот импорт
from django.core.paginator import Paginator


class RolesViewSet(viewsets.ModelViewSet):
    queryset = Roles.objects.all()
    serializer_class = RolesSerializer

class UsersViewSet(viewsets.ModelViewSet):
    queryset = Users.objects.all()
    serializer_class = UsersSerializer

class DevelopersViewSet(viewsets.ModelViewSet):
    queryset = Developers.objects.all()
    serializer_class = DevelopersSerializer

class GenresViewSet(viewsets.ModelViewSet):
    queryset = Genres.objects.all()
    serializer_class = GenresSerializer

class GamesViewSet(viewsets.ModelViewSet):
    queryset = Games.objects.all()
    serializer_class = GamesSerializer

class GameGenresViewSet(viewsets.ModelViewSet):
    queryset = GameGenres.objects.all()
    serializer_class = GameGenresSerializer

class SystemRequirementsViewSet(viewsets.ModelViewSet):
    queryset = SystemRequirements.objects.all()
    serializer_class = SystemRequirementsSerializer

class ReviewsViewSet(viewsets.ModelViewSet):
    queryset = Reviews.objects.all()
    serializer_class = ReviewsSerializer

class WishlistsViewSet(viewsets.ModelViewSet):
    queryset = Wishlists.objects.all()
    serializer_class = WishlistsSerializer
    
    @action(detail=False, methods=['delete'])
    def clear(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'Не авторизован'}, status=401)
        
        # Получаем пользователя
        user = get_object_or_404(Users, id_user=user_id)
        # Удаляем по объекту пользователя
        Wishlists.objects.filter(user=user).delete()
        return Response({'success': True, 'message': 'Список очищен'})

class CartViewSet(viewsets.ModelViewSet):
    queryset = Cart.objects.all()
    serializer_class = CartSerializer
    
    def create(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'Не авторизован'}, status=401)
        
        game_id = request.data.get('game_id')
        if not game_id:
            return Response({'error': 'Не указан game_id'}, status=400)
        
        # Проверяем, есть ли уже игра в корзине
        if Cart.objects.filter(user_id=user_id, game_id=game_id).exists():
            return Response({'error': 'Игра уже в корзине'}, status=400)
        
        try:
            game = Games.objects.get(id_game=game_id)
            # Добавляем игру в корзину
            cart_item = Cart.objects.create(user_id=user_id, game_id=game_id)
            
            # Логирование добавления в корзину
            UserActivityLogger.log_cart_action(request, game, "добавлен в корзину")
            
            serializer = self.get_serializer(cart_item)
            
            return Response({
                'success': True,
                'message': 'Игра добавлена в корзину',
                'data': serializer.data
            })
        except Games.DoesNotExist:
            return Response({'error': 'Игра не найдена'}, status=404)
    
    @action(detail=True, methods=['delete'])
    def remove_item(self, request, pk=None):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'Не авторизован'}, status=401)
        
        try:
            cart_item = Cart.objects.get(id=pk, user_id=user_id)
            cart_item.delete()
            return Response({'success': True, 'message': 'Игра удалена из корзины'})
        except Cart.DoesNotExist:
            return Response({'error': 'Элемент не найден'}, status=404)
    
    @action(detail=False, methods=['delete'])
    def clear(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'Не авторизован'}, status=401)
        
        Cart.objects.filter(user_id=user_id).delete()
        return Response({'success': True, 'message': 'Корзина очищена'})
    
    
    @action(detail=True, methods=['delete'])
    def remove_item(self, request, pk=None):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'Не авторизован'}, status=401)
        
        try:
            cart_item = Cart.objects.get(id=pk, user_id=user_id)
            cart_item.delete()
            return Response({'success': True, 'message': 'Игра удалена из корзины'})
        except Cart.DoesNotExist:
            return Response({'error': 'Элемент не найден'}, status=404)
    
    @action(detail=False, methods=['delete'])
    def clear(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return Response({'error': 'Не авторизован'}, status=401)
        
        Cart.objects.filter(user_id=user_id).delete()
        return Response({'success': True, 'message': 'Корзина очищена'})

class OrdersViewSet(viewsets.ModelViewSet):
    queryset = Orders.objects.all()
    serializer_class = OrdersSerializer

class OrderItemsViewSet(viewsets.ModelViewSet):
    queryset = OrderItems.objects.all()
    serializer_class = OrderItemsSerializer




def home(request):
    popular_games = Games.objects.all().order_by('-rating')[:6]
    genres = Genres.objects.all()[:8]
    return render(request, 'home.html', {
        'popular_games': popular_games,
        'genres': genres
    })

def games_list(request):
    games_list = Games.objects.all()
    genres = Genres.objects.all()
    
    # Фильтрация по жанру
    genre_id = request.GET.get('genre')
    if genre_id:
        games_list = games_list.filter(gamegenres__genre_id=genre_id)
    
    # Поиск
    search_query = request.GET.get('q')
    if search_query:
        games_list = games_list.filter(title__icontains=search_query)
    
    # Сортировка
    sort_by = request.GET.get('sort', 'popular')
    if sort_by == 'price_asc':
        games_list = games_list.order_by('price')
    elif sort_by == 'price_desc':
        games_list = games_list.order_by('-price')
    elif sort_by == 'new':
        games_list = games_list.order_by('-release_date')
    else:  # popular
        games_list = games_list.order_by('-rating')
    
    # Пагинация
    paginator = Paginator(games_list, 9)
    page_number = request.GET.get('page')
    games = paginator.get_page(page_number)
    
    return render(request, 'games.html', {
        'games': games,
        'genres': genres,
        'current_sort': sort_by
    })

def search(request):
    query = request.GET.get('q', '')
    
    # Логирование поиска
    if query:
        UserActivityLogger.log_search(request, query)
    
    if query:
        games = Games.objects.filter(title__icontains=query).select_related('developer')
    else:
        games = Games.objects.none()
    
    # Пагинация
    paginator = Paginator(games, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'search.html', {
        'games': page_obj,
        'query': query,
        'page_obj': page_obj
    })


def genres_list(request):
    genres = Genres.objects.all()
    return render(request, 'genres.html', {'genres': genres})


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        # Валидация
        if password != confirm_password:
            messages.error(request, 'Пароли не совпадают')
            return render(request, 'register.html')
        
        if len(password) < 6:
            messages.error(request, 'Пароль должен содержать минимум 6 символов')
            return render(request, 'register.html')
        
        # Проверка существующего пользователя
        if Users.objects.filter(login=username).exists():
            messages.error(request, 'Пользователь с таким email уже существует')
            return render(request, 'register.html')
        
        try:
            # Создание пользователя
            user = Users.objects.create(
                login=username,
                password_hash=make_password(password),
                firstname=first_name,
                surname=last_name,
                role_id=2
            )
            
            # Логирование регистрации
            UserActivityLogger.log_register(request, user)
            
            # Автоматический вход после регистрации
            request.session['user_id'] = user.id_user
            request.session['user_login'] = user.login
            request.session['user_name'] = f"{user.firstname} {user.surname}"
            
            messages.success(request, 'Регистрация успешна! Добро пожаловать!')
            return redirect('home')
            
        except Exception as e:
            messages.error(request, f'Ошибка при регистрации: {str(e)}')
    
    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        try:
            user = Users.objects.get(login=username)
            
            # Проверка пароля
            if check_password(password, user.password_hash):
                # Сохраняем данные в сессии
                request.session['user_id'] = user.id_user
                request.session['user_login'] = user.login
                request.session['user_name'] = f"{user.firstname} {user.surname}"
                request.session['user_role'] = user.role.role_name
                request.session['user_role_id'] = user.role_id
                
                # Логирование входа
                UserActivityLogger.log_login(request, user)
                
                messages.success(request, f'Добро пожаловать, {user.firstname}!')
                
                # ПЕРЕНАПРАВЛЕНИЕ ДЛЯ АДМИНИСТРАТОРА
                if user.role_id in [1, 3]:  
                    return redirect('admin_dashboard')
                
                # Перенаправление на предыдущую страницу или на главную для обычных пользователей
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
            else:
                messages.error(request, 'Неверный пароль')
                
        except Users.DoesNotExist:
            messages.error(request, 'Пользователь с таким email не найден')
    
    return render(request, 'login.html')

def logout_view(request):
    # Логирование выхода
    UserActivityLogger.log_logout(request)
    
    # Очищаем сессию
    keys = list(request.session.keys())
    for key in keys:
        del request.session[key]
    
    messages.success(request, 'Вы успешно вышли из системы')
    return redirect('home')

# Декоратор для проверки аутентификации
def login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if 'user_id' not in request.session:
            messages.error(request, 'Для доступа к этой странице необходимо войти в систему')
            return redirect(f'{reverse("login")}?next={request.path}')
        return view_func(request, *args, **kwargs)
    return wrapper

@login_required
def profile(request):
    user_id = request.session.get('user_id')
    user = get_object_or_404(Users, id_user=user_id)
    return render(request, 'profile.html', {'user': user})

@login_required
def wishlist(request):
    user_id = request.session.get('user_id')
    wishlist_items = Wishlists.objects.filter(user_id=user_id)
    return render(request, 'wishlist.html', {'wishlist_items': wishlist_items})

@login_required
def orders(request):
    user_id = request.session.get('user_id')
    orders = Orders.objects.filter(user_id=user_id).select_related('user').prefetch_related(
        'orderitems_set__game__developer'
    ).order_by('-ordercreated_at')
    
    return render(request, 'orders.html', {'orders': orders})




@login_required
def download_receipt(request, order_id):
    try:
        user_id = request.session.get('user_id')
        order = Orders.objects.get(id_order=order_id, user_id=user_id)
        
        # Создаем документ Word
        document = Document()
        
        # Заголовок
        title = document.add_heading('Чек заказа', 0)
        title.alignment = 1  # Выравнивание по центру
        
        # Информация о заказе
        document.add_heading('Информация о заказе', level=1)
        
        order_info = [
            ('Номер заказа', f'#{order.id_order}'),
            ('Дата заказа', order.ordercreated_at.strftime('%d.%m.%Y %H:%M')),
            ('Сумма заказа', f'{order.total_cost} ₽'),
            ('Статус', 'Оплачено'),
            ('Способ оплаты', 'Банковская карта')
        ]
        
        for label, value in order_info:
            p = document.add_paragraph()
            p.add_run(f'{label}: ').bold = True
            p.add_run(value)
        
        # Информация о покупателе
        document.add_heading('Информация о покупателе', level=1)
        
        user_info = [
            ('Имя', request.session.get('user_name', '')),
            ('Email', request.session.get('user_login', ''))
        ]
        
        for label, value in user_info:
            p = document.add_paragraph()
            p.add_run(f'{label}: ').bold = True
            p.add_run(value)
        
        # Состав заказа
        document.add_heading('Состав заказа', level=1)
        
        table = document.add_table(rows=1, cols=4)
        table.style = 'Table Grid'
        
        # Заголовки таблицы
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Игра'
        hdr_cells[1].text = 'Разработчик'
        hdr_cells[2].text = 'Цена'
        hdr_cells[3].text = 'Ключ активации'
        
        # Добавляем товары
        for item in order.orderitems_set.all():
            row_cells = table.add_row().cells
            row_cells[0].text = item.game.title
            row_cells[1].text = item.game.developer.developers_name
            row_cells[2].text = f'{item.price_at_time_of_purchase} ₽'
            
            # Получаем ключ активации
            key_text = 'Ожидание выдачи'
            if item.activationkeys_set.exists():
                key = item.activationkeys_set.first()
                key_text = key.key_code if not key.is_used else 'Использован'
            row_cells[3].text = key_text
        
        # Итоговая сумма
        document.add_heading('Итоговая сумма', level=1)
        p = document.add_paragraph()
        p.add_run(f'Общая сумма: ').bold = True
        p.add_run(f'{order.total_cost} ₽')
        
        # Примечание
        document.add_heading('Примечание', level=2)
        document.add_paragraph('Сохраните этот чек для ваших записей. В случае возникновения вопросов обращайтесь в службу поддержки.')
        
        # Сохраняем документ в буфер
        buffer = io.BytesIO()
        document.save(buffer)
        buffer.seek(0)
        
        # Создаем HTTP ответ
        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        response['Content-Disposition'] = f'attachment; filename=receipt_order_{order_id}.docx'
        
        return response
        
    except Orders.DoesNotExist:
        messages.error(request, 'Заказ не найден')
        return redirect('orders')
    except Exception as e:
        messages.error(request, f'Ошибка при создании чека: {str(e)}')
        return redirect('orders')


@login_required
def profile(request):
    user_id = request.session.get('user_id')
    user_profile = get_object_or_404(Users, id_user=user_id)
    orders = Orders.objects.filter(user_id=user_id).order_by('-ordercreated_at')
    wishlist_items = Wishlists.objects.filter(user_id=user_id)
    
    # Обработка отмены заказа
    if request.method == 'POST' and 'cancel_order' in request.POST:
        order_id = request.POST.get('order_id')
        try:
            order = Orders.objects.get(id_order=order_id, user_id=user_id)
            
            # Проверяем, можно ли отменить заказ (только если нет выданных ключей)
            can_cancel = True
            for item in order.orderitems_set.all():
                if item.activationkeys_set.exists():
                    can_cancel = False
                    break
            
            if can_cancel:
                order.delete()
                messages.success(request, 'Заказ успешно отменен')
            else:
                messages.error(request, 'Невозможно отменить заказ: уже выданы ключи активации')
                
        except Orders.DoesNotExist:
            messages.error(request, 'Заказ не найден')
        except Exception as e:
            messages.error(request, f'Ошибка при отмене заказа: {str(e)}')
        
        return redirect('profile')
    
    return render(request, 'profile.html', {
        'user_profile': user_profile,
        'orders': orders,
        'wishlist_items': wishlist_items
    })

@login_required
def update_profile(request):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        user = get_object_or_404(Users, id_user=user_id)
        
        old_firstname = user.firstname
        old_surname = user.surname
        
        user.firstname = request.POST.get('first_name')
        user.surname = request.POST.get('last_name')
        user.save()
        
        # Обновляем данные в сессии
        request.session['user_name'] = f"{user.firstname} {user.surname}"
        
        # Логирование обновления профиля
        description = f"Обновление профиля: {old_firstname} {old_surname} -> {user.firstname} {user.surname}"
        UserActivityLogger.log_activity(request, 'update_profile', description)
        
        messages.success(request, 'Профиль успешно обновлен!')
        return redirect('profile')
    
    return redirect('profile')

@login_required
def change_password(request):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        user = get_object_or_404(Users, id_user=user_id)
        
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        # Проверка текущего пароля
        if not check_password(current_password, user.password_hash):
            messages.error(request, 'Текущий пароль неверен')
            return redirect('profile')
        
        if new_password != confirm_password:
            messages.error(request, 'Новые пароли не совпадают')
            return redirect('profile')
        
        if len(new_password) < 6:
            messages.error(request, 'Пароль должен содержать минимум 6 символов')
            return redirect('profile')
        
        # Устанавливаем новый пароль
        user.password_hash = make_password(new_password)
        user.save()
        
        # Логирование смены пароля
        UserActivityLogger.log_password_change(request)
        
        messages.success(request, 'Пароль успешно изменен!')
        return redirect('profile')
    
    return redirect('profile')




def game_detail(request, game_id):
    game = get_object_or_404(Games, id_game=game_id)
    UserActivityLogger.log_view_game(request, game)
    
    reviews = Reviews.objects.filter(game=game).select_related('user')
    
    # Проверяем, находится ли игра в списке желаемого пользователя
    in_wishlist = False
    if 'user_id' in request.session:
        in_wishlist = Wishlists.objects.filter(
            user_id=request.session['user_id'], 
            game=game
        ).exists()
    
    # Похожие игры (по жанрам) - УБРАТЬ .all()
    similar_games = Games.objects.filter(
        gamegenres__genre__in=game.genres  # ← без .all()
    ).exclude(id_game=game.id_game).distinct()[:5]
    
    # Системные требования
    system_requirements = None
    if hasattr(game, 'systemrequirements'):
        system_requirements = game.systemrequirements
    
    return render(request, 'game_detail.html', {
        'game': game,
        'reviews': reviews,
        'in_wishlist': in_wishlist,
        'similar_games': similar_games,
        'system_requirements': system_requirements
    })



@login_required
def add_review(request, game_id):
    if request.method == 'POST':
        game = get_object_or_404(Games, id_game=game_id)
        user_id = request.session.get('user_id')
        
        # Проверяем, не оставлял ли пользователь уже отзыв
        existing_review = Reviews.objects.filter(game=game, user_id=user_id).first()
        
        if existing_review:
            messages.error(request, 'Вы уже оставляли отзыв на эту игру')
            return redirect('game_detail', game_id=game_id)
        
        # Создаем новый отзыв
        review = Reviews.objects.create(
            game=game,
            user_id=user_id,
            rating=request.POST.get('rating'),
            review_text=request.POST.get('review_text')
        )
        
        # Логирование добавления отзыва
        UserActivityLogger.log_review_action(request, game, 'add_review', review.id_review)
        
        # Обновляем рейтинг игры
        update_game_rating(game)
        
        messages.success(request, 'Отзыв успешно добавлен!')
        return redirect('game_detail', game_id=game_id)
    
    return redirect('game_detail', game_id=game_id)

def update_game_rating(game):
    """Обновляет рейтинг игры на основе отзывов"""
    reviews = Reviews.objects.filter(game=game)
    if reviews.exists():
        avg_rating = reviews.aggregate(avg_rating=Avg('rating'))['avg_rating']
        game.rating = round(avg_rating, 2)
        game.save()


@login_required
def edit_review(request, review_id):
    """Редактирование отзыва"""
    review = get_object_or_404(Reviews, id_review=review_id)
    
    # Проверяем, что пользователь является автором отзыва
    if review.user_id != request.session.get('user_id'):
        messages.error(request, 'Вы можете редактировать только свои отзывы')
        return redirect('game_detail', game_id=review.game.id_game)
    
    if request.method == 'POST':
        rating = request.POST.get('rating')
        review_text = request.POST.get('review_text')
        
        # Обновляем отзыв
        review.rating = rating
        review.review_text = review_text
        review.save()
        
        # Обновляем рейтинг игры
        update_game_rating(review.game)
        
        messages.success(request, 'Отзыв успешно обновлен!')
        return redirect('game_detail', game_id=review.game.id_game)
    
    # Для GET запроса перенаправляем на страницу игры
    return redirect('game_detail', game_id=review.game.id_game)

@login_required
def delete_review(request, review_id):
    """Удаление отзыва"""
    review = get_object_or_404(Reviews, id_review=review_id)
    game_id = review.game.id_game
    
    # Проверяем, что пользователь является автором отзыва
    if review.user_id != request.session.get('user_id'):
        messages.error(request, 'Вы можете удалять только свои отзывы')
        return redirect('game_detail', game_id=game_id)
    
    # Удаляем отзыв
    review.delete()
    
    # Обновляем рейтинг игры
    game = Games.objects.get(id_game=game_id)
    update_game_rating(game)
    
    messages.success(request, 'Отзыв успешно удален!')
    return redirect('game_detail', game_id=game_id)


@login_required
def wishlist(request):
    user_id = request.session.get('user_id')
    # Исправлено: user_id=user_id → user_id=user_id (но лучше использовать объект пользователя)
    wishlist_items = Wishlists.objects.filter(user_id=user_id).select_related('game')
    
    # Вычисляем общую стоимость и средний рейтинг
    total_price = sum(item.game.price for item in wishlist_items)
    avg_rating = wishlist_items.aggregate(avg_rating=Avg('game__rating'))['avg_rating'] or 0
    
    return render(request, 'wishlist.html', {
        'wishlist_items': wishlist_items,
        'total_price': total_price,
        'avg_rating': avg_rating
    })

@login_required
def cart(request):
    user_id = request.session.get('user_id')
    cart_items = Cart.objects.filter(user_id=user_id).select_related('game')
    total_price = sum(item.game.price for item in cart_items)
    
    # Получаем ID игр в корзине
    cart_game_ids = [item.game.id_game for item in cart_items]
    
    if cart_items:
        # Получаем ID жанров из корзины
        cart_genre_ids = GameGenres.objects.filter(
            game_id__in=cart_game_ids
        ).values_list('genre_id', flat=True).distinct()
        
        # Ищем игры с такими же жанрами
        recommended_games = Games.objects.filter(
            gamegenres__genre_id__in=cart_genre_ids
        ).exclude(
            id_game__in=cart_game_ids
        ).distinct()[:4]
    else:
        recommended_games = Games.objects.order_by('-rating')[:4]
    
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total_price': total_price,
        'recommended_games': recommended_games
    })



def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if 'user_id' not in request.session:
            messages.error(request, 'Для доступа к этой странице необходимо войти в систему')
            return redirect(f'{reverse("login")}?next={request.path}')
        
        # Проверка роли администратора (1) или менеджера (3)
        user_role_id = request.session.get('user_role_id')
        if user_role_id not in [1, 3]:  # 1 - Администратор, 3 - Менеджер
            messages.error(request, 'У вас нет прав для доступа к этой странице')
            return redirect('home')
        
        return view_func(request, *args, **kwargs)
    return wrapper

@admin_required
def admin_activation_keys(request):
    if request.method == 'POST':
        # Добавление ключа
        if 'add_key' in request.POST:
            order_item_id = request.POST.get('order_item_id')
            key_code = request.POST.get('key_code')
            
            try:
                order_item = OrderItems.objects.get(id_orderitem=order_item_id)
                ActivationKeys.objects.create(
                    game=order_item.game,
                    order_item=order_item,
                    key_code=key_code
                )
                messages.success(request, 'Ключ успешно добавлен')
            except Exception as e:
                messages.error(request, f'Ошибка при добавлении ключа: {str(e)}')
        
        # Удаление ключа
        elif 'delete_key' in request.POST:
            key_id = request.POST.get('key_id')
            try:
                key = ActivationKeys.objects.get(id_key=key_id)
                key.delete()
                messages.success(request, 'Ключ успешно удален')
            except ActivationKeys.DoesNotExist:
                messages.error(request, 'Ключ не найден')
        
        return redirect('admin_activation_keys')
    
    # Получаем заказы, ожидающие ключи
    orders_without_keys = OrderItems.objects.filter(
        activationkeys__isnull=True
    ).select_related('order', 'game').order_by('-order__ordercreated_at')
    
    # Получаем все ключи
    activation_keys = ActivationKeys.objects.select_related(
        'order_item__order', 
        'game'
    ).order_by('-created_at')
    
    return render(request, 'admin_activation_keys.html', {
        'active_tab': 'activation_keys',
        'orders_without_keys': orders_without_keys,
        'activation_keys': activation_keys
    })




@admin_required
def admin_dashboard(request):
    today = timezone.now().date()
    
    # Статистика для дашборда
    stats = {
        'users_count': Users.objects.count(),
        'games_count': Games.objects.count(),
        'orders_month': Orders.objects.filter(
            ordercreated_at__month=today.month
        ).count(),
        'revenue_month': Orders.objects.filter(
            ordercreated_at__month=today.month
        ).aggregate(total=Sum('total_cost'))['total'] or 0,
        'orders_today': Orders.objects.filter(
            ordercreated_at__date=today
        ).count(),
        'revenue_today': Orders.objects.filter(
            ordercreated_at__date=today
        ).aggregate(total=Sum('total_cost'))['total'] or 0,
        'new_users_today': Users.objects.filter(
            # Предполагаем, что у Users есть поле date_joined
            date_joined__date=today
        ).count() if hasattr(Users, 'date_joined') else 0
    }
    
    # Последние заказы
    recent_orders = Orders.objects.select_related('user').order_by('-ordercreated_at')[:10]
    
    # Данные для графиков за последние 30 дней
    end_date = today
    start_date = end_date - timedelta(days=30)
    
    # Группируем заказы по дням для суммы
    daily_orders_revenue = Orders.objects.filter(
        ordercreated_at__date__gte=start_date,
        ordercreated_at__date__lte=end_date
    ).extra({
        'order_date': "DATE(ordercreated_at)"
    }).values('order_date').annotate(
        daily_total=Sum('total_cost'),
        daily_count=Count('id_order')
    ).order_by('order_date')
    
    # Группируем заказы по дням для количества
    daily_orders_count = Orders.objects.filter(
        ordercreated_at__date__gte=start_date,
        ordercreated_at__date__lte=end_date
    ).extra({
        'order_date': "DATE(ordercreated_at)"
    }).values('order_date').annotate(
        daily_count=Count('id_order')
    ).order_by('order_date')
    
    # Подготавливаем данные для графиков
    order_chart_data = {
        'revenue': {
            'labels': [],
            'data': []
        },
        'count': {
            'labels': [],
            'data': []
        }
    }
    
    # Создаем полный диапазон дат (чтобы не было пропусков)
    current_date = start_date
    while current_date <= end_date:
        date_str = current_date.strftime('%d.%m')
        order_chart_data['revenue']['labels'].append(date_str)
        order_chart_data['count']['labels'].append(date_str)
        
        # Ищем заказ для этой даты для суммы
        daily_revenue = next((item for item in daily_orders_revenue 
                            if item['order_date'] == current_date), None)
        
        # Ищем заказ для этой даты для количества
        daily_count = next((item for item in daily_orders_count 
                          if item['order_date'] == current_date), None)
        
        if daily_revenue:
            order_chart_data['revenue']['data'].append(float(daily_revenue['daily_total']))
        else:
            order_chart_data['revenue']['data'].append(0)
            
        if daily_count:
            order_chart_data['count']['data'].append(daily_count['daily_count'])
        else:
            order_chart_data['count']['data'].append(0)
        
        current_date += timedelta(days=1)
    
    context = {
        'active_tab': 'dashboard',
        'stats': stats,
        'recent_orders': recent_orders,
        'order_chart_data': json.dumps(order_chart_data)  # Преобразуем в JSON
    }
    
    return render(request, 'admin_panel.html', context)



@admin_required
def admin_users(request):
    user_id = request.session.get('user_id')
    current_user = Users.objects.get(id_user=user_id)
    
    # Только администраторы могут управлять пользователями
    if current_user.role_id != 1:  # 1 - Администратор
        messages.error(request, 'Недостаточно прав')
        return redirect('admin_dashboard')
    
    users = Users.objects.select_related('role').all()
    roles = Roles.objects.all()
    
    return render(request, 'admin_users.html', {
        'active_tab': 'users',
        'users': users,
        'roles': roles
    })

@admin_required
def admin_games(request):
    # Исправляем запрос - убираем неправильный prefetch_related
    games = Games.objects.select_related('developer').all()
    developers = Developers.objects.all()
    genres = Genres.objects.all()
    
    # Обработка добавления игры
    if request.method == 'POST' and 'add_game' in request.POST:
        title = request.POST.get('title')
        description = request.POST.get('description')
        price = request.POST.get('price')
        developer_id = request.POST.get('developer_id')
        release_date = request.POST.get('release_date')
        main_image_url = request.POST.get('main_image_url')
        
        try:
            # Создаем новую игру с правильными названиями полей
            game = Games.objects.create(
                title=title,
                description=description or '',
                price=price,
                developer_id=developer_id,
                release_date=release_date or None,
                main_image_url=main_image_url or None
            )
            
            # Добавляем жанры
            genre_ids = request.POST.getlist('genres')
            for genre_id in genre_ids:
                GameGenres.objects.create(game=game, genre_id=genre_id)
            
            messages.success(request, 'Игра успешно добавлена')
            return redirect('admin_games')
            
        except Exception as e:
            messages.error(request, f'Ошибка при добавлении игры: {str(e)}')
    
    # Обработка редактирования игры
    if request.method == 'POST' and 'edit_game' in request.POST:
        game_id = request.POST.get('game_id')
        title = request.POST.get('title')
        description = request.POST.get('description')
        price = request.POST.get('price')
        developer_id = request.POST.get('developer_id')
        release_date = request.POST.get('release_date')
        main_image_url = request.POST.get('main_image_url')
        
        try:
            game = Games.objects.get(id_game=game_id)
            
            # Обновляем данные игры
            game.title = title
            game.description = description
            game.price = price
            game.developer_id = developer_id
            game.release_date = release_date
            game.main_image_url = main_image_url or None
            
            game.save()
            
            # Обновляем жанры
            if 'genres' in request.POST:
                # Удаляем старые жанры
                GameGenres.objects.filter(game=game).delete()
                # Добавляем новые жанры
                genre_ids = request.POST.getlist('genres')
                for genre_id in genre_ids:
                    GameGenres.objects.create(game=game, genre_id=genre_id)
            
            messages.success(request, 'Игра успешно обновлена')
            return redirect('admin_games')
            
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении игры: {str(e)}')
    
    # Обработка удаления игры
    if request.method == 'POST' and 'delete_game' in request.POST:
        game_id = request.POST.get('game_id')
        
        try:
            game = Games.objects.get(id_game=game_id)
            game.delete()
            messages.success(request, 'Игра успешно удалена')
        except Games.DoesNotExist:
            messages.error(request, 'Игра не найдена')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении игры: {str(e)}')
        
        return redirect('admin_games')
    
    return render(request, 'admin_games.html', {
        'active_tab': 'games',
        'games': games,
        'developers': developers,
        'genres': genres
    })

@admin_required
def admin_reviews(request):
    reviews = Reviews.objects.select_related('user', 'game').all()
    
    return render(request, 'admin_reviews.html', {
        'active_tab': 'reviews',
        'reviews': reviews
    })


@admin_required
def admin_genres(request):
    user_id = request.session.get('user_id')
    current_user = Users.objects.get(id_user=user_id)
    
    # Только администраторы могут управлять жанрами
    if current_user.role_id != 1 and current_user.role_id != 3: 
        messages.error(request, 'Недостаточно прав')
        return redirect('admin_dashboard')
    
    genres = Genres.objects.all()
    
    if request.method == 'POST':
        # Добавление жанра
        if 'add_genre' in request.POST:
            genre_name = request.POST.get('genre_name')
            if genre_name:
                Genres.objects.create(genres_name=genre_name)
                messages.success(request, 'Жанр успешно добавлен')
            return redirect('admin_genres')
        
        # Редактирование жанра
        elif 'edit_genre' in request.POST:
            genre_id = request.POST.get('genre_id')
            genre_name = request.POST.get('genre_name')
            if genre_name:
                genre = get_object_or_404(Genres, id_genre=genre_id)
                genre.genres_name = genre_name
                genre.save()
                messages.success(request, 'Жанр успешно обновлен')
            return redirect('admin_genres')
        
        # Удаление жанра
        elif 'delete_genre' in request.POST:
            genre_id = request.POST.get('genre_id')
            genre = get_object_or_404(Genres, id_genre=genre_id)
            genre.delete()
            messages.success(request, 'Жанр успешно удален')
            return redirect('admin_genres')
    
    return render(request, 'admin_genres.html', {
        'active_tab': 'genres',
        'genres': genres
    })

@admin_required
def admin_reviews(request):
    reviews = Reviews.objects.select_related('user', 'game').order_by('-created_at')
    
    if request.method == 'POST' and 'delete_review' in request.POST:
        review_id = request.POST.get('review_id')
        review = get_object_or_404(Reviews, id_review=review_id)
        review.delete()
        messages.success(request, 'Отзыв успешно удален')
        return redirect('admin_reviews')
    
    return render(request, 'admin_reviews.html', {
        'active_tab': 'reviews',
        'reviews': reviews
    })

@admin_required
def admin_orders(request):
    orders = Orders.objects.select_related('user').prefetch_related(
        'orderitems_set__game__developer',
        'orderitems_set__activationkeys_set'
    ).order_by('-ordercreated_at')
    
    # Обработка удаления заказа
    if request.method == 'POST' and 'delete_order' in request.POST:
        order_id = request.POST.get('order_id')
        try:
            order = Orders.objects.get(id_order=order_id)
            order.delete()
            messages.success(request, 'Заказ успешно удален')
        except Orders.DoesNotExist:
            messages.error(request, 'Заказ не найден')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении заказа: {str(e)}')
        return redirect('admin_orders')
    
    # Обработка обновления суммы заказа
    if request.method == 'POST' and 'update_order' in request.POST:
        order_id = request.POST.get('order_id')
        total_cost = request.POST.get('total_cost')
        try:
            order = Orders.objects.get(id_order=order_id)
            order.total_cost = total_cost
            order.save()
            messages.success(request, 'Сумма заказа успешно обновлена')
        except Orders.DoesNotExist:
            messages.error(request, 'Заказ не найден')
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении заказа: {str(e)}')
        return redirect('admin_orders')
    
    return render(request, 'admin_orders.html', {
        'active_tab': 'orders',
        'orders': orders
    })


@admin_required
def admin_developers(request):
    user_id = request.session.get('user_id')
    current_user = Users.objects.get(id_user=user_id)
    
    if current_user.role_id != 1 and current_user.role_id != 3:  
        messages.error(request, 'Недостаточно прав')
        return redirect('admin_dashboard')
    
    developers = Developers.objects.all()
    
    if request.method == 'POST':
        # Добавление разработчика
        if 'add_developer' in request.POST:
            developer_name = request.POST.get('developer_name')
            country = request.POST.get('country', '').strip() or None
            founded_date = request.POST.get('founded_date') or None
            
            if developer_name:
                Developers.objects.create(
                    developers_name=developer_name,
                    country=country,
                    founded_date=founded_date
                )
                messages.success(request, 'Разработчик успешно добавлен')
            else:
                messages.error(request, 'Название разработчика обязательно')
            return redirect('admin_developers')
        
        # Редактирование разработчика
        elif 'edit_developer' in request.POST:
            developer_id = request.POST.get('developer_id')
            developer_name = request.POST.get('developer_name')
            country = request.POST.get('country', '').strip() or None
            founded_date = request.POST.get('founded_date') or None
            
            if developer_name:
                developer = get_object_or_404(Developers, id_developer=developer_id)
                developer.developers_name = developer_name
                developer.country = country
                developer.founded_date = founded_date
                developer.save()
                messages.success(request, 'Разработчик успешно обновлен')
            else:
                messages.error(request, 'Название разработчика обязательно')
            return redirect('admin_developers')
        
        # Удаление разработчика
        elif 'delete_developer' in request.POST:
            developer_id = request.POST.get('developer_id')
            developer = get_object_or_404(Developers, id_developer=developer_id)
            developer.delete()
            messages.success(request, 'Разработчик успешно удален')
            return redirect('admin_developers')
    
    return render(request, 'admin_developers.html', {
        'active_tab': 'developers',
        'developers': developers
    })



@admin_required
def admin_system_requirements(request):
    system_requirements = SystemRequirements.objects.select_related('game').all()
    games = Games.objects.all()
    
    # Обработка добавления системных требований
    if request.method == 'POST' and 'add_requirements' in request.POST:
        game_id = request.POST.get('game_id')
        os_rec = request.POST.get('os_rec')
        processor_rec = request.POST.get('processor_rec')
        memory_rec = request.POST.get('memory_rec')
        graphics_rec = request.POST.get('graphics_rec')
        storage_rec = request.POST.get('storage_rec')
        
        try:
            # Проверяем, есть ли уже системные требования для этой игры
            if SystemRequirements.objects.filter(game_id=game_id).exists():
                messages.error(request, 'Системные требования для этой игры уже существуют')
            else:
                # Создаем новые системные требования
                SystemRequirements.objects.create(
                    game_id=game_id,
                    os_rec=os_rec,
                    processor_rec=processor_rec,
                    memory_rec=memory_rec,
                    graphics_rec=graphics_rec,
                    storage_rec=storage_rec
                )
                messages.success(request, 'Системные требования успешно добавлены')
            return redirect('admin_system_requirements')
            
        except Exception as e:
            messages.error(request, f'Ошибка при добавлении системных требований: {str(e)}')
    
    # Обработка редактирования системных требований
    if request.method == 'POST' and 'edit_requirements' in request.POST:
        requirement_id = request.POST.get('requirement_id')
        os_rec = request.POST.get('os_rec')
        processor_rec = request.POST.get('processor_rec')
        memory_rec = request.POST.get('memory_rec')
        graphics_rec = request.POST.get('graphics_rec')
        storage_rec = request.POST.get('storage_rec')
        
        try:
            requirements = SystemRequirements.objects.get(id_systemrequirement=requirement_id)
            
            # Обновляем данные
            requirements.os_rec = os_rec
            requirements.processor_rec = processor_rec
            requirements.memory_rec = memory_rec
            requirements.graphics_rec = graphics_rec
            requirements.storage_rec = storage_rec
            
            requirements.save()
            messages.success(request, 'Системные требования успешно обновлены')
            return redirect('admin_system_requirements')
            
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении системных требований: {str(e)}')
    
    # Обработка удаления системных требований
    if request.method == 'POST' and 'delete_requirements' in request.POST:
        requirement_id = request.POST.get('requirement_id')
        
        try:
            requirements = SystemRequirements.objects.get(id_systemrequirement=requirement_id)
            requirements.delete()
            messages.success(request, 'Системные требования успешно удалены')
        except SystemRequirements.DoesNotExist:
            messages.error(request, 'Системные требования не найдены')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении системных требований: {str(e)}')
        
        return redirect('admin_system_requirements')
    
    return render(request, 'admin_systemrequirements.html', {
        'active_tab': 'system_requirements',
        'system_requirements': system_requirements,
        'games': games
    })


@admin_required
def admin_wishlists(request):
    wishlists = Wishlists.objects.select_related('user', 'game').order_by('-id_wishlist')
    
    # Обработка удаления из списка желаемого
    if request.method == 'POST' and 'delete_wishlist' in request.POST:
        wishlist_id = request.POST.get('wishlist_id')
        try:
            wishlist_item = Wishlists.objects.get(id_wishlist=wishlist_id)
            wishlist_item.delete()
            messages.success(request, 'Игра удалена из списка желаемого')
        except Wishlists.DoesNotExist:
            messages.error(request, 'Запись в списке желаемого не найдена')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении из списка желаемого: {str(e)}')
        
        return redirect('admin_wishlists')
    
    # Обработка очистки всего списка желаемого пользователя
    if request.method == 'POST' and 'clear_user_wishlist' in request.POST:
        user_id = request.POST.get('user_id')
        try:
            user = Users.objects.get(id_user=user_id)
            Wishlists.objects.filter(user=user).delete()
            messages.success(request, f'Список желаемого пользователя {user.firstname} {user.surname} очищен')
        except Users.DoesNotExist:
            messages.error(request, 'Пользователь не найден')
        except Exception as e:
            messages.error(request, f'Ошибка при очистке списка желаемого: {str(e)}')
        
        return redirect('admin_wishlists')
    
    # Получаем статистику
    total_wishlists = wishlists.count()
    unique_users = Users.objects.filter(wishlists__isnull=False).distinct().count()
    popular_games = Games.objects.annotate(
        wishlist_count=Count('wishlists')
    ).filter(wishlist_count__gt=0).order_by('-wishlist_count')[:5]
    
    return render(request, 'admin_wishlists.html', {
        'active_tab': 'wishlists',
        'wishlists': wishlists,
        'total_wishlists': total_wishlists,
        'unique_users': unique_users,
        'popular_games': popular_games
    })


@admin_required
def admin_carts(request):
    carts = Cart.objects.select_related('user', 'game').order_by('-id_cart')
    
    # Обработка удаления из корзины
    if request.method == 'POST' and 'delete_cart' in request.POST:
        cart_id = request.POST.get('cart_id')
        try:
            cart_item = Cart.objects.get(id_cart=cart_id)
            cart_item.delete()
            messages.success(request, 'Игра удалена из корзины')
        except Cart.DoesNotExist:
            messages.error(request, 'Запись в корзине не найдена')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении из корзины: {str(e)}')
        
        return redirect('admin_carts')
    
    # Обработка очистки всей корзины пользователя
    if request.method == 'POST' and 'clear_user_cart' in request.POST:
        user_id = request.POST.get('user_id')
        try:
            user = Users.objects.get(id_user=user_id)
            Cart.objects.filter(user=user).delete()
            messages.success(request, f'Корзина пользователя {user.firstname} {user.surname} очищена')
        except Users.DoesNotExist:
            messages.error(request, 'Пользователь не найден')
        except Exception as e:
            messages.error(request, f'Ошибка при очистке корзины: {str(e)}')
        
        return redirect('admin_carts')
    
    # Обработка очистки всех корзин
    if request.method == 'POST' and 'clear_all_carts' in request.POST:
        try:
            Cart.objects.all().delete()
            messages.success(request, 'Все корзины очищены')
        except Exception as e:
            messages.error(request, f'Ошибка при очистке корзин: {str(e)}')
        
        return redirect('admin_carts')
    
    # Получаем статистику
    total_carts = carts.count()
    unique_users = Users.objects.filter(cart__isnull=False).distinct().count()
    
    # Получаем популярные игры в корзинах
    popular_games = Games.objects.annotate(
        cart_count=Count('cart')
    ).filter(cart_count__gt=0).order_by('-cart_count')[:5]
    
    # Получаем пользователей с самыми большими корзинами
    users_with_largest_carts = Users.objects.annotate(
        cart_items_count=Count('cart'),
        cart_total=Sum('cart__game__price')
    ).filter(cart_items_count__gt=0).order_by('-cart_total')[:5]
    
    return render(request, 'admin_carts.html', {
        'active_tab': 'carts',
        'carts': carts,
        'total_carts': total_carts,
        'unique_users': unique_users,
        'popular_games': popular_games,
        'users_with_largest_carts': users_with_largest_carts
    })


@admin_required
def admin_users(request):
    user_id = request.session.get('user_id')
    current_user = Users.objects.get(id_user=user_id)
    
    # Только администраторы могут управлять пользователями
    if current_user.role_id != 1:  # 1 - Администратор
        messages.error(request, 'Недостаточно прав')
        return redirect('admin_dashboard')
    
    users = Users.objects.select_related('role').all()
    roles = Roles.objects.all()
    
    # Обработка добавления пользователя
    if request.method == 'POST' and 'add_user' in request.POST:
        login = request.POST.get('login')
        password = request.POST.get('password')
        firstname = request.POST.get('firstname')
        surname = request.POST.get('surname')
        role_id = request.POST.get('role_id')
        
        try:
            # Проверяем, существует ли пользователь с таким логином
            if Users.objects.filter(login=login).exists():
                messages.error(request, 'Пользователь с таким логином уже существует')
            else:
                # Создаем нового пользователя
                user = Users.objects.create(
                    login=login,
                    password_hash=make_password(password),
                    firstname=firstname,
                    surname=surname,
                    role_id=role_id
                )
                messages.success(request, 'Пользователь успешно добавлен')
            return redirect('admin_users')
            
        except Exception as e:
            messages.error(request, f'Ошибка при добавлении пользователя: {str(e)}')
    
    # Обработка редактирования пользователя
    if request.method == 'POST' and 'edit_user' in request.POST:
        user_id_edit = request.POST.get('user_id')
        login = request.POST.get('login')
        firstname = request.POST.get('firstname')
        surname = request.POST.get('surname')
        role_id = request.POST.get('role_id')
        password = request.POST.get('password')
        
        try:
            user = Users.objects.get(id_user=user_id_edit)
            
            # Проверяем, не занят ли логин другим пользователем
            if Users.objects.filter(login=login).exclude(id_user=user_id_edit).exists():
                messages.error(request, 'Пользователь с таким логином уже существует')
                return redirect('admin_users')
            
            # Обновляем данные пользователя
            user.login = login
            user.firstname = firstname
            user.surname = surname
            user.role_id = role_id
            
            # Если указан новый пароль, обновляем его
            if password:
                user.password_hash = make_password(password)
            
            user.save()
            messages.success(request, 'Пользователь успешно обновлен')
            return redirect('admin_users')
            
        except Exception as e:
            messages.error(request, f'Ошибка при обновлении пользователя: {str(e)}')
    
    # Обработка удаления пользователя
    if request.method == 'POST' and 'delete_user' in request.POST:
        user_id_delete = request.POST.get('user_id')
        
        try:
            user = Users.objects.get(id_user=user_id_delete)
            
            # Не позволяем удалить самого себя
            if user.id_user == user_id:
                messages.error(request, 'Нельзя удалить собственный аккаунт')
            else:
                user.delete()
                messages.success(request, 'Пользователь успешно удален')
                
        except Users.DoesNotExist:
            messages.error(request, 'Пользователь не найден')
        except Exception as e:
            messages.error(request, f'Ошибка при удалении пользователя: {str(e)}')
        
        return redirect('admin_users')
    
    return render(request, 'admin_users.html', {
        'active_tab': 'users',
        'users': users,
        'roles': roles
    })


def games_by_genre(request, genre_id):
    genre = get_object_or_404(Genres, id_genre=genre_id)
    games_list = Games.objects.filter(gamegenres__genre=genre).select_related('developer')
    
    # Сортировка
    sort = request.GET.get('sort', '-rating')
    if sort in ['title', '-title', 'price', '-price', 'rating', '-rating', 'release_date', '-release_date']:
        games_list = games_list.order_by(sort)
    
    # Пагинация
    paginator = Paginator(games_list, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'games_by_genre.html', {
        'genre': genre,
        'games': page_obj,
        'page_obj': page_obj
    })


@api_view(['POST'])
def toggle_wishlist_api(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({'error': 'Не авторизован'}, status=401)
    
    game_id = request.data.get('game_id')
    if not game_id:
        return Response({'error': 'ID игры не указан'}, status=400)
    
    try:
        user = Users.objects.get(id_user=user_id)
        game = Games.objects.get(id_game=game_id)
        
        # Проверяем, есть ли уже в вишлисте
        try:
            wishlist_item = Wishlists.objects.get(user=user, game=game)
            wishlist_item.delete()
            
            # Логирование удаления из вишлиста
            UserActivityLogger.log_wishlist_action(request, game, "удален из вишлиста")
            
            return Response({
                'success': True, 
                'action': 'removed',
                'message': 'Игра удалена из списка желаемого'
            })
        except Wishlists.DoesNotExist:
            Wishlists.objects.create(user=user, game=game)
            
            # Логирование добавления в вишлист
            UserActivityLogger.log_wishlist_action(request, game, "добавлен в вишлист")
            
            return Response({
                'success': True, 
                'action': 'added',
                'message': 'Игра добавлена в список желаемого'
            })
            
    except Users.DoesNotExist:
        return Response({'error': 'Пользователь не найден'}, status=404)
    except Games.DoesNotExist:
        return Response({'error': 'Игра не найдена'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['DELETE'])
def remove_from_wishlist(request, game_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({'error': 'Не авторизован'}, status=401)
    
    try:
        user = Users.objects.get(id_user=user_id)
        game = Games.objects.get(id_game=game_id)
        
        # Находим и удаляем запись из вишлиста
        wishlist_item = Wishlists.objects.get(user=user, game=game)
        wishlist_item.delete()
        
        return Response({
            'success': True,
            'message': 'Игра удалена из списка желаемого'
        })
        
    except Users.DoesNotExist:
        return Response({'error': 'Пользователь не найден'}, status=404)
    except Games.DoesNotExist:
        return Response({'error': 'Игра не найдена'}, status=404)
    except Wishlists.DoesNotExist:
        return Response({'error': 'Игра не найдена в списке желаемого'}, status=404)

# views.py
@api_view(['POST'])
def add_to_wishlist_api(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({'error': 'Не авторизован'}, status=401)
    
    game_id = request.data.get('game_id')
    if not game_id:
        return Response({'error': 'ID игры не указан'}, status=400)
    
    try:
        user = Users.objects.get(id_user=user_id)
        game = Games.objects.get(id_game=game_id)
        
        # Проверяем, есть ли уже в вишлисте
        wishlist_item, created = Wishlists.objects.get_or_create(
            user=user,
            game=game
        )
        
        if created:
            return Response({
                'success': True, 
                'action': 'added',
                'message': 'Игра добавлена в список желаемого!'
            })
        else:
            return Response({
                'success': True, 
                'action': 'already_exists',
                'message': 'Игра уже в списке желаемого'
            })
            
    except Users.DoesNotExist:
        return Response({'error': 'Пользователь не найден'}, status=404)
    except Games.DoesNotExist:
        return Response({'error': 'Игра не найдена'}, status=404)


@api_view(['DELETE'])
def remove_from_cart(request, game_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({'error': 'Не авторизован'}, status=401)
    
    try:
        game = Games.objects.get(id_game=game_id)
        # Находим и удаляем запись из корзины
        cart_item = Cart.objects.get(user_id=user_id, game_id=game_id)
        cart_item.delete()
        
        # Логирование удаления из корзины
        UserActivityLogger.log_cart_action(request, game, "удален из корзины")
        
        return Response({
            'success': True,
            'message': 'Игра удалена из корзины'
        })
        
    except Cart.DoesNotExist:
        return Response({'error': 'Игра не найдена в корзине'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['POST'])
@login_required
def create_order(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return Response({'error': 'Не авторизован'}, status=401)
    
    try:
        # Получаем товары из корзины пользователя
        cart_items = Cart.objects.filter(user_id=user_id).select_related('game')
        
        if not cart_items:
            return Response({'error': 'Корзина пуста'}, status=400)
        
        # Создаем заказ
        total_cost = sum(item.game.price for item in cart_items)
        order = Orders.objects.create(
            user_id=user_id,
            total_cost=total_cost
        )
        
        # Создаем элементы заказа
        for item in cart_items:
            OrderItems.objects.create(
                order=order,
                game=item.game,
                price_at_time_of_purchase=item.game.price
            )
        
        # Логирование создания заказа
        UserActivityLogger.log_order_creation(request, order)
        
        # Очищаем корзину после создания заказа
        cart_items.delete()
        
        return Response({
            'success': True,
            'message': 'Заказ успешно создан',
            'order_id': order.id_order
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['PUT'])
@login_required
def update_review_api(request, review_id):
    """API для обновления отзыва"""
    try:
        review = Reviews.objects.get(id_review=review_id)
        
        # Проверяем права доступа
        if review.user_id != request.session.get('user_id'):
            return Response({'error': 'Недостаточно прав'}, status=403)
        
        # Обновляем данные
        rating = request.data.get('rating')
        review_text = request.data.get('review_text')
        
        if rating:
            review.rating = rating
        if review_text is not None:
            review.review_text = review_text
            
        review.save()
        
        # Логирование редактирования отзыва
        UserActivityLogger.log_review_action(request, review.game, 'edit_review', review.id_review)
        
        # Обновляем рейтинг игры
        update_game_rating(review.game)
        
        return Response({
            'success': True,
            'message': 'Отзыв обновлен',
            'review': {
                'id': review.id_review,
                'rating': review.rating,
                'review_text': review.review_text,
                'created_at': review.created_at
            }
        })
        
    except Reviews.DoesNotExist:
        return Response({'error': 'Отзыв не найден'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['DELETE'])
@login_required
def delete_review_api(request, review_id):
    """API для удаления отзыва"""
    try:
        review = Reviews.objects.get(id_review=review_id)
        game_id = review.game.id_game
        
        # Проверяем права доступа
        if review.user_id != request.session.get('user_id'):
            return Response({'error': 'Недостаточно прав'}, status=403)
        
        # Логирование удаления отзыва
        UserActivityLogger.log_review_action(request, review.game, 'delete_review', review.id_review)
        
        # Удаляем отзыв
        review.delete()
        
        # Обновляем рейтинг игры
        game = Games.objects.get(id_game=game_id)
        update_game_rating(game)
        
        return Response({
            'success': True,
            'message': 'Отзыв удален'
        })
        
    except Reviews.DoesNotExist:
        return Response({'error': 'Отзыв не найден'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


class UserActivityLogViewSet(viewsets.ModelViewSet):
    queryset = UserActivityLog.objects.all().select_related('user')
    serializer_class = UserActivityLogSerializer
    
    @admin_required
    def list(self, request):
        # Только администраторы могут просматривать логи
        return super().list(request)


@admin_required
def admin_logs(request):
    """Страница просмотра логов пользователей"""
    logs = UserActivityLog.objects.all().select_related('user').order_by('-created_at')
    
    # Фильтрация
    action_filter = request.GET.get('action')
    user_filter = request.GET.get('user')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if action_filter:
        logs = logs.filter(action=action_filter)
    
    if user_filter:
        logs = logs.filter(user_id=user_filter)
    
    if date_from:
        logs = logs.filter(created_at__date__gte=date_from)
    
    if date_to:
        logs = logs.filter(created_at__date__lte=date_to)
    
    # Обработка удаления всех логов
    if request.method == 'POST' and 'delete_all_logs' in request.POST:
        try:
            # Получаем количество логов до удаления
            logs_count = logs.count()
            
            # Удаляем все логи
            logs.delete()
            
            messages.success(request, f'Все логи успешно удалены ({logs_count} записей)')
            return redirect('admin_logs')
            
        except Exception as e:
            messages.error(request, f'Ошибка при удалении логов: {str(e)}')
            return redirect('admin_logs')
    
    # Пагинация
    paginator = Paginator(logs, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Получаем список пользователей для фильтра
    users = Users.objects.all()
    
    context = {
        'active_tab': 'logs',
        'logs': page_obj,
        'users': users,
        'action_choices': UserActivityLog.ACTION_CHOICES,
        'total_logs_count': logs.count()
    }
    
    return render(request, 'admin_logs.html', context)





@admin_required
def admin_backup(request):
    """Страница управления резервными копиями"""
    backups = BackupManager.list_backups()
    
    if request.method == 'POST':
        if 'create_backup' in request.POST:
            # Создание новой резервной копии
            result = BackupManager.create_backup()
            if result['success']:
                messages.success(request, f'Резервная копия создана: {result["filename"]}')
            else:
                messages.error(request, f'Ошибка создания резервной копии: {result["error"]}')
            return redirect('admin_backup')
        
        elif 'restore_backup' in request.POST:
            # ⚠️ БЕЗОПАСНОЕ восстановление из резервной копии
            backup_filename = request.POST.get('backup_filename')
            restore_mode = request.POST.get('restore_mode', 'missing')  # По умолчанию - только отсутствующие
            
            if backup_filename:
                backup_path = os.path.join(settings.BASE_DIR, 'backups', backup_filename)
                if os.path.exists(backup_path):
                    
                    # Дополнительное подтверждение для полного восстановления
                    if restore_mode == 'full':
                        if request.POST.get('confirm_danger') != 'yes':
                            messages.error(request, 
                                'Для полного восстановления требуется подтверждение. '
                                'Отметьте галочку подтверждения.'
                            )
                            return redirect('admin_backup')
                    
                    result = BackupManager.safe_restore_backup(backup_path, restore_mode)
                    if result['success']:
                        messages.success(request, result['message'])
                        if result.get('warnings'):
                            for warning in result['warnings']:
                                messages.warning(request, warning)
                    else:
                        messages.error(request, f'Ошибка восстановления: {result["error"]}')
                else:
                    messages.error(request, 'Файл резервной копии не найден')
            return redirect('admin_backup')
        
        elif 'delete_backup' in request.POST:
            # Удаление резервной копии
            backup_filename = request.POST.get('backup_filename')
            if backup_filename:
                if BackupManager.delete_backup(backup_filename):
                    messages.success(request, 'Резервная копия удалена')
                else:
                    messages.error(request, 'Ошибка удаления резервной копии')
            return redirect('admin_backup')
    
    return render(request, 'admin_backup.html', {
        'active_tab': 'backup',
        'backups': backups
    })

@admin_required
def download_backup(request, filename):
    """Скачивание резервной копии"""
    backup_path = os.path.join(settings.BASE_DIR, 'backups', filename)
    
    if os.path.exists(backup_path):
        with open(backup_path, 'rb') as f:
            response = HttpResponse(f.read(), content_type='application/zip')
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
    else:
        messages.error(request, 'Файл резервной копии не найден')
        return redirect('admin_backup')

@admin_required
def create_backup_api(request):
    """API для создания резервной копии"""
    if request.method == 'POST':
        result = BackupManager.create_backup()
        return JsonResponse(result)
    return JsonResponse({'success': False, 'error': 'Метод не разрешен'})

def password_reset_request(request):
    """Страница запроса сброса пароля с подтверждением email"""
    if request.method == 'POST':
        email = request.POST.get('email')
        confirm_email = request.POST.get('confirm_email')
        
        try:
            user = Users.objects.get(login=email)
            
            # Проверяем, что email совпадает в обоих полях
            if email != confirm_email:
                messages.error(request, 'Email адреса не совпадают')
                return render(request, 'password_reset.html', {'email': email})
            
            # Проверяем, что пользователь существует
            if user:
                # Сохраняем данные в сессии для подтверждения
                request.session['reset_email'] = email
                request.session['reset_verified'] = True
                
                # Логирование успешной верификации
                UserActivityLogger.log_activity(request, 'password_reset_verified', 
                                              f'Успешная верификация email для сброса пароля: {email}')
                
                messages.success(request, 'Email подтвержден! Теперь установите новый пароль.')
                return redirect('password_reset_confirm')
            
        except Users.DoesNotExist:
            messages.error(request, 'Пользователь с таким email не найден')
    
    return render(request, 'password_reset.html')


def password_reset_confirm(request):
    """Страница установки нового пароля после верификации email"""
    # Проверяем, что пользователь прошел верификацию
    if not request.session.get('reset_verified'):
        messages.error(request, 'Сначала подтвердите ваш email')
        return redirect('password_reset')
    
    email = request.session.get('reset_email')
    if not email:
        messages.error(request, 'Сессия истекла. Пожалуйста, начните заново.')
        return redirect('password_reset')
    
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password != confirm_password:
            messages.error(request, 'Пароли не совпадают')
            return render(request, 'password_reset_confirm.html', {'email': email})
        
        if len(new_password) < 6:
            messages.error(request, 'Пароль должен содержать минимум 6 символов')
            return render(request, 'password_reset_confirm.html', {'email': email})
        
        try:
            user = Users.objects.get(login=email)
            
            # Устанавливаем новый пароль
            user.password_hash = make_password(new_password)
            user.save()
            
            # Логирование смены пароля
            UserActivityLogger.log_activity(request, 'password_reset_complete', 
                                          f'Пароль успешно сброшен для: {email}')
            
            # Очищаем сессию
            if 'reset_email' in request.session:
                del request.session['reset_email']
            if 'reset_verified' in request.session:
                del request.session['reset_verified']
            
            messages.success(request, 'Пароль успешно изменен! Теперь вы можете войти с новым паролем.')
            return redirect('login')
            
        except Users.DoesNotExist:
            messages.error(request, 'Пользователь не найден')
            return redirect('password_reset')
    
    return render(request, 'password_reset_confirm.html', {'email': email})


