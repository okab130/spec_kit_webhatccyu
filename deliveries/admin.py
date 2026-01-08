from django.contrib import admin
from .models import Delivery, DeliveryItem

class DeliveryItemInline(admin.TabularInline):
    model = DeliveryItem
    extra = 1

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ['delivery_number', 'purchase_order', 'delivery_date', 'status', 'delivered_by', 'created_at']
    list_filter = ['status', 'delivery_date', 'created_at']
    search_fields = ['delivery_number', 'purchase_order__order_number']
    inlines = [DeliveryItemInline]
    readonly_fields = ['created_at', 'updated_at']

@admin.register(DeliveryItem)
class DeliveryItemAdmin(admin.ModelAdmin):
    list_display = ['delivery', 'item_name', 'quantity', 'unit', 'unit_price', 'amount']
    search_fields = ['item_name', 'delivery__delivery_number']
