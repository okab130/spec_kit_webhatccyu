"""
通知生成ユーティリティ

各機能からの通知生成を簡単にするためのヘルパー関数
"""
from notifications.views import create_notification, create_bulk_notifications


def notify_quotation_request(quotation_request, suppliers):
    """見積依頼の通知（サプライヤーへ）"""
    title = f"新規見積依頼: {quotation_request.title}"
    message = f"見積依頼番号: {quotation_request.request_number}\n回答期限: {quotation_request.response_deadline.strftime('%Y/%m/%d')}"
    link_url = f"/quotations/supplier/requests/{quotation_request.pk}/"
    
    recipients = [supplier.user for supplier in suppliers]
    create_bulk_notifications(
        recipients=recipients,
        notification_type='quotation_request',
        title=title,
        message=message,
        link_url=link_url
    )


def notify_quotation_response(quotation):
    """見積回答の通知（社内担当者へ）"""
    title = f"見積回答受信: {quotation.request.title}"
    message = f"サプライヤー: {quotation.supplier.company_name}\n見積番号: {quotation.quotation_number}"
    link_url = f"/quotations/requests/{quotation.request.pk}/"
    
    create_notification(
        recipient=quotation.request.created_by,
        notification_type='quotation_response',
        title=title,
        message=message,
        link_url=link_url
    )


def notify_delivery_registered(delivery):
    """納品登録の通知（社内担当者へ）"""
    title = f"納品登録: {delivery.delivery_number}"
    message = f"サプライヤー: {delivery.purchase_order.contract.quotation.supplier.company_name}\n納品日: {delivery.delivery_date.strftime('%Y/%m/%d')}"
    link_url = f"/deliveries/{delivery.pk}/"
    
    create_notification(
        recipient=delivery.purchase_order.created_by,
        notification_type='delivery_registered',
        title=title,
        message=message,
        link_url=link_url
    )


def notify_acceptance_completed(acceptance):
    """検収完了の通知（サプライヤーへ）"""
    supplier = acceptance.delivery.purchase_order.contract.quotation.supplier
    title = f"検収完了: {acceptance.acceptance_number}"
    message = f"検収結果: {acceptance.get_result_display()}\n検収日: {acceptance.acceptance_date.strftime('%Y/%m/%d')}"
    link_url = f"/acceptances/{acceptance.pk}/"
    
    create_notification(
        recipient=supplier.user,
        notification_type='acceptance_completed',
        title=title,
        message=message,
        link_url=link_url
    )


def notify_payment_completed(payment):
    """支払完了の通知（サプライヤーへ）"""
    supplier = payment.invoice.acceptance.delivery.purchase_order.contract.quotation.supplier
    title = f"支払完了: {payment.payment_number}"
    message = f"支払金額: ¥{payment.payment_amount:,}\n支払日: {payment.payment_date.strftime('%Y/%m/%d')}"
    link_url = f"/payments/details/{payment.pk}/"
    
    create_notification(
        recipient=supplier.user,
        notification_type='payment_completed',
        title=title,
        message=message,
        link_url=link_url
    )


def notify_supplier_approved(supplier):
    """サプライヤー承認の通知（サプライヤーへ）"""
    title = "サプライヤー登録が承認されました"
    message = f"会社名: {supplier.company_name}\nログイン用パスワードをメールで送信しました。"
    link_url = "/dashboard/"
    
    create_notification(
        recipient=supplier.user,
        notification_type='supplier_approved',
        title=title,
        message=message,
        link_url=link_url
    )
