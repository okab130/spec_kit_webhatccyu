from django.db import models
from django.conf import settings
from quotations.models import Quotation
from django.utils import timezone


class Contract(models.Model):
    STATUS_CHOICES = [
        ('draft', '下書き'),
        ('pending', '承認待ち'),
        ('approved', '承認済み'),
        ('active', '有効'),
        ('completed', '完了'),
        ('cancelled', 'キャンセル'),
    ]
    
    contract_number = models.CharField('契約番号', max_length=50, unique=True)
    quotation = models.ForeignKey(Quotation, on_delete=models.PROTECT, verbose_name='見積')
    contract_date = models.DateField('契約日', default=timezone.now)
    start_date = models.DateField('契約開始日')
    end_date = models.DateField('契約終了日', null=True, blank=True)
    contract_amount = models.DecimalField('契約金額', max_digits=12, decimal_places=0)
    terms = models.TextField('契約条件', blank=True)
    status = models.CharField('ステータス', max_length=20, choices=STATUS_CHOICES, default='draft')
    contract_file = models.FileField('契約書ファイル', upload_to='contracts/%Y/%m/', null=True, blank=True)
    notes = models.TextField('備考', blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name='作成者')
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'contracts'
        verbose_name = '契約'
        verbose_name_plural = '契約'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.contract_number} - {self.quotation.supplier.company_name}"


class ContractItem(models.Model):
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='items', verbose_name='契約')
    item_name = models.CharField('品名', max_length=200)
    quantity = models.DecimalField('数量', max_digits=10, decimal_places=2)
    unit = models.CharField('単位', max_length=20, default='式')
    unit_price = models.DecimalField('単価', max_digits=12, decimal_places=0)
    amount = models.DecimalField('金額', max_digits=12, decimal_places=0)
    notes = models.TextField('備考', blank=True)
    
    class Meta:
        db_table = 'contract_items'
        verbose_name = '契約明細'
        verbose_name_plural = '契約明細'
    
    def __str__(self):
        return f"{self.contract.contract_number} - {self.item_name}"
