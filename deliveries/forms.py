from django import forms
from .models import Delivery, DeliveryItem

class DeliveryForm(forms.ModelForm):
    class Meta:
        model = Delivery
        fields = ['purchase_order', 'delivery_date', 'delivery_location', 'delivery_method', 'notes']
        widgets = {
            'purchase_order': forms.Select(attrs={'class': 'form-control'}),
            'delivery_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'delivery_location': forms.TextInput(attrs={'class': 'form-control'}),
            'delivery_method': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class DeliveryItemForm(forms.ModelForm):
    class Meta:
        model = DeliveryItem
        fields = ['item_name', 'quantity', 'unit', 'unit_price', 'amount', 'notes']
        widgets = {
            'item_name': forms.TextInput(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'readonly': 'readonly'}),
            'notes': forms.TextInput(attrs={'class': 'form-control'}),
        }

DeliveryItemFormSet = forms.inlineformset_factory(
    Delivery,
    DeliveryItem,
    form=DeliveryItemForm,
    extra=1,
    can_delete=True
)
