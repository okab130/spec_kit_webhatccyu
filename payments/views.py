from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from datetime import datetime
import json
from .models import Invoice, InvoiceItem, Payment
from .forms import InvoiceForm, PaymentForm
from acceptances.models import Acceptance
from suppliers.models import Supplier


@login_required
def invoice_list(request):
    """請求書一覧"""
    if hasattr(request.user, 'supplier'):
        invoices = Invoice.objects.filter(supplier=request.user.supplier)
    else:
        invoices = Invoice.objects.all()
    
    # 検索
    from django.db import models as db_models
    search_query = request.GET.get('q', '')
    if search_query:
        invoices = invoices.filter(
            db_models.Q(invoice_number__icontains=search_query) |
            db_models.Q(supplier__company_name__icontains=search_query) |
            db_models.Q(acceptance__acceptance_number__icontains=search_query)
        )
    
    # ステータスフィルター
    status = request.GET.get('status', '')
    if status:
        invoices = invoices.filter(status=status)
    
    # 日付範囲フィルター
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        invoices = invoices.filter(invoice_date__gte=date_from)
    if date_to:
        invoices = invoices.filter(invoice_date__lte=date_to)
    
    invoices = invoices.order_by('-created_at')
    
    # ページネーション
    from django.core.paginator import Paginator
    paginator = Paginator(invoices, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'payments/invoice_list.html', {
        'page_obj': page_obj,
        'invoices': page_obj,
        'search_query': search_query,
        'status_filter': status,
        'date_from': date_from,
        'date_to': date_to,
        'status_choices': Invoice.STATUS_CHOICES,
    })


@login_required
def invoice_detail(request, pk):
    """請求書詳細"""
    invoice = get_object_or_404(Invoice, pk=pk)
    
    if hasattr(request.user, 'supplier'):
        if invoice.supplier != request.user.supplier:
            messages.error(request, '権限がありません。')
            return redirect('payments:invoice_list')
    
    return render(request, 'payments/invoice_detail.html', {
        'invoice': invoice
    })


@login_required
def invoice_create(request):
    """請求書作成（サプライヤー専用）"""
    if not hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーのみ請求書を作成できます。')
        return redirect('payments:invoice_list')
    
    supplier = request.user.supplier
    acceptances = Acceptance.objects.filter(
        delivery__purchase_order__contract__quotation__supplier=supplier,
        status='approved'
    ).exclude(invoices__isnull=False)
    
    if request.method == 'POST':
        form = InvoiceForm(request.POST)
        items_data = json.loads(request.POST.get('items_data', '[]'))
        
        if form.is_valid() and items_data:
            try:
                with transaction.atomic():
                    invoice = form.save(commit=False)
                    invoice.supplier = supplier
                    invoice.submitted_by = request.user
                    
                    subtotal = 0
                    for item_data in items_data:
                        subtotal += int(float(item_data['amount']))
                    
                    tax = int(subtotal * 0.1)
                    total = subtotal + tax
                    
                    invoice.subtotal = subtotal
                    invoice.tax = tax
                    invoice.total = total
                    invoice.status = 'submitted'
                    invoice.submitted_at = timezone.now()
                    invoice.save()
                    
                    for item_data in items_data:
                        InvoiceItem.objects.create(
                            invoice=invoice,
                            item_name=item_data['item_name'],
                            quantity=item_data['quantity'],
                            unit=item_data['unit'],
                            unit_price=item_data['unit_price'],
                            amount=item_data['amount'],
                            notes=item_data.get('notes', '')
                        )
                    
                    acceptance = invoice.acceptance
                    acceptance.delivery.purchase_order.status = 'invoiced'
                    acceptance.delivery.purchase_order.save()
                    
                    messages.success(request, f'請求書 {invoice.invoice_number} を作成しました。')
                    return redirect('payments:invoice_detail', pk=invoice.pk)
            except Exception as e:
                messages.error(request, f'請求書の作成に失敗しました: {str(e)}')
        else:
            messages.error(request, '入力内容を確認してください。')
    else:
        form = InvoiceForm()
        form.fields['acceptance'].queryset = acceptances
    
    return render(request, 'payments/invoice_create.html', {
        'form': form,
        'acceptances': acceptances
    })


