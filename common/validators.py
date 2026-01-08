"""
カスタムバリデーター
共通で使用するバリデーション機能を提供
"""
import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def validate_postal_code(value):
    """
    郵便番号のバリデーション
    形式: 123-4567 または 1234567
    """
    if not value:
        return
    
    # ハイフンあり/なし両方に対応
    pattern = r'^\d{3}-?\d{4}$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('郵便番号は「123-4567」または「1234567」の形式で入力してください。'),
            code='invalid_postal_code'
        )


def validate_phone_number(value):
    """
    電話番号のバリデーション
    形式: 03-1234-5678, 090-1234-5678, 0312345678 など
    """
    if not value:
        return
    
    # 数字とハイフンのみ
    pattern = r'^[0-9-]+$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('電話番号は数字とハイフン（-）のみで入力してください。'),
            code='invalid_phone'
        )
    
    # 数字のみ抽出して桁数チェック（10-11桁）
    digits = re.sub(r'[^0-9]', '', value)
    if len(digits) < 10 or len(digits) > 11:
        raise ValidationError(
            _('電話番号は10桁または11桁で入力してください。'),
            code='invalid_phone_length'
        )


def validate_positive_number(value):
    """
    正の数値バリデーション
    """
    if value is not None and value <= 0:
        raise ValidationError(
            _('正の数値を入力してください。'),
            code='invalid_positive'
        )


def validate_non_negative_number(value):
    """
    非負の数値バリデーション
    """
    if value is not None and value < 0:
        raise ValidationError(
            _('0以上の数値を入力してください。'),
            code='invalid_non_negative'
        )


def validate_file_size(value):
    """
    ファイルサイズのバリデーション（最大100MB）
    """
    max_size = 100 * 1024 * 1024  # 100MB
    if value.size > max_size:
        raise ValidationError(
            _('ファイルサイズは100MB以下にしてください。現在: %(size).1f MB'),
            params={'size': value.size / (1024 * 1024)},
            code='file_too_large'
        )


def validate_file_extension(value):
    """
    ファイル拡張子のバリデーション
    許可: pdf, doc, docx, xls, xlsx, jpg, jpeg, png, gif, zip
    """
    import os
    ext = os.path.splitext(value.name)[1].lower()
    allowed_extensions = ['.pdf', '.doc', '.docx', '.xls', '.xlsx', 
                         '.jpg', '.jpeg', '.png', '.gif', '.zip']
    
    if ext not in allowed_extensions:
        raise ValidationError(
            _('許可されていないファイル形式です。許可されている形式: %(allowed)s'),
            params={'allowed': ', '.join(allowed_extensions)},
            code='invalid_extension'
        )


def validate_future_date(value):
    """
    未来の日付バリデーション
    """
    from django.utils import timezone
    if value and value < timezone.now().date():
        raise ValidationError(
            _('未来の日付を入力してください。'),
            code='invalid_future_date'
        )


def validate_past_date(value):
    """
    過去の日付バリデーション
    """
    from django.utils import timezone
    if value and value > timezone.now().date():
        raise ValidationError(
            _('過去の日付を入力してください。'),
            code='invalid_past_date'
        )


def validate_date_range(start_date, end_date):
    """
    日付範囲のバリデーション（開始日 <= 終了日）
    """
    if start_date and end_date and start_date > end_date:
        raise ValidationError(
            _('開始日は終了日より前の日付を入力してください。'),
            code='invalid_date_range'
        )


def validate_alphanumeric(value):
    """
    英数字のバリデーション
    """
    if not value:
        return
    
    pattern = r'^[a-zA-Z0-9]+$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('英数字のみで入力してください。'),
            code='invalid_alphanumeric'
        )


def validate_katakana(value):
    """
    カタカナのバリデーション
    """
    if not value:
        return
    
    pattern = r'^[ァ-ヴー\s]+$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('カタカナで入力してください。'),
            code='invalid_katakana'
        )


def validate_hiragana(value):
    """
    ひらがなのバリデーション
    """
    if not value:
        return
    
    pattern = r'^[ぁ-ん\s]+$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('ひらがなで入力してください。'),
            code='invalid_hiragana'
        )


def validate_password_strength(value):
    """
    パスワード強度のバリデーション
    - 8文字以上
    - 英大文字を含む
    - 英小文字を含む
    - 数字を含む
    """
    if len(value) < 8:
        raise ValidationError(
            _('パスワードは8文字以上で入力してください。'),
            code='password_too_short'
        )
    
    if not re.search(r'[A-Z]', value):
        raise ValidationError(
            _('パスワードには英大文字を含めてください。'),
            code='password_no_upper'
        )
    
    if not re.search(r'[a-z]', value):
        raise ValidationError(
            _('パスワードには英小文字を含めてください。'),
            code='password_no_lower'
        )
    
    if not re.search(r'[0-9]', value):
        raise ValidationError(
            _('パスワードには数字を含めてください。'),
            code='password_no_digit'
        )


def validate_amount_calculation(quantity, unit_price, amount):
    """
    金額計算の整合性チェック
    """
    if quantity is not None and unit_price is not None and amount is not None:
        expected_amount = quantity * unit_price
        if abs(expected_amount - amount) > 0.01:  # 浮動小数点の誤差を考慮
            raise ValidationError(
                _('金額が正しくありません。数量 × 単価 = %(expected)s'),
                params={'expected': expected_amount},
                code='invalid_amount'
            )


def validate_company_code(value):
    """
    会社コードのバリデーション
    2-50文字の英数字とハイフン
    """
    if not value:
        raise ValidationError(
            _('会社コードを入力してください。'),
            code='company_code_required'
        )
    
    if len(value) < 2 or len(value) > 50:
        raise ValidationError(
            _('会社コードは2文字以上50文字以下で入力してください。'),
            code='company_code_length'
        )
    
    pattern = r'^[a-zA-Z0-9-]+$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('会社コードは英数字とハイフン（-）のみで入力してください。'),
            code='invalid_company_code'
        )
