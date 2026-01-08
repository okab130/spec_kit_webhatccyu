from django.db import models
from django.conf import settings
from orders.models import PurchaseOrder

class Delivery(models.Model):
    STATUS_CHOICES = [
        ('draft', '下書き'),
        ('delivered', '納品済み'),
        ('accepted', '検収済み'),
        ('rejected', '差戻し'),
    ]
    
    delivery_number = models.CharField('納品番号', max_length=50, unique=True)
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.PROTECT, verbose_name='発注書', related_name='deliveries')
    delivery_date = models.DateField('納品日')
    delivery_location = models.CharField('納品場所', max_length=255)
    delivery_method = models.CharField('納品方法', max_length=100, blank=True)
    notes = models.TextField('備考', blank=True)
    status = models.CharField('ステータス', max_length=20, choices=STATUS_CHOICES, default='draft')
    delivered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name='納品者', related_name='deliveries_delivered')
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'deliveries'
        verbose_name = '納品'
        verbose_name_plural = '納品'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.delivery_number} - {self.purchase_order.contract.quotation.supplier.company_name}"
    
    def get_total_amount(self):
        return sum(item.amount for item in self.items.all())


class DeliveryItem(models.Model):
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, verbose_name='納品', related_name='items')
    item_name = models.CharField('品目名', max_length=255)
    quantity = models.DecimalField('数量', max_digits=10, decimal_places=2)
    unit = models.CharField('単位', max_length=50)
    unit_price = models.DecimalField('単価', max_digits=12, decimal_places=2)
    amount = models.DecimalField('金額', max_digits=15, decimal_places=2)
    notes = models.TextField('備考', blank=True)
    
    class Meta:
        db_table = 'delivery_items'
        verbose_name = '納品明細'
        verbose_name_plural = '納品明細'
    
    def __str__(self):
        return f"{self.delivery.delivery_number} - {self.item_name}"
    
    def save(self, *args, **kwargs):
        self.amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)
