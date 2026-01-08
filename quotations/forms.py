from django import forms
from django.forms import inlineformset_factory
from django.utils import timezone
from .models import QuotationRequest, QuotationRequestItem, Quotation, QuotationItem
from suppliers.models import Supplier
from common.validators import validate_positive_number, validate_future_date, validate_date_range


class QuotationRequestForm(forms.ModelForm):
    """見積依頼フォーム"""
    suppliers = forms.ModelMultipleChoiceField(
        queryset=Supplier.objects.filter(status='approved'),
        widget=forms.CheckboxSelectMultiple,
        label='依頼先サプライヤー',
        required=True,
        help_text='見積依頼を送信するサプライヤーを選択してください。',
        error_messages={
            'required': 'サプライヤーを少なくとも1社選択してください。'
        }
    )
    
    class Meta:
        model = QuotationRequest
        fields = [
            'title', 'contract_type', 'description', 'budget',
            'response_deadline', 'delivery_location', 'desired_delivery_date', 'notes'
        ]
        labels = {
            'title': '件名',
            'contract_type': '契約種類',
            'description': '依頼内容',
            'budget': '予算金額（円）',
            'response_deadline': '回答期限',
            'delivery_location': '納品場所',
            'desired_delivery_date': '希望納期',
            'notes': '備考',
        }
        help_texts = {
            'title': '見積依頼の件名を入力してください。',
            'budget': '概算予算を入力してください。（任意）',
            'response_deadline': '見積回答の期限を設定してください。',
            'desired_delivery_date': '納品希望日を設定してください。（任意）',
        }
        error_messages = {
            'title': {
                'required': '件名は必須項目です。',
                'max_length': '件名は255文字以内で入力してください。',
            },
            'contract_type': {
                'required': '契約種類を選択してください。',
            },
            'description': {
                'required': '依頼内容は必須項目です。',
            },
            'response_deadline': {
                'required': '回答期限は必須項目です。',
                'invalid': '正しい日付形式で入力してください。',
            },
        }
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '例: システム開発の見積依頼',
                'maxlength': '255'
            }),
            'contract_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 5,
                'placeholder': '依頼内容の詳細を記載してください。'
            }),
            'budget': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '例: 1000000',
                'min': '0',
                'step': '1'
            }),
            'response_deadline': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date',
                'min': timezone.now().date().isoformat()
            }),
            'delivery_location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '例: 東京本社'
            }),
            'desired_delivery_date': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date',
                'min': timezone.now().date().isoformat()
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'その他の特記事項があれば記載してください。'
            }),
        }
    
    def clean_budget(self):
        budget = self.cleaned_data.get('budget')
        if budget is not None:
            validate_positive_number(budget)
        return budget
    
    def clean_response_deadline(self):
        response_deadline = self.cleaned_data.get('response_deadline')
        if response_deadline:
            validate_future_date(response_deadline)
        return response_deadline
    
    def clean_desired_delivery_date(self):
        desired_delivery_date = self.cleaned_data.get('desired_delivery_date')
        if desired_delivery_date:
            validate_future_date(desired_delivery_date)
        return desired_delivery_date
    
    def clean(self):
        cleaned_data = super().clean()
        response_deadline = cleaned_data.get('response_deadline')
        desired_delivery_date = cleaned_data.get('desired_delivery_date')
        
        # 回答期限 < 希望納期 のチェック
        if response_deadline and desired_delivery_date:
            if response_deadline >= desired_delivery_date:
                raise forms.ValidationError(
                    '回答期限は希望納期より前の日付を設定してください。'
                )
        
        return cleaned_data


class QuotationRequestItemForm(forms.ModelForm):
    """見積依頼明細フォーム"""
    class Meta:
        model = QuotationRequestItem
        fields = ['item_name', 'quantity', 'unit', 'unit_price', 'amount', 'notes']
        labels = {
            'item_name': '品目名',
            'quantity': '数量',
            'unit': '単位',
            'unit_price': '単価（円）',
            'amount': '金額（円）',
            'notes': '備考',
        }
        help_texts = {
            'quantity': '数量を入力してください。',
            'unit': '例: 個、台、式、人月',
            'unit_price': '単価を入力してください。',
            'amount': '金額は自動計算されます。',
        }
        error_messages = {
            'item_name': {
                'required': '品目名は必須項目です。',
            },
            'quantity': {
                'required': '数量は必須項目です。',
                'invalid': '正しい数値を入力してください。',
            },
            'unit': {
                'required': '単位は必須項目です。',
            },
        }
        widgets = {
            'item_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '例: ノートPC',
                'required': 'required'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01',
                'placeholder': '例: 10',
                'required': 'required'
            }),
            'unit': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '例: 台',
                'maxlength': '50',
                'required': 'required'
            }),
            'unit_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '1',
                'min': '0',
                'placeholder': '例: 100000'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control', 
                'readonly': 'readonly',
                'step': '1'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 2,
                'placeholder': '特記事項があれば記載してください。'
            }),
        }
    
    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity is not None:
            validate_positive_number(quantity)
        return quantity
    
    def clean_unit_price(self):
        unit_price = self.cleaned_data.get('unit_price')
        if unit_price is not None and unit_price < 0:
            raise forms.ValidationError('単価は0以上で入力してください。')
        return unit_price
    
    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount < 0:
            raise forms.ValidationError('金額は0以上で入力してください。')
        return amount


