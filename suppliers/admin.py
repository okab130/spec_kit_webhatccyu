from django.contrib import admin
from django.utils import timezone
from .models import Supplier

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'user', 'status', 'representative_name', 'created_at', 'approved_at']
    list_filter = ['status', 'created_at', 'approved_at']
    search_fields = ['company_name', 'user__email', 'representative_name']
    readonly_fields = ['created_at', 'updated_at', 'approved_at', 'approved_by']
    
    fieldsets = (
        ('基本情報', {
            'fields': ('user', 'company_name', 'status')
        }),
        ('連絡先情報', {
            'fields': ('postal_code', 'address', 'phone')
        }),
        ('担当者情報', {
            'fields': ('representative_name', 'department', 'position')
        }),
        ('承認情報', {
            'fields': ('approved_at', 'approved_by', 'remarks')
        }),
        ('システム情報', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_suppliers', 'reject_suppliers']
    
    def approve_suppliers(self, request, queryset):
        updated = queryset.filter(status='pending').update(
            status='approved',
            approved_at=timezone.now(),
            approved_by=request.user
        )
        self.message_user(request, f'{updated}件のサプライヤーを承認しました。')
    approve_suppliers.short_description = '選択したサプライヤーを承認する'
    
    def reject_suppliers(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='rejected')
        self.message_user(request, f'{updated}件のサプライヤーを却下しました。')
    reject_suppliers.short_description = '選択したサプライヤーを却下する'
