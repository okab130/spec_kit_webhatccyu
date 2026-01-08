from django.contrib import admin
from .models import PurchaseOrder, PurchaseOrderItem


class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'contract', 'order_date', 'delivery_date', 'total_amount', 'status', 'created_at']
    list_filter = ['status', 'order_date', 'created_at']
    search_fields = ['order_number', 'contract__contract_number']
    inlines = [PurchaseOrderItemInline]
    readonly_fields = ['created_at', 'updated_at']
