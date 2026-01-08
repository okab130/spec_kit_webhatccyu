from django.db import models
from django.conf import settings
from suppliers.models import Supplier
import os

class Folder(models.Model):
    """フォルダモデル"""
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='folders', verbose_name='サプライヤー')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='subfolders', verbose_name='親フォルダ')
    name = models.CharField('フォルダ名', max_length=255)
    description = models.TextField('説明', blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_folders', verbose_name='作成者')
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'storage_folders'
        verbose_name = 'フォルダ'
        verbose_name_plural = 'フォルダ'
        ordering = ['name']
        unique_together = [['supplier', 'parent', 'name']]
    
    def __str__(self):
        return f"{self.supplier.company_name} - {self.name}"
    
    def get_full_path(self):
        """フルパスを取得"""
        if self.parent:
            return f"{self.parent.get_full_path()}/{self.name}"
        return self.name

class File(models.Model):
    """ファイルモデル"""
    folder = models.ForeignKey(Folder, on_delete=models.CASCADE, related_name='files', verbose_name='フォルダ')
    name = models.CharField('ファイル名', max_length=255)
    file = models.FileField('ファイル', upload_to='supplier_files/%Y/%m/%d/')
    file_size = models.BigIntegerField('ファイルサイズ', default=0)
    mime_type = models.CharField('MIMEタイプ', max_length=100, blank=True)
    description = models.TextField('説明', blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='uploaded_files', verbose_name='アップロード者')
    uploaded_at = models.DateTimeField('アップロード日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
    
    class Meta:
        db_table = 'storage_files'
        verbose_name = 'ファイル'
        verbose_name_plural = 'ファイル'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return self.name
    
    def get_file_extension(self):
        """ファイル拡張子を取得"""
        return os.path.splitext(self.name)[1].lower()
    
    def save(self, *args, **kwargs):
        if self.file:
            self.file_size = self.file.size
        super().save(*args, **kwargs)
