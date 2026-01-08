from django.db import models
from django.conf import settings
from deliveries.models import Delivery

class Acceptance(models.Model):
    STATUS_CHOICES = [
        ('pending', '検収中'),
        ('accepted', '検収合格'),
        ('rejected', '検収不合格'),
    ]
    
    acceptance_number = models.CharField('検収番号', max_length=50, unique=True)
    delivery = models.OneToOneField(Delivery, on_delete=models.PROTECT, verbose_name='納品', related_name='acceptance')
    acceptance_date = models.DateField('検収日')
    inspector = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name='検収者', related_name='acceptances_inspected')
    status = models.CharField('ステータス', max_length=20, choices=STATUS_CHOICES, default='pending')
    result = models.TextField('検収結果', blank=True)
    defect_description = models.TextField('不具合内容', blank=True)
    action_required = models.TextField('是正措置', blank=True)
    notes = models.TextField('備考', blank=True)
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'acceptances'
        verbose_name = '検収'
        verbose_name_plural = '検収'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.acceptance_number} - {self.delivery.delivery_number}"
