from django import forms
from .models import Folder, File

class FolderForm(forms.ModelForm):
    """フォルダ作成フォーム"""
    class Meta:
        model = Folder
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'フォルダ名'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'フォルダの説明（任意）'}),
        }

class FileUploadForm(forms.ModelForm):
    """ファイルアップロードフォーム"""
    class Meta:
        model = File
        fields = ['name', 'file', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ファイル名'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'ファイルの説明（任意）'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # ファイル選択時に自動的にファイル名を設定するJavaScript用
        self.fields['name'].required = False
