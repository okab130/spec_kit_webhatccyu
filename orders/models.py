from django.db import models
from django.conf import settings
from contracts.models import Contract
from django.utils import timezone


class PurchaseOrder(models.Model):
    STATUS_CHOICES = [
        ('draft', '下書き'),
        ('issued', '発行済み'),
        ('confirmed', '確認済み'),
        ('in_progress', '進行中'),
        ('delivered', '納品済み'),
        ('completed', '完了'),
        ('cancelled', 'キャンセル'),
    ]
    
    order_number = models.CharField('発注番号', max_length=50, unique=True)
    contract = models.ForeignKey(Contract, on_delete=models.PROTECT, verbose_name='契約')
    order_date = models.DateField('発注日', default=timezone.now)
    delivery_location = models.CharField('納品場所', max_length=200)
    delivery_date = models.DateField('納品希望日')
    total_amount = models.DecimalField('発注金額', max_digits=12, decimal_places=0)
    notes = models.TextField('備考', blank=True)
    status = models.CharField('ステータス', max_length=20, choices=STATUS_CHOICES, default='draft')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name='作成者')
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'purchase_orders'
        verbose_name = '発注書'
        verbose_name_plural = '発注書'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.order_number} - {self.contract.quotation.supplier.company_name}"


class PurchaseOrderItem(models.Model):
    order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='items', verbose_name='発注書')
    item_name = models.CharField('品名', max_length=200)
    quantity = models.DecimalField('数量', max_digits=10, decimal_places=2)
    unit = models.CharField('単位', max_length=20, default='式')
    unit_price = models.DecimalField('単価', max_digits=12, decimal_places=0)
    amount = models.DecimalField('金額', max_digits=12, decimal_places=0)
    notes = models.TextField('備考', blank=True)
    
    class Meta:
        db_table = 'purchase_order_items'
        verbose_name = '発注明細'
        verbose_name_plural = '発注明細'
    
    def __str__(self):
        return f"{self.order.order_number} - {self.item_name}"
