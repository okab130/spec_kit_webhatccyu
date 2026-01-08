from django.db import models
from django.conf import settings

class Supplier(models.Model):
    """サプライヤー（取引先）モデル"""
    STATUS_CHOICES = [
        ('pending', '承認待ち'),
        ('approved', '承認済み'),
        ('rejected', '却下'),
    ]
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='supplier')
    company_name = models.CharField('会社名', max_length=200)
    postal_code = models.CharField('郵便番号', max_length=10, blank=True)
    address = models.TextField('住所', blank=True)
    phone = models.CharField('電話番号', max_length=20, blank=True)
    representative_name = models.CharField('代表者名', max_length=100, blank=True)
    department = models.CharField('部署', max_length=100, blank=True)
    position = models.CharField('役職', max_length=100, blank=True)
    status = models.CharField('承認状態', max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_at = models.DateTimeField('承認日時', null=True, blank=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_suppliers')
    remarks = models.TextField('備考', blank=True)
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'suppliers'
        verbose_name = 'サプライヤー'
        verbose_name_plural = 'サプライヤー'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.company_name} ({self.user.email})"
