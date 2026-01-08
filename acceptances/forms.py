from django import forms
from .models import Acceptance

class AcceptanceForm(forms.ModelForm):
    class Meta:
        model = Acceptance
        fields = ['delivery', 'acceptance_date', 'status', 'result', 'defect_description', 'action_required', 'notes']
        widgets = {
            'delivery': forms.Select(attrs={'class': 'form-control'}),
            'acceptance_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'result': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'defect_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'action_required': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
