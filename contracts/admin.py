from django.contrib import admin
from .models import Contract, ContractItem


class ContractItemInline(admin.TabularInline):
    model = ContractItem
    extra = 1


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ['contract_number', 'quotation', 'contract_date', 'contract_amount', 'status', 'created_at']
    list_filter = ['status', 'contract_date', 'created_at']
    search_fields = ['contract_number', 'quotation__quotation_number']
    inlines = [ContractItemInline]
    readonly_fields = ['created_at', 'updated_at']
