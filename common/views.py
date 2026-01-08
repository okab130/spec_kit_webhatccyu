from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta
from suppliers.models import Supplier
from quotations.models import QuotationRequest, Quotation
from orders.models import PurchaseOrder
from deliveries.models import Delivery
from payments.models import Invoice, Payment

def home(request):
    """トップページ"""
    return render(request, 'home.html')

def user_manual(request):
    """利用者マニュアル"""
    return render(request, 'docs/user_manual.html')

def operation_manual(request):
    """運用手順書"""
    return render(request, 'docs/operation_manual.html')

@login_required
def dashboard(request):
    """ダッシュボード - ユーザータイプに応じて振り分け"""
    user = request.user
    
    # サプライヤーユーザーの場合
    if hasattr(user, 'supplier'):
        return supplier_dashboard(request)
    
    # 社内ユーザーの場合
    return internal_dashboard(request)

@login_required
def internal_dashboard(request):
    """社内ユーザー向けダッシュボード"""
    today = timezone.now().date()
    week_from_now = today + timedelta(days=7)
    
    # 承認待ちサプライヤー件数
    pending_suppliers_count = Supplier.objects.filter(status='pending').count()
    
    # 見積依頼件数（ステータス別）
    quotation_requests = {
        'draft': QuotationRequest.objects.filter(status='draft').count(),
        'sent': QuotationRequest.objects.filter(status='sent').count(),
        'received': QuotationRequest.objects.filter(status='received').count(),
    }
    
    # 承認待ち件数（見積依頼）
    pending_approvals_count = QuotationRequest.objects.filter(status='draft').count()
    
    # 納品予定一覧（今後7日間）
    upcoming_deliveries = PurchaseOrder.objects.filter(
        delivery_date__gte=today,
        delivery_date__lte=week_from_now,
        status__in=['issued', 'confirmed']
    ).select_related('contract__quotation__supplier').order_by('delivery_date')[:10]
    
    # 支払予定一覧（今後7日間）
    upcoming_payments = Invoice.objects.filter(
        payment_due_date__gte=today,
        payment_due_date__lte=week_from_now,
        status='submitted'
    ).select_related('supplier').order_by('payment_due_date')[:10]
    
    # 最近の見積依頼
    recent_requests = QuotationRequest.objects.all().order_by('-created_at')[:5]
    
    # 統計情報
    stats = {
        'total_suppliers': Supplier.objects.filter(status='approved').count(),
        'total_contracts': PurchaseOrder.objects.count(),
        'pending_invoices': Invoice.objects.filter(status='submitted').count(),
        'completed_payments': Payment.objects.filter(status='completed').count(),
    }
    
    context = {
        'pending_suppliers_count': pending_suppliers_count,
        'quotation_requests': quotation_requests,
        'pending_approvals_count': pending_approvals_count,
        'upcoming_deliveries': upcoming_deliveries,
        'upcoming_payments': upcoming_payments,
        'recent_requests': recent_requests,
        'stats': stats,
        'today': today,
    }
    
    return render(request, 'dashboard/internal_dashboard.html', context)

@login_required
def supplier_dashboard(request):
    """サプライヤー向けダッシュボード"""
    supplier = request.user.supplier
    today = timezone.now().date()
    
    # 見積依頼件数
    pending_quotation_requests = QuotationRequest.objects.filter(
        request_suppliers__supplier=supplier,
        status='sent'
    ).exclude(
        quotations__supplier=supplier
    ).count()
    
    # 未回答見積一覧
    unanswered_requests = QuotationRequest.objects.filter(
        request_suppliers__supplier=supplier,
        status='sent'
    ).exclude(
        quotations__supplier=supplier
    ).order_by('-created_at')[:5]
    
    # 納品予定（発注済み）
    upcoming_deliveries = PurchaseOrder.objects.filter(
        contract__quotation__supplier=supplier,
        status__in=['issued', 'confirmed'],
        delivery_date__gte=today
    ).order_by('delivery_date')[:5]
    
    # 請求状況
    invoice_stats = {
        'draft': Invoice.objects.filter(supplier=supplier, status='draft').count(),
        'submitted': Invoice.objects.filter(supplier=supplier, status='submitted').count(),
        'paid': Invoice.objects.filter(supplier=supplier, status='paid').count(),
    }
    
    # 最近の請求書
    recent_invoices = Invoice.objects.filter(
        supplier=supplier
    ).order_by('-created_at')[:5]
    
    # ストレージ使用量（現在はサポートしていないためダミーデータ）
    storage_info = {
        'used': 0,
        'quota': 1000,
        'percentage': 0,
    }
    
    # 統計情報
    stats = {
        'total_quotations': Quotation.objects.filter(supplier=supplier).count(),
        'selected_quotations': Quotation.objects.filter(supplier=supplier, status='selected').count(),
        'total_deliveries': Delivery.objects.filter(purchase_order__contract__quotation__supplier=supplier).count(),
        'total_invoices': Invoice.objects.filter(supplier=supplier).count(),
    }
    
    context = {
        'supplier': supplier,
        'pending_quotation_requests': pending_quotation_requests,
        'unanswered_requests': unanswered_requests,
        'upcoming_deliveries': upcoming_deliveries,
        'invoice_stats': invoice_stats,
        'recent_invoices': recent_invoices,
        'storage_info': storage_info,
        'stats': stats,
        'today': today,
    }
    
    return render(request, 'dashboard/supplier_dashboard.html', context)
