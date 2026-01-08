from django.db import models
from django.conf import settings
from acceptances.models import Acceptance
from suppliers.models import Supplier


class Invoice(models.Model):
    """請求書モデル"""
    STATUS_CHOICES = [
        ('draft', '下書き'),
        ('submitted', '提出済み'),
        ('approved', '承認済み'),
        ('paid', '支払済み'),
        ('rejected', '差戻し'),
    ]
    
    invoice_number = models.CharField('請求書番号', max_length=50, unique=True)
    acceptance = models.ForeignKey(Acceptance, on_delete=models.CASCADE, related_name='invoices', verbose_name='検収')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='invoices', verbose_name='サプライヤー')
    invoice_date = models.DateField('請求日')
    payment_due_date = models.DateField('支払期限')
    subtotal = models.DecimalField('小計', max_digits=12, decimal_places=0, default=0)
    tax = models.DecimalField('消費税', max_digits=12, decimal_places=0, default=0)
    total = models.DecimalField('合計金額', max_digits=12, decimal_places=0, default=0)
    notes = models.TextField('備考', blank=True, null=True)
    status = models.CharField('ステータス', max_length=20, choices=STATUS_CHOICES, default='draft')
    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='submitted_invoices', verbose_name='提出者')
    submitted_at = models.DateTimeField('提出日時', blank=True, null=True)
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'webhaccyu\".\"invoices'
        verbose_name = '請求書'
        verbose_name_plural = '請求書'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.invoice_number} - {self.supplier.company_name}"
    
    def save(self, *args, **kwargs):
        if not self.invoice_number:
            from datetime import datetime
            date_str = datetime.now().strftime('%Y%m%d')
            last_invoice = Invoice.objects.filter(invoice_number__startswith=f'INV-{date_str}').order_by('-invoice_number').first()
            if last_invoice:
                last_seq = int(last_invoice.invoice_number.split('-')[-1])
                new_seq = last_seq + 1
            else:
                new_seq = 1
            self.invoice_number = f'INV-{date_str}-{new_seq:04d}'
        super().save(*args, **kwargs)


class InvoiceItem(models.Model):
    """請求書明細モデル"""
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items', verbose_name='請求書')
    item_name = models.CharField('品目名', max_length=255)
    quantity = models.DecimalField('数量', max_digits=10, decimal_places=2)
    unit = models.CharField('単位', max_length=20)
    unit_price = models.DecimalField('単価', max_digits=12, decimal_places=0)
    amount = models.DecimalField('金額', max_digits=12, decimal_places=0)
    notes = models.TextField('備考', blank=True, null=True)
    
    class Meta:
        db_table = 'webhaccyu\".\"invoice_items'
        verbose_name = '請求書明細'
        verbose_name_plural = '請求書明細'
    
    def __str__(self):
        return f"{self.invoice.invoice_number} - {self.item_name}"


class Payment(models.Model):
    """支払モデル"""
    STATUS_CHOICES = [
        ('scheduled', '支払予定'),
        ('processing', '処理中'),
        ('completed', '支払完了'),
        ('cancelled', 'キャンセル'),
    ]
    
    payment_number = models.CharField('支払番号', max_length=50, unique=True)
    invoice = models.OneToOneField(Invoice, on_delete=models.CASCADE, related_name='payment', verbose_name='請求書')
    payment_date = models.DateField('支払日')
    payment_amount = models.DecimalField('支払金額', max_digits=12, decimal_places=0)
    payment_method = models.CharField('支払方法', max_length=50, default='銀行振込')
    transfer_fee = models.DecimalField('振込手数料', max_digits=12, decimal_places=0, default=0)
    notes = models.TextField('備考', blank=True, null=True)
    status = models.CharField('ステータス', max_length=20, choices=STATUS_CHOICES, default='scheduled')
    processed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='processed_payments', verbose_name='処理者')
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_payments', verbose_name='承認者')
    approved_at = models.DateTimeField('承認日時', blank=True, null=True)
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'webhaccyu\".\"payments'
        verbose_name = '支払'
        verbose_name_plural = '支払'
        ordering = ['-payment_date']
    
    def __str__(self):
        return f"{self.payment_number} - {self.invoice.supplier.company_name}"
    
    def save(self, *args, **kwargs):
        if not self.payment_number:
            from datetime import datetime
            date_str = datetime.now().strftime('%Y%m%d')
            last_payment = Payment.objects.filter(payment_number__startswith=f'PAY-{date_str}').order_by('-payment_number').first()
            if last_payment:
                last_seq = int(last_payment.payment_number.split('-')[-1])
                new_seq = last_seq + 1
            else:
                new_seq = 1
            self.payment_number = f'PAY-{date_str}-{new_seq:04d}'
        super().save(*args, **kwargs)
