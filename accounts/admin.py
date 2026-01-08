from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'user_type', 'is_first_login', 'is_staff', 'is_active']
    list_filter = ['user_type', 'is_staff', 'is_active', 'is_first_login']
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('個人情報', {'fields': ('username', 'first_name', 'last_name')}),
        ('権限', {'fields': ('user_type', 'is_first_login', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('重要な日付', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'user_type', 'password1', 'password2'),
        }),
    )
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['email']

