from django.test import TestCase
from django.core.exceptions import ValidationError
from .validators import (
    validate_postal_code,
    validate_phone_number,
    validate_company_code,
    validate_future_date
)
from .utils import generate_random_password
from datetime import date, timedelta


class ValidatorTests(TestCase):
    """バリデーター関数のテスト"""
    
    def test_validate_postal_code_valid(self):
        """有効な郵便番号のテスト"""
        try:
            validate_postal_code('1000001')
            validate_postal_code('100-0001')
        except ValidationError:
            self.fail('ValidationError was raised unexpectedly')
    
    def test_validate_postal_code_invalid(self):
        """無効な郵便番号のテスト"""
        invalid_codes = ['12345', '12345678', 'abc-defg', '']
        for code in invalid_codes:
            with self.assertRaises(ValidationError):
                validate_postal_code(code)
    
    def test_validate_phone_number_valid(self):
        """有効な電話番号のテスト"""
        valid_numbers = [
            '03-1234-5678',
            '090-1234-5678',
            '0312345678',
            '09012345678'
        ]
        for number in valid_numbers:
            try:
                validate_phone_number(number)
            except ValidationError:
                self.fail(f'ValidationError raised for valid number: {number}')
    
    def test_validate_phone_number_invalid(self):
        """無効な電話番号のテスト"""
        invalid_numbers = ['123', 'abc-defg-hijk', '']
        for number in invalid_numbers:
            with self.assertRaises(ValidationError):
                validate_phone_number(number)
    
    def test_validate_company_code_valid(self):
        """有効な会社コードのテスト"""
        try:
            validate_company_code('SUP001')
            validate_company_code('COMP-2024-001')
        except ValidationError:
            self.fail('ValidationError was raised unexpectedly')
    
    def test_validate_company_code_invalid(self):
        """無効な会社コードのテスト"""
        invalid_codes = ['S', 'A' * 51, '']
        for code in invalid_codes:
            with self.assertRaises(ValidationError):
                validate_company_code(code)
    
    def test_validate_future_date_valid(self):
        """有効な未来日付のテスト"""
        future_date = date.today() + timedelta(days=1)
        try:
            validate_future_date(future_date)
        except ValidationError:
            self.fail('ValidationError was raised for valid future date')
    
    def test_validate_future_date_invalid(self):
        """無効な過去日付のテスト"""
        past_date = date.today() - timedelta(days=1)
        with self.assertRaises(ValidationError):
            validate_future_date(past_date)
    
    def test_validate_future_date_today(self):
        """今日の日付のテスト"""
        with self.assertRaises(ValidationError):
            validate_future_date(date.today())


class UtilityFunctionTests(TestCase):
    """ユーティリティ関数のテスト"""
    
    def test_generate_random_password_length(self):
        """ランダムパスワード生成の長さテスト"""
        password = generate_random_password()
        self.assertEqual(len(password), 12)
    
    def test_generate_random_password_custom_length(self):
        """カスタム長さのランダムパスワード生成テスト"""
        password = generate_random_password(length=16)
        self.assertEqual(len(password), 16)
    
    def test_generate_random_password_uniqueness(self):
        """ランダムパスワードの一意性テスト"""
        passwords = [generate_random_password() for _ in range(100)]
        # すべて異なることを確認
        self.assertEqual(len(passwords), len(set(passwords)))
