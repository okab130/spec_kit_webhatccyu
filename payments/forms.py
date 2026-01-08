from django import forms
from .models import Invoice, InvoiceItem, Payment
from acceptances.models import Acceptance


class InvoiceForm(forms.ModelForm):
    """請求書フォーム"""
    acceptance = forms.ModelChoiceField(
        queryset=Acceptance.objects.filter(status='accepted'),
        label='検収',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    class Meta:
        model = Invoice
        fields = ['acceptance', 'invoice_date', 'payment_due_date', 'notes']
        widgets = {
            'invoice_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'payment_due_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }


class InvoiceItemForm(forms.ModelForm):
    """請求書明細フォーム"""
    class Meta:
        model = InvoiceItem
        fields = ['item_name', 'quantity', 'unit', 'unit_price', 'amount', 'notes']
        widgets = {
            'item_name': forms.TextInput(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'readonly': True}),
            'notes': forms.TextInput(attrs={'class': 'form-control'}),
        }


class PaymentForm(forms.ModelForm):
    """支払フォーム"""
    class Meta:
        model = Payment
        fields = ['payment_date', 'payment_amount', 'payment_method', 'transfer_fee', 'notes']
        widgets = {
            'payment_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'payment_amount': forms.NumberInput(attrs={'class': 'form-control', 'readonly': True}),
            'payment_method': forms.TextInput(attrs={'class': 'form-control'}),
            'transfer_fee': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }
