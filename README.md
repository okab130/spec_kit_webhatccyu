# spec_kit_webhatccyu

Django-based Procurement Management System with PostgreSQL

## 🎯 概要

サプライヤー管理と調達ワークフローを統合した Django アプリケーションです。

## ✨ 主な機能

- **認証システム**: メールベースのカスタムユーザー認証
- **サプライヤー管理**: 登録・承認・管理
- **見積管理**: 見積依頼・回答・比較・選定
- **契約管理**: 契約作成・管理
- **発注管理**: 発注書作成・管理
- **納品管理**: 納品登録・確認
- **検収管理**: 検収処理
- **支払管理**: 請求書・支払処理
- **通知システム**: リアルタイム通知
- **ファイル管理**: ドキュメント保管

## 🛠️ 技術スタック

- **Backend**: Django 5.0
- **Database**: PostgreSQL (webhaccyu_t schema)
- **Frontend**: Bootstrap 5, JavaScript
- **Template Engine**: Django Templates
- **ORM**: Django ORM

## 📋 必要要件

- Python 3.11+
- PostgreSQL 12+
- pip

## 🚀 セットアップ

### 1. リポジトリのクローン

```bash
git clone https://github.com/YOUR_USERNAME/spec_kit_webhatccyu.git
cd spec_kit_webhatccyu
```

### 2. 仮想環境の作成と有効化

```bash
# Windows
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 4. データベースの準備

PostgreSQLで以下を実行：

```sql
-- データベース接続
psql -U postgres

-- スキーマ作成
CREATE SCHEMA IF NOT EXISTS webhaccyu_t;

-- 権限設定
GRANT ALL PRIVILEGES ON SCHEMA webhaccyu_t TO postgres;
```

### 5. 環境変数の設定

`.env` ファイルを作成（開発環境用）：

```bash
DEBUG=True
SECRET_KEY=your-secret-key-here
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
```

### 6. マイグレーションの実行

```bash
python manage.py migrate
```

### 7. スーパーユーザーの作成

```bash
python manage.py createsuperuser
```

### 8. 静的ファイルの収集

```bash
python manage.py collectstatic --noinput
```

### 9. 開発サーバーの起動

```bash
python manage.py runserver
```

アプリケーションは http://127.0.0.1:8000/ でアクセス可能です。

## 📁 プロジェクト構成

```
spec_kit_webhatccyu/
├── acceptances/        # 検収管理
├── accounts/          # ユーザー認証
├── common/            # 共通機能
├── config/            # プロジェクト設定
├── contracts/         # 契約管理
├── deliveries/        # 納品管理
├── notifications/     # 通知システム
├── orders/            # 発注管理
├── payments/          # 支払管理
├── quotations/        # 見積管理
├── storage/           # ファイル管理
├── suppliers/         # サプライヤー管理
├── workflows/         # ワークフロー
├── templates/         # HTMLテンプレート
├── static/            # 静的ファイル
├── media/             # アップロードファイル
└── manage.py          # Django管理コマンド
```

## 🧪 テスト

```bash
# 全テスト実行
python manage.py test --noinput

# 特定アプリのテスト
python manage.py test suppliers --noinput

# 詳細表示
python manage.py test --verbosity=2
```

### テスト結果

- **総テスト数**: 36
- **成功**: 17 (47%)
- **失敗**: 4
- **エラー**: 15

詳細は `TEST_RESULTS_SUMMARY.md` を参照。

## 📚 ドキュメント

- **デプロイメントガイド**: `DEPLOYMENT_GUIDE.md`
- **テスト結果サマリー**: `TEST_RESULTS_SUMMARY.md`
- **フェーズ完了レポート**: `PHASE*_COMPLETE.md`

## 🌐 本番環境デプロイ

本番環境への展開については `DEPLOYMENT_GUIDE.md` を参照してください。

主な設定項目：
- `DEBUG = False`
- `ALLOWED_HOSTS` の設定
- HTTPS設定（SSL証明書）
- セキュアクッキー設定
- 環境変数管理

## 🔒 セキュリティ

- CSRF保護有効
- XSS保護有効
- パスワードハッシュ化
- セッション管理
- パーミッション制御

本番環境では追加のセキュリティ設定が必要です（`DEPLOYMENT_GUIDE.md` 参照）。

## 📊 データベーススキーマ

PostgreSQLの `webhaccyu_t` スキーマを使用：

- カスタムデータベースバックエンド実装
- 自動スキーマ作成機能
- テストDB自動生成

## 🤝 貢献

プロジェクトへの貢献を歓迎します：

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 ライセンス

このプロジェクトのライセンス情報はプロジェクトオーナーにお問い合わせください。

## 👤 作成者

- **プロジェクト**: spec_kit_webhatccyu
- **開発**: Django 5.0 + PostgreSQL

## 📞 サポート

問題や質問がある場合：

1. Issue を作成
2. `DEPLOYMENT_GUIDE.md` の確認
3. テストログの確認

---

**最終更新日**: 2026-01-08  
**バージョン**: 1.0.0
