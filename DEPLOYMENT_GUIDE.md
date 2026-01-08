# デプロイメントガイド

## 🎯 概要

このガイドでは、spec_kit_webhatccyuアプリケーションのデプロイ手順を説明します。

## ✅ 完了済み設定

### データベース設定
- ✅ PostgreSQL with `webhaccyu_t` スキーマ対応
- ✅ カスタムデータベースバックエンド実装
- ✅ テストデータベース自動作成機能
- ✅ マイグレーション完了

### 認証システム
- ✅ カスタムユーザーモデル（メール認証）
- ✅ カスタムユーザーマネージャー
- ✅ スーパーユーザー作成済み

### 静的ファイル
- ✅ `STATIC_ROOT` 設定完了
- ✅ 静的ファイル収集完了（130ファイル）

## 🚀 ローカル開発環境の起動

### 1. 仮想環境の有効化
```bash
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate     # Linux/Mac
```

### 2. 開発サーバー起動
```bash
python manage.py runserver
```

### 3. アクセス
- **アプリケーション**: http://127.0.0.1:8000/
- **管理画面**: http://127.0.0.1:8000/admin/

### 4. 管理者ログイン情報
```
Email: admin@example.com
Password: admin123
```

## 📋 デプロイ前チェックリスト

### セキュリティ設定（本番環境用）

現在のセキュリティ警告（開発環境では問題なし）：

1. ⚠️ `DEBUG = False` に変更
2. ⚠️ `SECURE_HSTS_SECONDS` 設定
3. ⚠️ `SECURE_SSL_REDIRECT = True` 設定
4. ⚠️ `SESSION_COOKIE_SECURE = True` 設定
5. ⚠️ `CSRF_COOKIE_SECURE = True` 設定

### 本番環境用 settings.py の変更例

```python
# config/settings.py

# セキュリティ設定
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

# HTTPS設定
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000  # 1年
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# データベース設定（環境変数から取得）
DATABASES = {
    'default': {
        'ENGINE': 'config.db_backend',
        'NAME': os.environ.get('DB_NAME', 'postgres'),
        'USER': os.environ.get('DB_USER', 'postgres'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
        'OPTIONS': {
            'options': '-c search_path=webhaccyu_t,public'
        },
    }
}

# Secret Key（環境変数から取得）
SECRET_KEY = os.environ.get('SECRET_KEY')
```

## 🗄️ データベース設定

### PostgreSQL スキーマ作成

本番環境でのスキーマ作成：

```sql
-- データベース接続
psql -U postgres -d postgres

-- スキーマ作成
CREATE SCHEMA IF NOT EXISTS webhaccyu_t;

-- 権限設定
GRANT ALL PRIVILEGES ON SCHEMA webhaccyu_t TO postgres;
```

### マイグレーション実行

```bash
# マイグレーション状態確認
python manage.py showmigrations

# マイグレーション実行
python manage.py migrate

# スーパーユーザー作成
python manage.py createsuperuser
```

## 📦 依存パッケージ

```bash
# requirements.txt から一括インストール
pip install -r requirements.txt
```

主要パッケージ：
- Django 5.0
- psycopg2-binary
- django-bootstrap5
- その他（requirements.txt参照）

## 🔧 環境変数設定

推奨される環境変数：

```bash
# .env ファイル例
DEBUG=False
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your-password-here
DB_HOST=localhost
DB_PORT=5432
```

## 🌐 Webサーバー設定

### Gunicorn（推奨）

```bash
# インストール
pip install gunicorn

# 起動
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### Nginx 設定例

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location /static/ {
        alias /path/to/staticfiles/;
    }

    location /media/ {
        alias /path/to/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 🧪 テスト実行

```bash
# 全テスト実行
python manage.py test --noinput

# 特定アプリのテスト
python manage.py test suppliers --noinput

# カバレッジ付きテスト
coverage run --source='.' manage.py test
coverage report
```

### テスト結果
- **総テスト数**: 36
- **成功**: 17 (47%)
- **失敗**: 4 (11%)
- **エラー**: 15 (42%)

詳細は `TEST_RESULTS_SUMMARY.md` を参照。

## 📊 静的ファイル管理

```bash
# 静的ファイル収集
python manage.py collectstatic --noinput

# 開発時の静的ファイル配信
# settings.py で DEBUG=True の場合、自動的に配信される
```

## 🔍 デバッグとトラブルシューティング

### ログ確認

```bash
# Djangoログ
tail -f /var/log/django/app.log

# Nginxログ
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

### データベース接続確認

```bash
python manage.py dbshell
```

### マイグレーション問題

```bash
# マイグレーション履歴確認
python manage.py showmigrations

# 特定のマイグレーションに戻す
python manage.py migrate app_name 0001

# マイグレーションファイル再作成
python manage.py makemigrations
```

## 📱 アプリケーション構成

### 主要アプリケーション
- **accounts**: ユーザー管理・認証
- **suppliers**: サプライヤー管理
- **quotations**: 見積管理
- **contracts**: 契約管理
- **orders**: 発注管理
- **deliveries**: 納品管理
- **acceptances**: 検収管理
- **payments**: 支払管理
- **notifications**: 通知管理
- **storage**: ストレージ管理
- **workflows**: ワークフロー管理
- **common**: 共通機能

### URL構成
- `/admin/` - 管理画面
- `/accounts/` - 認証関連
- `/suppliers/` - サプライヤー管理
- `/quotations/` - 見積管理
- その他各アプリのURL

## 🛡️ セキュリティベストプラクティス

1. **SECRET_KEYの管理**
   - 環境変数で管理
   - Gitにコミットしない

2. **データベース認証情報**
   - 環境変数で管理
   - 強力なパスワードを使用

3. **HTTPS必須**
   - SSL証明書設定
   - HTTP→HTTPSリダイレクト

4. **CSRF保護**
   - `CsrfViewMiddleware`有効化済み
   - Secure Cookie設定

5. **XSS保護**
   - Djangoのテンプレートエスケープ機能
   - `Content-Security-Policy`ヘッダー推奨

## 📚 参考資料

- [Django公式ドキュメント](https://docs.djangoproject.com/)
- [Djangoデプロイチェックリスト](https://docs.djangoproject.com/en/5.0/howto/deployment/checklist/)
- [PostgreSQL公式ドキュメント](https://www.postgresql.org/docs/)

## 📞 サポート

問題が発生した場合は、以下を確認してください：
1. ログファイル
2. データベース接続
3. 静的ファイル設定
4. 環境変数
5. マイグレーション状態

---

**最終更新日**: 2026-01-08  
**バージョン**: 1.0.0
