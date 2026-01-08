from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from suppliers.models import Supplier

User = get_user_model()


class UserModelTest(TestCase):
    """ユーザーモデルのテスト"""
    
    def setUp(self):
        self.user_data = {
            'email': 'test@example.com',
            'password': 'TestPass123!',
            'first_name': '太郎',
            'last_name': '山田',
        }
    
    def test_create_user(self):
        """ユーザー作成のテスト"""
        user = User.objects.create_user(
            email=self.user_data['email'],
            password=self.user_data['password'],
            first_name=self.user_data['first_name'],
            last_name=self.user_data['last_name']
        )
        self.assertEqual(user.email, self.user_data['email'])
        self.assertTrue(user.check_password(self.user_data['password']))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
    
    def test_create_superuser(self):
        """スーパーユーザー作成のテスト"""
        admin = User.objects.create_superuser(
            email='admin@example.com',
            password='AdminPass123!'
        )
        self.assertTrue(admin.is_active)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
    
    def test_email_required(self):
        """メールアドレス必須のテスト"""
        with self.assertRaises(ValueError):
            User.objects.create_user(email='', password='TestPass123!')
    
    def test_email_unique(self):
        """メールアドレス一意性のテスト"""
        User.objects.create_user(
            email='test@example.com',
            password='TestPass123!'
        )
        with self.assertRaises(Exception):
            User.objects.create_user(
                email='test@example.com',
                password='AnotherPass123!'
            )
    
    def test_user_type_default(self):
        """ユーザータイプのデフォルト値テスト"""
        user = User.objects.create_user(
            email='test@example.com',
            password='TestPass123!'
        )
        self.assertEqual(user.user_type, 'internal')
    
    def test_is_first_login_default(self):
        """初回ログインフラグのデフォルト値テスト"""
        user = User.objects.create_user(
            email='test@example.com',
            password='TestPass123!'
        )
        self.assertTrue(user.is_first_login)


class LoginViewTest(TestCase):
    """ログイン機能のテスト"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@example.com',
            password='TestPass123!',
            is_first_login=False
        )
        self.login_url = reverse('accounts:login')
    
    def test_login_page_accessible(self):
        """ログインページへのアクセステスト"""
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')
    
    def test_login_success(self):
        """ログイン成功のテスト"""
        response = self.client.post(self.login_url, {
            'username': 'test@example.com',
            'password': 'TestPass123!'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.wsgi_request.user.is_authenticated)
    
    def test_login_invalid_credentials(self):
        """無効な認証情報でのログインテスト"""
        response = self.client.post(self.login_url, {
            'username': 'test@example.com',
            'password': 'WrongPassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
    
    def test_login_inactive_user(self):
        """無効化されたユーザーのログインテスト"""
        self.user.is_active = False
        self.user.save()
        response = self.client.post(self.login_url, {
            'username': 'test@example.com',
            'password': 'TestPass123!'
        })
        self.assertFalse(response.wsgi_request.user.is_authenticated)
