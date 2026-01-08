from django.db import models
from django.conf import settings


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('quotation_request', '見積依頼受信'),
        ('quotation_response', '見積回答受信'),
        ('approval_request', '承認依頼'),
        ('delivery_registered', '納品登録'),
        ('acceptance_completed', '検収完了'),
        ('payment_completed', '支払完了'),
        ('supplier_approved', 'サプライヤー承認'),
    ]
    
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='受信者'
    )
    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPES,
        verbose_name='通知種類'
    )
    title = models.CharField(max_length=200, verbose_name='タイトル')
    message = models.TextField(verbose_name='メッセージ')
    link_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name='リンクURL'
    )
    is_read = models.BooleanField(default=False, verbose_name='既読')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    read_at = models.DateTimeField(blank=True, null=True, verbose_name='既読日時')
    
    class Meta:
        db_table = 'webhaccyu\".\"notifications'
        ordering = ['-created_at']
        verbose_name = '通知'
        verbose_name_plural = '通知'
    
    def __str__(self):
        return f"{self.recipient.email} - {self.title}"
    
    def mark_as_read(self):
        from django.utils import timezone
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()
