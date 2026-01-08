from django import forms
from .models import Contract, ContractItem
from quotations.models import Quotation


class ContractForm(forms.ModelForm):
    class Meta:
        model = Contract
        fields = ['quotation', 'contract_date', 'start_date', 'end_date', 'contract_amount', 
                  'terms', 'contract_file', 'notes']
        widgets = {
            'quotation': forms.Select(attrs={'class': 'form-select'}),
            'contract_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'contract_amount': forms.NumberInput(attrs={'class': 'form-control', 'readonly': 'readonly'}),
            'terms': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'contract_file': forms.FileInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show selected quotations
        self.fields['quotation'].queryset = Quotation.objects.filter(status='selected')


class ContractItemForm(forms.ModelForm):
    class Meta:
        model = ContractItem
        fields = ['item_name', 'quantity', 'unit', 'unit_price', 'amount', 'notes']
        widgets = {
            'item_name': forms.TextInput(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'readonly': 'readonly'}),
            'notes': forms.TextInput(attrs={'class': 'form-control'}),
        }


ContractItemFormSet = forms.inlineformset_factory(
    Contract,
    ContractItem,
    form=ContractItemForm,
    extra=1,
    can_delete=True
)