@login_required
def payment_list(request):
    """支払一覧"""
    if hasattr(request.user, 'supplier'):
        payments = Payment.objects.filter(invoice__supplier=request.user.supplier)
    else:
        payments = Payment.objects.all()
    
    # 検索
    from django.db import models as db_models
    search_query = request.GET.get('q', '')
    if search_query:
        payments = payments.filter(
            db_models.Q(payment_number__icontains=search_query) |
            db_models.Q(invoice__invoice_number__icontains=search_query) |
            db_models.Q(invoice__supplier__company_name__icontains=search_query)
        )
    
    # ステータスフィルター
    status = request.GET.get('status', '')
    if status:
        payments = payments.filter(status=status)
    
    # 日付範囲フィルター
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        payments = payments.filter(payment_date__gte=date_from)
    if date_to:
        payments = payments.filter(payment_date__lte=date_to)
    
    payments = payments.order_by('-payment_date')
    
    # ページネーション
    from django.core.paginator import Paginator
    paginator = Paginator(payments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'payments/payment_list.html', {
        'page_obj': page_obj,
        'payments': page_obj,
        'search_query': search_query,
        'status_filter': status,
        'date_from': date_from,
        'date_to': date_to,
        'status_choices': Payment.STATUS_CHOICES,
    })


@login_required
def payment_detail(request, pk):
    """支払詳細"""
    payment = get_object_or_404(Payment, pk=pk)
    
    if hasattr(request.user, 'supplier'):
        if payment.invoice.supplier != request.user.supplier:
            messages.error(request, '権限がありません。')
            return redirect('payments:payment_list')
    
    return render(request, 'payments/payment_detail.html', {
        'payment': payment
    })


@login_required
def payment_create(request, invoice_id):
    """支払処理（社内経理専用）"""
    if hasattr(request.user, 'supplier'):
        messages.error(request, '社内ユーザーのみ支払処理を実行できます。')
        return redirect('payments:payment_list')
    
    invoice = get_object_or_404(Invoice, pk=invoice_id, status='submitted')
    
    if hasattr(invoice, 'payment'):
        messages.warning(request, 'この請求書は既に支払処理されています。')
        return redirect('payments:payment_detail', pk=invoice.payment.pk)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    payment = form.save(commit=False)
                    payment.invoice = invoice
                    payment.payment_amount = invoice.total
                    payment.processed_by = request.user
                    payment.status = 'completed'
                    payment.save()
                    
                    invoice.status = 'paid'
                    invoice.save()
                    
                    messages.success(request, f'支払 {payment.payment_number} を処理しました。')
                    return redirect('payments:payment_detail', pk=payment.pk)
            except Exception as e:
                messages.error(request, f'支払処理に失敗しました: {str(e)}')
        else:
            messages.error(request, '入力内容を確認してください。')
    else:
        initial_data = {
            'payment_date': datetime.now().date(),
            'payment_amount': invoice.total,
            'payment_method': '銀行振込'
        }
        form = PaymentForm(initial=initial_data)
    
    return render(request, 'payments/payment_create.html', {
        'form': form,
        'invoice': invoice
    })


@login_required
def payment_pending_list(request):
    """支払予定一覧（社内経理専用）"""
    if hasattr(request.user, 'supplier'):
        messages.error(request, '社内ユーザーのみアクセスできます。')
        return redirect('payments:invoice_list')

    pending_invoices = Invoice.objects.filter(status='submitted').exclude(payment__isnull=False)
    
    # 検索
    from django.db import models as db_models
    search_query = request.GET.get('q', '')
    if search_query:
        pending_invoices = pending_invoices.filter(
            db_models.Q(invoice_number__icontains=search_query) |
            db_models.Q(supplier__company_name__icontains=search_query)
        )
    
    # 日付範囲フィルター
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        pending_invoices = pending_invoices.filter(payment_due_date__gte=date_from)
    if date_to:
        pending_invoices = pending_invoices.filter(payment_due_date__lte=date_to)
    
    pending_invoices = pending_invoices.order_by('payment_due_date')
    
    # ページネーション
    from django.core.paginator import Paginator
    paginator = Paginator(pending_invoices, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'payments/payment_pending_list.html', {
        'page_obj': page_obj,
        'pending_invoices': page_obj,
        'search_query': search_query,
        'date_from': date_from,
        'date_to': date_to,
    })
