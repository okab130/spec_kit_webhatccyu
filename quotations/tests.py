from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from decimal import Decimal
from datetime import date, timedelta
from .models import QuotationRequest, QuotationRequestItem, Quotation, QuotationItem
from suppliers.models import Supplier

User = get_user_model()


class QuotationRequestModelTest(TestCase):
    """見積依頼モデルのテスト"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='internal@example.com',
            password='TestPass123!',
            user_type='internal'
        )
    
    def test_create_quotation_request(self):
        """見積依頼作成のテスト"""
        request = QuotationRequest.objects.create(
            request_number='QR-20260108-0001',
            title='テスト見積依頼',
            contract_type='software_purchase',
            description='テスト説明',
            budget=Decimal('1000000'),
            response_deadline=date.today() + timedelta(days=7),
            created_by=self.user
        )
        self.assertEqual(request.title, 'テスト見積依頼')
        self.assertEqual(request.status, 'draft')
        self.assertEqual(request.contract_type, 'software_purchase')
    
    def test_quotation_request_str(self):
        """__str__メソッドのテスト"""
        request = QuotationRequest.objects.create(
            request_number='QR-20260108-0001',
            title='テスト見積依頼',
            created_by=self.user
        )
        self.assertIn('QR-20260108-0001', str(request))
    
    def test_add_item_to_request(self):
        """見積依頼明細追加のテスト"""
        request = QuotationRequest.objects.create(
            request_number='QR-20260108-0001',
            title='テスト見積依頼',
            created_by=self.user
        )
        item = QuotationRequestItem.objects.create(
            request=request,
            item_name='テスト商品',
            quantity=10,
            unit='個',
            unit_price=Decimal('1000'),
            amount=Decimal('10000')
        )
        self.assertEqual(request.items.count(), 1)
        self.assertEqual(item.amount, Decimal('10000'))


class QuotationModelTest(TestCase):
    """見積回答モデルのテスト"""
    
    def setUp(self):
        self.internal_user = User.objects.create_user(
            email='internal@example.com',
            password='TestPass123!',
            user_type='internal'
        )
        self.supplier_user = User.objects.create_user(
            email='supplier@example.com',
            password='TestPass123!',
            user_type='supplier'
        )
        self.supplier = Supplier.objects.create(
            user=self.supplier_user,
            company_name='テストサプライヤー',
            company_code='SUP001',
            is_approved=True,
            registration_status='approved'
        )
        self.request = QuotationRequest.objects.create(
            request_number='QR-20260108-0001',
            title='テスト見積依頼',
            created_by=self.internal_user
        )
    
    def test_create_quotation(self):
        """見積回答作成のテスト"""
        quotation = Quotation.objects.create(
            quotation_number='QT-20260108-0001',
            request=self.request,
            supplier=self.supplier,
            valid_until=date.today() + timedelta(days=30),
            delivery_date=date.today() + timedelta(days=60),
            payment_terms='月末締め翌月末払い',
            subtotal=Decimal('100000'),
            tax=Decimal('10000'),
            total=Decimal('110000')
        )
        self.assertEqual(quotation.supplier, self.supplier)
        self.assertEqual(quotation.status, 'submitted')
        self.assertEqual(quotation.total, Decimal('110000'))
    
    def test_quotation_str(self):
        """__str__メソッドのテスト"""
        quotation = Quotation.objects.create(
            quotation_number='QT-20260108-0001',
            request=self.request,
            supplier=self.supplier,
            total=Decimal('110000')
        )
        self.assertIn('QT-20260108-0001', str(quotation))
    
    def test_add_item_to_quotation(self):
        """見積回答明細追加のテスト"""
        quotation = Quotation.objects.create(
            quotation_number='QT-20260108-0001',
            request=self.request,
            supplier=self.supplier,
            total=Decimal('110000')
        )
        item = QuotationItem.objects.create(
            quotation=quotation,
            item_name='テスト商品',
            quantity=10,
            unit='個',
            unit_price=Decimal('10000'),
            amount=Decimal('100000')
        )
        self.assertEqual(quotation.items.count(), 1)
        self.assertEqual(item.amount, Decimal('100000'))


class QuotationRequestViewTest(TestCase):
    """見積依頼ビューのテスト"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='internal@example.com',
            password='TestPass123!',
            user_type='internal',
            is_first_login=False
        )
        self.client.login(username='internal@example.com', password='TestPass123!')
        self.list_url = reverse('quotations:request_list')
    
    def test_request_list_accessible(self):
        """見積依頼一覧へのアクセステスト"""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'quotations/request_list.html')
