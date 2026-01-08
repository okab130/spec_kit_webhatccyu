from django.contrib import admin
from .models import Folder, File

@admin.register(Folder)
class FolderAdmin(admin.ModelAdmin):
    list_display = ['name', 'supplier', 'parent', 'created_by', 'created_at']
    list_filter = ['supplier', 'created_at']
    search_fields = ['name', 'supplier__company_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('基本情報', {
            'fields': ('supplier', 'parent', 'name', 'description')
        }),
        ('システム情報', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    list_display = ['name', 'folder', 'file_size_display', 'uploaded_by', 'uploaded_at']
    list_filter = ['folder__supplier', 'uploaded_at']
    search_fields = ['name', 'folder__name', 'folder__supplier__company_name']
    readonly_fields = ['file_size', 'uploaded_at', 'updated_at']
    
    fieldsets = (
        ('基本情報', {
            'fields': ('folder', 'name', 'file', 'description')
        }),
        ('ファイル情報', {
            'fields': ('file_size', 'mime_type')
        }),
        ('システム情報', {
            'fields': ('uploaded_by', 'uploaded_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def file_size_display(self, obj):
        """ファイルサイズを読みやすく表示"""
        size = obj.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    file_size_display.short_description = 'ファイルサイズ'
