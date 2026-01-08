from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Supplier

User = get_user_model()


class SupplierModelTest(TestCase):
    """サプライヤーモデルのテスト"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='supplier@example.com',
            password='TestPass123!',
            user_type='supplier'
        )
    
    def test_create_supplier(self):
        """サプライヤー作成のテスト"""
        supplier = Supplier.objects.create(
            user=self.user,
            company_name='テスト株式会社',
            company_code='SUP001',
            postal_code='1000001',
            address='東京都千代田区千代田1-1',
            phone='03-1234-5678',
            contact_person='田中太郎'
        )
        self.assertEqual(supplier.company_name, 'テスト株式会社')
        self.assertEqual(supplier.registration_status, 'pending')
        self.assertFalse(supplier.is_approved)
        self.assertEqual(supplier.storage_quota, 10 * 1024 * 1024 * 1024)  # 10GB
        self.assertEqual(supplier.storage_used, 0)
    
    def test_company_code_unique(self):
        """会社コード一意性のテスト"""
        Supplier.objects.create(
            user=self.user,
            company_name='テスト株式会社',
            company_code='SUP001'
        )
        user2 = User.objects.create_user(
            email='supplier2@example.com',
            password='TestPass123!'
        )
        with self.assertRaises(Exception):
            Supplier.objects.create(
                user=user2,
                company_name='別会社',
                company_code='SUP001'
            )
    
    def test_supplier_str(self):
        """__str__メソッドのテスト"""
        supplier = Supplier.objects.create(
            user=self.user,
            company_name='テスト株式会社',
            company_code='SUP001'
        )
        self.assertEqual(str(supplier), 'テスト株式会社')
    
    def test_approval_status(self):
        """承認ステータス変更のテスト"""
        supplier = Supplier.objects.create(
            user=self.user,
            company_name='テスト株式会社',
            company_code='SUP001'
        )
        approver = User.objects.create_user(
            email='admin@example.com',
            password='AdminPass123!',
            is_staff=True
        )
        
        supplier.is_approved = True
        supplier.registration_status = 'approved'
        supplier.approved_by = approver
        supplier.save()
        
        self.assertTrue(supplier.is_approved)
        self.assertEqual(supplier.registration_status, 'approved')
        self.assertEqual(supplier.approved_by, approver)


class SupplierRegistrationTest(TestCase):
    """サプライヤー登録機能のテスト"""
    
    def setUp(self):
        self.client = Client()
        self.register_url = reverse('suppliers:register')
    
    def test_registration_page_accessible(self):
        """登録ページへのアクセステスト"""
        response = self.client.get(self.register_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'suppliers/register.html')
    
    def test_registration_success(self):
        """登録成功のテスト"""
        data = {
            'company_name': 'テスト株式会社',
            'postal_code': '1000001',
            'address': '東京都千代田区千代田1-1',
            'phone': '03-1234-5678',
            'contact_person': '田中太郎',
            'email': 'supplier@example.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!'
        }
        response = self.client.post(self.register_url, data)
        
        self.assertEqual(Supplier.objects.count(), 1)
        supplier = Supplier.objects.first()
        self.assertEqual(supplier.company_name, 'テスト株式会社')
        self.assertEqual(supplier.registration_status, 'pending')
        self.assertFalse(supplier.user.is_active)
    
    def test_registration_duplicate_email(self):
        """重複メールアドレスでの登録テスト"""
        User.objects.create_user(
            email='supplier@example.com',
            password='ExistingPass123!'
        )
        
        data = {
            'company_name': 'テスト株式会社',
            'email': 'supplier@example.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!'
        }
        response = self.client.post(self.register_url, data)
        
        # エラーが返されることを確認
        self.assertEqual(response.status_code, 200)
        self.assertIn('form', response.context)
