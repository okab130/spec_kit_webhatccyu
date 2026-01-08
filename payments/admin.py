from django.contrib import admin
from .models import Invoice, InvoiceItem, Payment


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'supplier', 'invoice_date', 'payment_due_date', 'total', 'status', 'created_at']
    list_filter = ['status', 'invoice_date', 'created_at']
    search_fields = ['invoice_number', 'supplier__company_name']
    inlines = [InvoiceItemInline]
    readonly_fields = ['invoice_number', 'created_at', 'updated_at']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_number', 'invoice', 'payment_date', 'payment_amount', 'payment_method', 'status', 'created_at']
    list_filter = ['status', 'payment_date', 'created_at']
    search_fields = ['payment_number', 'invoice__invoice_number']
    readonly_fields = ['payment_number', 'created_at', 'updated_at']
