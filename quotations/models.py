from django.db import models
from django.conf import settings
from suppliers.models import Supplier
from django.utils import timezone


class QuotationRequest(models.Model):
    """見積依頼モデル"""
    CONTRACT_TYPE_CHOICES = [
        ('construction', '工事契約'),
        ('software_lump_sum', 'ソフト一括契約'),
        ('software_contract', 'ソフト請負契約'),
        ('work_contract', '作業請負'),
        ('dispatch', '派遣'),
        ('equipment_purchase', '備品購入'),
        ('device_purchase', '機器購入'),
    ]
    
    STATUS_CHOICES = [
        ('draft', '下書き'),
        ('sent', '送信済み'),
        ('responded', '回答あり'),
        ('selected', '選定済み'),
        ('closed', '終了'),
    ]
    
    request_number = models.CharField('見積依頼番号', max_length=50, unique=True)
    title = models.CharField('件名', max_length=200)
    contract_type = models.CharField('契約種類', max_length=50, choices=CONTRACT_TYPE_CHOICES)
    description = models.TextField('依頼内容')
    budget = models.DecimalField('予算額', max_digits=12, decimal_places=0, null=True, blank=True)
    response_deadline = models.DateField('回答期限')
    delivery_location = models.CharField('納品場所', max_length=200, blank=True)
    desired_delivery_date = models.DateField('希望納期', null=True, blank=True)
    notes = models.TextField('備考', blank=True)
    status = models.CharField('ステータス', max_length=20, choices=STATUS_CHOICES, default='draft')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='quotation_requests')
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'quotation_requests'
        ordering = ['-created_at']
        verbose_name = '見積依頼'
        verbose_name_plural = '見積依頼'
    
    def __str__(self):
        return f"{self.request_number} - {self.title}"
    
    def get_contract_type_display_value(self):
        return dict(self.CONTRACT_TYPE_CHOICES).get(self.contract_type, '')


class QuotationRequestItem(models.Model):
    """見積依頼明細モデル"""
    request = models.ForeignKey(QuotationRequest, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField('品名', max_length=200)
    quantity = models.DecimalField('数量', max_digits=10, decimal_places=2)
    unit = models.CharField('単位', max_length=20)
    unit_price = models.DecimalField('単価', max_digits=12, decimal_places=0, null=True, blank=True)
    amount = models.DecimalField('金額', max_digits=12, decimal_places=0, null=True, blank=True)
    notes = models.TextField('備考', blank=True)
    
    class Meta:
        db_table = 'quotation_request_items'
        ordering = ['id']
        verbose_name = '見積依頼明細'
        verbose_name_plural = '見積依頼明細'
    
    def __str__(self):
        return f"{self.request.request_number} - {self.item_name}"


class QuotationRequestSupplier(models.Model):
    """見積依頼サプライヤー（中間テーブル）"""
    request = models.ForeignKey(QuotationRequest, on_delete=models.CASCADE, related_name='request_suppliers')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='quotation_requests')
    notified_at = models.DateTimeField('通知日時', null=True, blank=True)
    responded_at = models.DateTimeField('回答日時', null=True, blank=True)
    
    class Meta:
        db_table = 'quotation_request_suppliers'
        unique_together = ['request', 'supplier']
        verbose_name = '見積依頼サプライヤー'
        verbose_name_plural = '見積依頼サプライヤー'
    
    def __str__(self):
        return f"{self.request.request_number} - {self.supplier.company_name}"


class Quotation(models.Model):
    """見積モデル"""
    STATUS_CHOICES = [
        ('draft', '下書き'),
        ('submitted', '提出済み'),
        ('selected', '選定済み'),
        ('rejected', '不採用'),
    ]
    
    quotation_number = models.CharField('見積番号', max_length=50, unique=True)
    request = models.ForeignKey(QuotationRequest, on_delete=models.CASCADE, related_name='quotations')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='quotations')
    valid_until = models.DateField('見積有効期限')
    delivery_date = models.DateField('納期', null=True, blank=True)
    payment_terms = models.CharField('支払条件', max_length=200, blank=True)
    subtotal = models.DecimalField('小計', max_digits=12, decimal_places=0, default=0)
    tax = models.DecimalField('消費税', max_digits=12, decimal_places=0, default=0)
    total = models.DecimalField('合計', max_digits=12, decimal_places=0, default=0)
    notes = models.TextField('備考', blank=True)
    status = models.CharField('ステータス', max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'quotations'
        ordering = ['-created_at']
        verbose_name = '見積'
        verbose_name_plural = '見積'
    
    def __str__(self):
        return f"{self.quotation_number} - {self.supplier.company_name}"
    
    def calculate_totals(self):
        """合計金額を計算"""
        from decimal import Decimal
        self.subtotal = sum(item.amount or Decimal('0') for item in self.items.all())
        self.tax = int(self.subtotal * Decimal('0.1'))  # 消費税10%
        self.total = self.subtotal + self.tax
        self.save()


class QuotationItem(models.Model):
    """見積明細モデル"""
    quotation = models.ForeignKey(Quotation, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField('品名', max_length=200)
    quantity = models.DecimalField('数量', max_digits=10, decimal_places=2)
    unit = models.CharField('単位', max_length=20)
    unit_price = models.DecimalField('単価', max_digits=12, decimal_places=0)
    amount = models.DecimalField('金額', max_digits=12, decimal_places=0)
    notes = models.TextField('備考', blank=True)
    
    class Meta:
        db_table = 'quotation_items'
        ordering = ['id']
        verbose_name = '見積明細'
        verbose_name_plural = '見積明細'
    
    def __str__(self):
        return f"{self.quotation.quotation_number} - {self.item_name}"
    
    def save(self, *args, **kwargs):
        """保存時に金額を自動計算"""
        self.amount = int(self.quantity * self.unit_price)
        super().save(*args, **kwargs)
