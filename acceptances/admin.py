from django.contrib import admin
from .models import Acceptance

@admin.register(Acceptance)
class AcceptanceAdmin(admin.ModelAdmin):
    list_display = ['acceptance_number', 'delivery', 'acceptance_date', 'inspector', 'status', 'created_at']
    list_filter = ['status', 'acceptance_date', 'created_at']
    search_fields = ['acceptance_number', 'delivery__delivery_number']
    readonly_fields = ['created_at', 'updated_at']
