from django.contrib import admin
from .models import (
    QuotationRequest,
    QuotationRequestItem,
    QuotationRequestSupplier,
    Quotation,
    QuotationItem
)


class QuotationRequestItemInline(admin.TabularInline):
    model = QuotationRequestItem
    extra = 1


class QuotationRequestSupplierInline(admin.TabularInline):
    model = QuotationRequestSupplier
    extra = 1


@admin.register(QuotationRequest)
class QuotationRequestAdmin(admin.ModelAdmin):
    list_display = ['request_number', 'title', 'contract_type', 'response_deadline', 'status', 'created_at']
    list_filter = ['status', 'contract_type', 'created_at']
    search_fields = ['request_number', 'title', 'description']
    inlines = [QuotationRequestItemInline, QuotationRequestSupplierInline]
    readonly_fields = ['created_at', 'updated_at']


class QuotationItemInline(admin.TabularInline):
    model = QuotationItem
    extra = 1


@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    list_display = ['quotation_number', 'request', 'supplier', 'valid_until', 'total', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['quotation_number', 'supplier__company_name']
    inlines = [QuotationItemInline]
    readonly_fields = ['created_at', 'updated_at']
