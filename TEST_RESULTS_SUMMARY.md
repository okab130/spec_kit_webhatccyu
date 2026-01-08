# テスト実行結果サマリー

**実行日時**: 2026-01-08  
**テスト環境**: webhaccyu_t スキーマ、PostgreSQL

## テスト結果概要

| 項目 | 件数 |
|------|------|
| 総テスト数 | 36 |
| 成功 | 17 |
| 失敗 | 4 |
| エラー | 15 |

## 修正済み問題（8件削減）

### ✅ カスタムユーザーモデルの`username`エラー（約20件→12件）

**問題**: 
- `User.objects.create_user()`呼び出し時に`username`引数が必須だった
- `REQUIRED_FIELDS = ['username']`が設定されていた

**解決策**:
1. `accounts/models.py`に`UserManager`クラスを追加
   - `create_user()`メソッドで`username`を自動設定（emailを使用）
   - `create_superuser()`メソッドも実装
2. `REQUIRED_FIELDS = []`に変更
3. `User`モデルに`objects = UserManager()`を設定

**修正ファイル**:
- `config/accounts/models.py`

## 残存エラー（15件）

### 1. KeyError: 'accounts' (4件)
**該当テスト**:
- `accounts.tests.LoginViewTest.test_login_inactive_user`
- `accounts.tests.LoginViewTest.test_login_invalid_credentials`
- `accounts.tests.LoginViewTest.test_login_page_accessible`
- `accounts.tests.LoginViewTest.test_login_success`

**原因**: URLconfの設定問題（'accounts'名前空間が見つからない）

### 2. Supplier()の存在しないフィールド (10件)
**該当テスト**:
- `quotations.tests.*` (3件)
- `suppliers.tests.*` (7件)

**問題フィールド**:
- `company_code` - モデルに存在しない
- `is_approved` - モデルに存在しない
- `registration_status` - 実際は`status`フィールド
- `contact_person` - モデルに存在しない

**実際のSupplierモデルフィールド**:
- `company_name`
- `status` (registration_statusの代わり)
- `representative_name` (contact_personの代わり?)
- `department`
- `position`
- `phone`
- `postal_code`
- `address`

### 3. IntegrityError: response_deadline is null (2件)
**該当テスト**:
- `quotations.tests.QuotationRequestModelTest.test_add_item_to_request`
- `quotations.tests.QuotationRequestModelTest.test_quotation_request_str`

**原因**: `response_deadline`フィールドがNOT NULL制約だが、テストで値を設定していない

### 4. AttributeError: 'registration_status' (1件)
**該当テスト**:
- `suppliers.tests.SupplierRegistrationTest.test_registration_success`

**原因**: `status`フィールドを`registration_status`として参照している

## 残存失敗（4件）

### 1. ValidationError not raised (3件)
**該当テスト**:
- `common.tests.ValidatorTests.test_validate_future_date_today`
- `common.tests.ValidatorTests.test_validate_phone_number_invalid`
- `common.tests.ValidatorTests.test_validate_postal_code_invalid`

**原因**: バリデーターが期待通りにエラーを発生させていない

### 2. テンプレート名の不一致 (1件)
**該当テスト**:
- `suppliers.tests.SupplierRegistrationTest.test_registration_page_accessible`

**原因**: テストが`suppliers/register.html`を期待しているが、実際は`suppliers/registration.html`が使用されている

## データベース設定

### 修正内容
1. **スキーマ対応**:
   - カスタムデータベースバックエンド作成（`config/db_backend/`）
   - テストDB作成時に`webhaccyu_t`スキーマを自動作成
   - マイグレーションファイル内のスキーマ名を修正（`webhaccyu` → `webhaccyu_t`）

2. **settings.py**:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'config.db_backend',
           'NAME': 'postgres',
           'OPTIONS': {
               'options': '-c search_path=webhaccyu_t,public'
           },
       }
   }
   ```

3. **カスタムテストランナー**:
   - `config/test_runner.py`でテストDB作成後にスキーマ作成

## 次のステップ推奨事項

### 優先度：高
1. **Supplierモデルとテストコードの整合性確認**
   - テストが期待するフィールドとモデル定義の一致
   - フィールド名の統一（`registration_status` vs `status`）
   
2. **URLconf設定の確認**
   - `accounts`アプリのURL設定確認
   - 名前空間の設定確認

### 優先度：中
3. **QuotationRequestモデルの必須フィールド対応**
   - `response_deadline`のデフォルト値設定またはテストコード修正

4. **バリデーターのテスト修正**
   - バリデーター実装の確認
   - テストケースの見直し

### 優先度：低
5. **テンプレート名の統一**
   - `register.html` vs `registration.html`の統一

## テスト実行コマンド

```bash
# 全テスト実行
python manage.py test --noinput

# 特定アプリのテスト
python manage.py test suppliers --noinput

# 詳細表示
python manage.py test --verbosity=2
```

## 成功したテストカテゴリー

- Supplierモデルの基本操作（一部）
- Commonアプリの一部機能
- その他基本的なCRUD操作

---

**備考**: カスタムユーザーマネージャーの実装により、大幅にエラーが削減されました。残りのエラーは主にテストコードとモデル定義の不一致によるものです。
