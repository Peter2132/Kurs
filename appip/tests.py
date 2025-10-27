from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.hashers import make_password, check_password
from .models import Users, Games, Reviews, Orders, Cart, Wishlists, Roles, Developers, Genres
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

class UserAuthenticationTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.user_role = Roles.objects.create(
            id_role=2,
            role_name='Пользователь'
        )
        self.admin_role = Roles.objects.create(
            id_role=1,
            role_name='Администратор'
        )
        
        self.developer = Developers.objects.create(
            id_developer=1,
            developers_name='Test Developer'
        )
        
        self.user = Users.objects.create(
            login='test@example.com',
            password_hash=make_password('password123'),
            firstname='Test',
            surname='User',
            role=self.user_role
        )
        
        self.game = Games.objects.create(
            title='Test Game',
            price=29.99,
            description='Test description',
            developer=self.developer
        )

    def test_user_registration(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser@example.com',
            'password': 'newpassword123',
            'confirm_password': 'newpassword123',
            'first_name': 'New',
            'last_name': 'User'
        })
        
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('home'))
        self.assertTrue(Users.objects.filter(login='newuser@example.com').exists())

    def test_user_login(self):
        response = self.client.post(reverse('login'), {
            'username': 'test@example.com',
            'password': 'password123'
        })
        
        self.assertEqual(response.status_code, 302)
        session = self.client.session
        self.assertEqual(session['user_id'], self.user.id_user)

    def test_user_logout(self):
        self.client.post(reverse('login'), {
            'username': 'test@example.com',
            'password': 'password123'
        })
        
        response = self.client.get(reverse('logout'))
        
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('home'))
        session = self.client.session
        self.assertNotIn('user_id', session)

    def test_password_reset_flow(self):
        response = self.client.post(reverse('password_reset'), {
            'email': 'test@example.com',
            'confirm_email': 'test@example.com'
        })
        
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('password_reset_confirm'))
        
        session = self.client.session
        self.assertTrue(session['reset_verified'])
        self.assertEqual(session['reset_email'], 'test@example.com')
        
        response = self.client.post(reverse('password_reset_confirm'), {
            'new_password': 'newsecurepassword123',
            'confirm_password': 'newsecurepassword123'
        })
        
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('login'))
        
        user = Users.objects.get(login='test@example.com')
        self.assertTrue(check_password('newsecurepassword123', user.password_hash))


class GameViewsTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.user_role = Roles.objects.create(
            id_role=2,
            role_name='Пользователь'
        )
        self.developer = Developers.objects.create(
            id_developer=1,
            developers_name='Test Developer'
        )
        self.user = Users.objects.create(
            login='test@example.com',
            password_hash=make_password('password123'),
            firstname='Test',
            surname='User',
            role=self.user_role
        )
        self.game = Games.objects.create(
            title='Test Game',
            price=29.99,
            description='Test description',
            developer=self.developer
        )

    def test_game_list_view(self):
        response = self.client.get(reverse('games'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Game')
        self.assertTemplateUsed(response, 'games.html')

    def test_game_detail_view(self):
        response = self.client.get(reverse('game_detail', args=[self.game.id_game]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.game.title)
        self.assertTemplateUsed(response, 'game_detail.html')

    def test_search_functionality(self):
        response = self.client.get(reverse('search'), {'q': 'Test'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Game')


class ReviewTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.user_role = Roles.objects.create(
            id_role=2,
            role_name='Пользователь'
        )
        self.developer = Developers.objects.create(
            id_developer=1,
            developers_name='Test Developer'
        )
        self.user = Users.objects.create(
            login='test@example.com',
            password_hash=make_password('password123'),
            firstname='Test',
            surname='User',
            role=self.user_role
        )
        self.game = Games.objects.create(
            title='Test Game',
            price=29.99,
            developer=self.developer
        )

    def test_add_review_authenticated(self):
        self.client.post(reverse('login'), {
            'username': 'test@example.com',
            'password': 'password123'
        })
        
        response = self.client.post(reverse('add_review', args=[self.game.id_game]), {
            'rating': 5,
            'review_text': 'Great game!'
        })
        
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Reviews.objects.filter(game=self.game, user=self.user).exists())

    def test_add_review_unauthenticated(self):
        response = self.client.post(reverse('add_review', args=[self.game.id_game]), {
            'rating': 5,
            'review_text': 'Great game!'
        })
        
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/login/'))


class CartAndWishlistTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.user_role = Roles.objects.create(
            id_role=2,
            role_name='Пользователь'
        )
        self.developer = Developers.objects.create(
            id_developer=1,
            developers_name='Test Developer'
        )
        self.user = Users.objects.create(
            login='test@example.com',
            password_hash=make_password('password123'),
            firstname='Test',
            surname='User',
            role=self.user_role
        )
        self.game = Games.objects.create(
            title='Test Game',
            price=29.99,
            developer=self.developer
        )

    def test_add_to_wishlist(self):
        self.client.post(reverse('login'), {
            'username': 'test@example.com',
            'password': 'password123'
        })
        
        response = self.client.post(reverse('toggle_wishlist_api'), {
            'game_id': self.game.id_game
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertTrue(response_data['success'])
        self.assertTrue(Wishlists.objects.filter(user=self.user, game=self.game).exists())

    def test_remove_from_cart(self):
        cart_item = Cart.objects.create(user=self.user, game=self.game)
        
        self.client.post(reverse('login'), {
            'username': 'test@example.com',
            'password': 'password123'
        })
        
        response = self.client.delete(reverse('remove_from_cart', args=[self.game.id_game]))
        
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertTrue(response_data['success'])
        self.assertFalse(Cart.objects.filter(user=self.user, game=self.game).exists())


class AdminTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.admin_role = Roles.objects.create(
            id_role=1,
            role_name='Администратор'
        )
        self.user_role = Roles.objects.create(
            id_role=2,
            role_name='Пользователь'
        )
        
        self.admin_user = Users.objects.create(
            login='admin@example.com',
            password_hash=make_password('admin123'),
            firstname='Admin',
            surname='User',
            role=self.admin_role
        )
        
        self.regular_user = Users.objects.create(
            login='user@example.com',
            password_hash=make_password('user123'),
            firstname='Regular',
            surname='User',
            role=self.user_role
        )

    def test_admin_access_granted(self):
        self.client.post(reverse('login'), {
            'username': 'admin@example.com',
            'password': 'admin123'
        })
        
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_admin_access_denied(self):
        self.client.post(reverse('login'), {
            'username': 'user@example.com',
            'password': 'user123'
        })
        
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('home'))


class APITests(TestCase):
    def setUp(self):
        self.client = Client()
        
        self.user_role = Roles.objects.create(
            id_role=2,
            role_name='Пользователь'
        )
        self.developer = Developers.objects.create(
            id_developer=1,
            developers_name='Test Developer'
        )
        self.user = Users.objects.create(
            login='test@example.com',
            password_hash=make_password('password123'),
            firstname='Test',
            surname='User',
            role=self.user_role
        )
        self.game = Games.objects.create(
            title='Test Game',
            price=29.99,
            developer=self.developer
        )

    def test_wishlist_api(self):
        self.client.post(reverse('login'), {
            'username': 'test@example.com',
            'password': 'password123'
        })
        
        response = self.client.post(reverse('toggle_wishlist_api'), {
            'game_id': self.game.id_game
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertTrue(Wishlists.objects.filter(user=self.user, game=self.game).exists())

    def test_order_creation_api(self):
        Cart.objects.create(user=self.user, game=self.game)
        
        self.client.post(reverse('login'), {
            'username': 'test@example.com',
            'password': 'password123'
        })
        
        response = self.client.post(reverse('create_order'))
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertTrue(Orders.objects.filter(user=self.user).exists())
        self.assertFalse(Cart.objects.filter(user=self.user).exists())


class ErrorHandlingTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_404_page(self):
        response = self.client.get('/nonexistent-page/')
        self.assertEqual(response.status_code, 404)

    def test_invalid_game_id(self):
        response = self.client.get(reverse('game_detail', args=[99999]))
        self.assertEqual(response.status_code, 404)


class ModelTests(TestCase):
    def setUp(self):
        self.user_role = Roles.objects.create(
            id_role=2,
            role_name='Пользователь'
        )
        self.developer = Developers.objects.create(
            id_developer=1,
            developers_name='Test Developer'
        )
        self.user = Users.objects.create(
            login='test@example.com',
            password_hash=make_password('password123'),
            firstname='Test',
            surname='User',
            role=self.user_role
        )
        self.game = Games.objects.create(
            title='Test Game',
            price=29.99,
            description='Test description',
            developer=self.developer
        )

    def test_user_creation(self):
        self.assertEqual(self.user.login, 'test@example.com')
        self.assertEqual(self.user.firstname, 'Test')
        self.assertEqual(self.user.surname, 'User')
        self.assertEqual(self.user.role.role_name, 'Пользователь')

    def test_game_creation(self):
        self.assertEqual(self.game.title, 'Test Game')
        self.assertEqual(self.game.price, 29.99)
        self.assertEqual(self.game.developer.developers_name, 'Test Developer')

    def test_game_genres_property(self):
        genre = Genres.objects.create(
            id_genre=1,
            genres_name='Action'
        )
        
        from .models import GameGenres
        GameGenres.objects.create(
            game=self.game,
            genre=genre
        )
        
        genres = self.game.genres
        self.assertEqual(genres.count(), 1)
        self.assertEqual(genres.first().genres_name, 'Action')

    def test_game_image_url(self):
        self.game.main_image_url = 'test.jpg'
        self.assertEqual(self.game.image_url, '/media/games/test.jpg')
        
        self.game.main_image_url = None
        self.assertEqual(self.game.image_url, '/media/games/default.jpg')


class FormValidationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user_role = Roles.objects.create(
            id_role=2,
            role_name='Пользователь'
        )

    def test_registration_password_mismatch(self):
        response = self.client.post(reverse('register'), {
            'username': 'test@example.com',
            'password': 'password123',
            'confirm_password': 'differentpassword',
            'first_name': 'Test',
            'last_name': 'User'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Пароли не совпадают')

    def test_registration_short_password(self):
        response = self.client.post(reverse('register'), {
            'username': 'test@example.com',
            'password': '123',
            'confirm_password': '123',
            'first_name': 'Test',
            'last_name': 'User'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Пароль должен содержать минимум 6 символов')