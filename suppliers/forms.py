from django import forms
from django.contrib.auth import get_user_model
from .models import Supplier
from common.validators import validate_postal_code, validate_phone_number

User = get_user_model()

class SupplierRegistrationForm(forms.ModelForm):
    """サプライヤー登録フォーム"""
    email = forms.EmailField(
        label='メールアドレス',
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control', 
            'placeholder': 'email@example.com',
            'autocomplete': 'email'
        }),
        help_text='ログインIDとして使用されます。正確に入力してください。',
        error_messages={
            'required': 'メールアドレスは必須項目です。',
            'invalid': 'メールアドレスの形式が正しくありません。'
        }
    )
    
    class Meta:
        model = Supplier
        fields = ['company_name', 'postal_code', 'address', 'phone', 'representative_name', 'department', 'position']
        labels = {
            'company_name': '会社名',
            'postal_code': '郵便番号',
            'address': '住所',
            'phone': '電話番号',
            'representative_name': '代表者名',
            'department': '部署',
            'position': '役職',
        }
        help_texts = {
            'company_name': '正式な会社名を入力してください。',
            'postal_code': '例: 123-4567 または 1234567',
            'phone': '例: 03-1234-5678 または 0312345678',
            'representative_name': '担当者のお名前を入力してください。',
        }
        error_messages = {
            'company_name': {
                'required': '会社名は必須項目です。',
                'max_length': '会社名は255文字以内で入力してください。',
            },
            'postal_code': {
                'required': '郵便番号は必須項目です。',
            },
            'address': {
                'required': '住所は必須項目です。',
            },
            'phone': {
                'required': '電話番号は必須項目です。',
            },
            'representative_name': {
                'required': '代表者名は必須項目です。',
            },
        }
        widgets = {
            'company_name': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': '株式会社〇〇',
                'maxlength': '255'
            }),
            'postal_code': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': '123-4567',
                'pattern': r'\d{3}-?\d{4}',
                'maxlength': '8'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3, 
                'placeholder': '東京都〇〇区...'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': '03-1234-5678',
                'maxlength': '13'
            }),
            'representative_name': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': '山田 太郎',
                'maxlength': '100'
            }),
            'department': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': '営業部',
                'maxlength': '100'
            }),
            'position': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': '部長',
                'maxlength': '100'
            }),
        }
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError('メールアドレスは必須項目です。')
        
        email = email.lower().strip()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('このメールアドレスは既に登録されています。別のメールアドレスをご使用ください。')
        return email
    
    def clean_postal_code(self):
        postal_code = self.cleaned_data.get('postal_code')
        if postal_code:
            validate_postal_code(postal_code)
        return postal_code
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            validate_phone_number(phone)
        return phone
    
    def clean_company_name(self):
        company_name = self.cleaned_data.get('company_name')
        if company_name:
            company_name = company_name.strip()
            if len(company_name) < 2:
                raise forms.ValidationError('会社名は2文字以上で入力してください。')
        return company_name
    
    def save(self, commit=True):
        supplier = super().save(commit=False)
        
        # ユーザーを作成（パスワードは後で管理者が設定するため、一時的に使えないパスワードを設定）
        user = User.objects.create_user(
            username=self.cleaned_data['email'],
            email=self.cleaned_data['email'],
            password=None,  # set_unusable_password()が内部で呼ばれる
            user_type='supplier',
            is_active=False  # 承認されるまで無効
        )
        user.set_unusable_password()  # 明示的に使用不可パスワードを設定
        user.save()
        
        supplier.user = user
        
        if commit:
            supplier.save()
        
        return supplier