QuotationRequestItemFormSet = inlineformset_factory(
    QuotationRequest,
    QuotationRequestItem,
    form=QuotationRequestItemForm,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True
)


class QuotationForm(forms.ModelForm):
    """見積回答フォーム"""
    class Meta:
        model = Quotation
        fields = ['valid_until', 'delivery_date', 'payment_terms', 'notes']
        labels = {
            'valid_until': '見積有効期限',
            'delivery_date': '納期',
            'payment_terms': '支払条件',
            'notes': '備考',
        }
        help_texts = {
            'valid_until': '見積書の有効期限を設定してください。',
            'delivery_date': '納品可能な日付を設定してください。',
            'payment_terms': '例: 月末締め翌月末払い',
        }
        error_messages = {
            'valid_until': {
                'required': '見積有効期限は必須項目です。',
                'invalid': '正しい日付形式で入力してください。',
            },
            'delivery_date': {
                'required': '納期は必須項目です。',
                'invalid': '正しい日付形式で入力してください。',
            },
            'payment_terms': {
                'required': '支払条件は必須項目です。',
            },
        }
        widgets = {
            'valid_until': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date',
                'min': timezone.now().date().isoformat()
            }),
            'delivery_date': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date',
                'min': timezone.now().date().isoformat()
            }),
            'payment_terms': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '例: 月末締め翌月末払い',
                'maxlength': '255'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': '特記事項があれば記載してください。'
            }),
        }
    
    def clean_valid_until(self):
        valid_until = self.cleaned_data.get('valid_until')
        if valid_until:
            validate_future_date(valid_until)
        return valid_until
    
    def clean_delivery_date(self):
        delivery_date = self.cleaned_data.get('delivery_date')
        if delivery_date:
            validate_future_date(delivery_date)
        return delivery_date


class QuotationItemForm(forms.ModelForm):
    """見積明細フォーム"""
    class Meta:
        model = QuotationItem
        fields = ['item_name', 'quantity', 'unit', 'unit_price', 'amount', 'notes']
        labels = {
            'item_name': '品目名',
            'quantity': '数量',
            'unit': '単位',
            'unit_price': '単価（円）',
            'amount': '金額（円）',
            'notes': '備考',
        }
        help_texts = {
            'quantity': '数量を入力してください。',
            'unit': '例: 個、台、式、人月',
            'unit_price': '単価を入力してください。',
            'amount': '金額は自動計算されます。',
        }
        error_messages = {
            'item_name': {
                'required': '品目名は必須項目です。',
            },
            'quantity': {
                'required': '数量は必須項目です。',
                'invalid': '正しい数値を入力してください。',
            },
            'unit': {
                'required': '単位は必須項目です。',
            },
            'unit_price': {
                'required': '単価は必須項目です。',
                'invalid': '正しい数値を入力してください。',
            },
        }
        widgets = {
            'item_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '例: ノートPC',
                'required': 'required'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control', 
                'step': '0.01',
                'min': '0.01',
                'placeholder': '例: 10',
                'required': 'required'
            }),
            'unit': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '例: 台',
                'maxlength': '50',
                'required': 'required'
            }),
            'unit_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '1',
                'min': '0',
                'placeholder': '例: 100000',
                'required': 'required'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control', 
                'readonly': 'readonly',
                'step': '1'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 2,
                'placeholder': '特記事項があれば記載してください。'
            }),
        }
    
    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity is not None:
            validate_positive_number(quantity)
        return quantity
    
    def clean_unit_price(self):
        unit_price = self.cleaned_data.get('unit_price')
        if unit_price is not None:
            if unit_price < 0:
                raise forms.ValidationError('単価は0以上で入力してください。')
        return unit_price
    
    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount < 0:
            raise forms.ValidationError('金額は0以上で入力してください。')
        return amount


QuotationItemFormSet = inlineformset_factory(
    Quotation,
    QuotationItem,
    form=QuotationItemForm,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True
)
