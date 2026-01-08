# Phase 7 Implementation Complete - 請求・支払機能

## 完了日時
2026-01-08

## 実装内容

### 1. データモデル (models.py)

#### Invoice (請求書)
- invoice_number: 請求書番号（自動採番: INV-YYYYMMDD-XXXX）
- acceptance: 検収との紐付け
- supplier: サプライヤー
- invoice_date: 請求日
- payment_due_date: 支払期限
- subtotal, tax, total: 金額関連
- status: ステータス（draft/submitted/approved/paid/rejected）
- submitted_by, submitted_at: 提出情報

#### InvoiceItem (請求書明細)
- invoice: 請求書
- item_name: 品目名
- quantity: 数量
- unit: 単位
- unit_price: 単価
- amount: 金額
- notes: 備考

#### Payment (支払)
- payment_number: 支払番号（自動採番: PAY-YYYYMMDD-XXXX）
- invoice: 請求書（1対1関係）
- payment_date: 支払日
- payment_amount: 支払金額
- payment_method: 支払方法
- transfer_fee: 振込手数料
- status: ステータス（scheduled/processing/completed/cancelled）
- processed_by: 処理者
- approved_by: 承認者

### 2. 機能実装 (views.py)

#### サプライヤー向け機能
- **invoice_list**: 請求書一覧表示
- **invoice_create**: 請求書作成（検収から作成、明細動的追加、金額自動計算）
- **invoice_detail**: 請求書詳細表示

#### 社内ユーザー（経理）向け機能
- **payment_pending_list**: 支払予定一覧（提出済み請求書）
- **payment_create**: 支払処理（請求書から支払作成）
- **payment_list**: 支払一覧
- **payment_detail**: 支払詳細

### 3. フォーム (forms.py)
- InvoiceForm: 請求書作成フォーム
- InvoiceItemForm: 請求書明細フォーム
- PaymentForm: 支払フォーム

### 4. テンプレート
- invoice_list.html: 請求書一覧
- invoice_create.html: 請求書作成（JavaScript連携で明細動的追加・金額自動計算）
- invoice_detail.html: 請求書詳細
- payment_pending_list.html: 支払予定一覧
- payment_create.html: 支払処理
- payment_list.html: 支払一覧
- payment_detail.html: 支払詳細

### 5. URL設定
- /payments/invoices/ : 請求書一覧
- /payments/invoices/create/ : 請求書作成
- /payments/invoices/<id>/ : 請求書詳細
- /payments/payments/ : 支払一覧
- /payments/payments/pending/ : 支払予定一覧
- /payments/payments/<id>/ : 支払詳細
- /payments/payments/create/<invoice_id>/ : 支払処理

### 6. Admin管理画面
- InvoiceAdmin: 請求書管理（明細インライン編集対応）
- PaymentAdmin: 支払管理

### 7. ナビゲーション更新
base.htmlに以下を追加：
- サプライヤー向け: 「請求書」メニュー
- 社内ユーザー向け: 「支払」メニュー
- その他の主要機能へのリンクも追加（契約、検収など）

## 主要機能の流れ

### サプライヤー側の操作
1. 検収承認後、請求書作成画面にアクセス
2. 検収を選択し、請求日・支払期限を入力
3. 明細を入力（動的追加可能）
4. 数量×単価で金額自動計算
5. 小計・消費税・合計を自動計算
6. 請求書提出（ステータス: submitted）

### 社内ユーザー（経理）側の操作
1. 支払予定一覧で提出済み請求書を確認
2. 請求書詳細を確認
3. 支払処理画面で支払情報を入力
4. 支払を処理（ステータス: completed）
5. 請求書のステータスが自動的に「支払済み」に更新
6. 発注書のステータスが「請求済み」に更新

## テクニカルポイント

### JavaScriptによる動的処理
- 請求書明細の動的追加・削除
- リアルタイム金額計算
- 消費税(10%)自動計算

### データ連携
- 検収 → 請求書 → 支払の一連の流れ
- ステータス自動更新
  - 請求書提出時: 発注書を「invoiced」に
  - 支払完了時: 請求書を「paid」に

### 権限制御
- サプライヤーは自社の請求書・支払のみ表示
- 社内ユーザーは全データにアクセス可能
- 支払処理は社内ユーザーのみ実行可能

### 自動採番
- 請求書番号: INV-YYYYMMDD-XXXX
- 支払番号: PAY-YYYYMMDD-XXXX
- 日付ごとの連番管理

## 次のステップ（フェーズ8）

次はダッシュボード・通知機能の実装：
1. 社内ユーザー向けダッシュボード
2. サプライヤー向けダッシュボード
3. 簡易通知機能
4. 検索・フィルター機能の強化

## テスト確認項目

- [x] マイグレーション実行成功
- [x] 開発サーバー起動成功
- [ ] 請求書作成動作確認
- [ ] 支払処理動作確認
- [ ] 権限制御動作確認
- [ ] ステータス連動確認

## 備考

- 支払承認ワークフローは簡易版のため、後のフェーズで拡張予定
- 通知機能（メール送信）も後のフェーズで実装予定
- PDF生成機能は優先度低のため、時間があれば実装
