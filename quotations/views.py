from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import transaction, models
from datetime import datetime
from .models import (
    QuotationRequest,
    QuotationRequestSupplier,
    Quotation,
    QuotationItem
)
from .forms import (
    QuotationRequestForm,
    QuotationRequestItemFormSet,
    QuotationForm,
    QuotationItemFormSet
)


def generate_request_number():
    """見積依頼番号を生成（QR-YYYYMMDD-XXXX）"""
    today = datetime.now()
    prefix = f"QR-{today.strftime('%Y%m%d')}"
    last_request = QuotationRequest.objects.filter(
        request_number__startswith=prefix
    ).order_by('-request_number').first()
    
    if last_request:
        last_num = int(last_request.request_number.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1
    
    return f"{prefix}-{new_num:04d}"


def generate_quotation_number():
    """見積番号を生成（QT-YYYYMMDD-XXXX）"""
    today = datetime.now()
    prefix = f"QT-{today.strftime('%Y%m%d')}"
    last_quotation = Quotation.objects.filter(
        quotation_number__startswith=prefix
    ).order_by('-quotation_number').first()
    
    if last_quotation:
        last_num = int(last_quotation.quotation_number.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1
    
    return f"{prefix}-{new_num:04d}"


@login_required
def quotation_request_list(request):
    """見積依頼一覧（社内ユーザー向け）"""
    if hasattr(request.user, 'supplier'):
        return redirect('quotations:supplier_request_list')
    
    requests = QuotationRequest.objects.all().select_related('created_by')
    
    # 検索
    search_query = request.GET.get('q', '')
    if search_query:
        requests = requests.filter(
            models.Q(request_number__icontains=search_query) |
            models.Q(title__icontains=search_query) |
            models.Q(description__icontains=search_query)
        )
    
    # ステータスフィルター
    status = request.GET.get('status', '')
    if status:
        requests = requests.filter(status=status)
    
    # 契約種類フィルター
    contract_type = request.GET.get('contract_type', '')
    if contract_type:
        requests = requests.filter(contract_type=contract_type)
    
    # 日付範囲フィルター
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        requests = requests.filter(created_at__gte=date_from)
    if date_to:
        requests = requests.filter(created_at__lte=date_to + ' 23:59:59')
    
    requests = requests.order_by('-created_at')
    
    # ページネーション
    from django.core.paginator import Paginator
    paginator = Paginator(requests, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'requests': page_obj,
        'search_query': search_query,
        'status_filter': status,
        'contract_type_filter': contract_type,
        'date_from': date_from,
        'date_to': date_to,
        'status_choices': QuotationRequest.STATUS_CHOICES,
        'contract_type_choices': QuotationRequest.CONTRACT_TYPE_CHOICES,
    }
    return render(request, 'quotations/request_list.html', context)


@login_required
@transaction.atomic
def quotation_request_create(request):
    """見積依頼作成（社内ユーザー）"""
    if hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーは見積依頼を作成できません。')
        return redirect('quotations:supplier_request_list')
    
    if request.method == 'POST':
        form = QuotationRequestForm(request.POST)
        formset = QuotationRequestItemFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            quotation_request = form.save(commit=False)
            quotation_request.request_number = generate_request_number()
            quotation_request.created_by = request.user
            quotation_request.status = 'sent'
            quotation_request.save()
            
            formset.instance = quotation_request
            formset.save()
            
            # サプライヤーへの通知
            suppliers = form.cleaned_data['suppliers']
            for supplier in suppliers:
                QuotationRequestSupplier.objects.create(
                    request=quotation_request,
                    supplier=supplier,
                    notified_at=timezone.now()
                )
            
            messages.success(request, f'見積依頼 {quotation_request.request_number} を作成しました。')
            return redirect('quotations:request_detail', pk=quotation_request.pk)
    else:
        form = QuotationRequestForm()
        formset = QuotationRequestItemFormSet()
    
    context = {
        'form': form,
        'formset': formset,
    }
    return render(request, 'quotations/request_form.html', context)


@login_required
def quotation_request_detail(request, pk):
    """見積依頼詳細"""
    quotation_request = get_object_or_404(QuotationRequest, pk=pk)
    
    # アクセス権限チェック
    if hasattr(request.user, 'supplier'):
        # サプライヤーは自分への依頼のみ閲覧可
        if not QuotationRequestSupplier.objects.filter(
            request=quotation_request,
            supplier=request.user.supplier
        ).exists():
            messages.error(request, 'この見積依頼にアクセスする権限がありません。')
            return redirect('quotations:supplier_request_list')
    
    quotations = quotation_request.quotations.all().select_related('supplier')
    request_suppliers = quotation_request.request_suppliers.all().select_related('supplier')
    
    context = {
        'quotation_request': quotation_request,
        'quotations': quotations,
        'request_suppliers': request_suppliers,
    }
    return render(request, 'quotations/request_detail.html', context)


@login_required
def supplier_request_list(request):
    """見積依頼一覧（サプライヤー向け）"""
    if not hasattr(request.user, 'supplier'):
        return redirect('quotations:request_list')
    
    supplier = request.user.supplier
    request_suppliers = QuotationRequestSupplier.objects.filter(
        supplier=supplier
    ).select_related('request', 'request__created_by')
    
    # 検索
    search_query = request.GET.get('q', '')
    if search_query:
        request_suppliers = request_suppliers.filter(
            models.Q(request__request_number__icontains=search_query) |
            models.Q(request__title__icontains=search_query) |
            models.Q(request__description__icontains=search_query)
        )
    
    # 回答状況フィルター
    response_status = request.GET.get('response_status', '')
    if response_status == 'responded':
        request_suppliers = request_suppliers.filter(responded_at__isnull=False)
    elif response_status == 'not_responded':
        request_suppliers = request_suppliers.filter(responded_at__isnull=True)
    
    # 契約種類フィルター
    contract_type = request.GET.get('contract_type', '')
    if contract_type:
        request_suppliers = request_suppliers.filter(request__contract_type=contract_type)
    
    request_suppliers = request_suppliers.order_by('-request__created_at')
    
    # ページネーション
    from django.core.paginator import Paginator
    paginator = Paginator(request_suppliers, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'request_suppliers': page_obj,
        'search_query': search_query,
        'response_status': response_status,
        'contract_type_filter': contract_type,
        'contract_type_choices': QuotationRequest.CONTRACT_TYPE_CHOICES,
    }
    return render(request, 'quotations/supplier_request_list.html', context)


@login_required
@transaction.atomic
def quotation_respond(request, request_pk):
    """見積回答（サプライヤー）"""
    if not hasattr(request.user, 'supplier'):
        messages.error(request, '社内ユーザーは見積回答できません。')
        return redirect('quotations:request_list')
    
    supplier = request.user.supplier
    quotation_request = get_object_or_404(QuotationRequest, pk=request_pk)
    
    # アクセス権限チェック
    request_supplier = get_object_or_404(
        QuotationRequestSupplier,
        request=quotation_request,
        supplier=supplier
    )
    
    # 既に回答済みの場合は編集
    quotation = Quotation.objects.filter(
        request=quotation_request,
        supplier=supplier
    ).first()
    
    if request.method == 'POST':
        form = QuotationForm(request.POST, instance=quotation)
        formset = QuotationItemFormSet(request.POST, instance=quotation)
        
        if form.is_valid() and formset.is_valid():
            quotation = form.save(commit=False)
            if not quotation.pk:
                quotation.quotation_number = generate_quotation_number()
                quotation.request = quotation_request
                quotation.supplier = supplier
            quotation.status = 'submitted'
            quotation.save()
            
            formset.instance = quotation
            formset.save()
            
            # 金額計算
            quotation.calculate_totals()
            
            # 回答日時を更新
            if not request_supplier.responded_at:
                request_supplier.responded_at = timezone.now()
                request_supplier.save()
            
            # 見積依頼のステータス更新
            if quotation_request.status == 'sent':
                quotation_request.status = 'responded'
                quotation_request.save()
            
            messages.success(request, f'見積 {quotation.quotation_number} を提出しました。')
            return redirect('quotations:quotation_detail', pk=quotation.pk)
    else:
        form = QuotationForm(instance=quotation)
        formset = QuotationItemFormSet(instance=quotation)
        
        # 初回の場合、依頼明細をコピー
        if not quotation and not request.POST:
            initial_items = []
            for item in quotation_request.items.all():
                initial_items.append({
                    'item_name': item.item_name,
                    'quantity': item.quantity,
                    'unit': item.unit,
                    'unit_price': item.unit_price or 0,
                    'amount': item.amount or 0,
                    'notes': item.notes,
                })
            formset = QuotationItemFormSet(initial=initial_items)
    
    context = {
        'form': form,
        'formset': formset,
        'quotation_request': quotation_request,
        'quotation': quotation,
    }
    return render(request, 'quotations/quotation_form.html', context)


@login_required
def quotation_detail(request, pk):
    """見積詳細"""
    quotation = get_object_or_404(Quotation, pk=pk)
    
    # アクセス権限チェック
    if hasattr(request.user, 'supplier'):
        if quotation.supplier != request.user.supplier:
            messages.error(request, 'この見積にアクセスする権限がありません。')
            return redirect('quotations:supplier_request_list')
    
    context = {
        'quotation': quotation,
    }
    return render(request, 'quotations/quotation_detail.html', context)


@login_required
def quotation_compare(request, request_pk):
    """見積比較（社内ユーザー）"""
    if hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーは見積比較にアクセスできません。')
        return redirect('quotations:supplier_request_list')
    
    quotation_request = get_object_or_404(QuotationRequest, pk=request_pk)
    quotations = quotation_request.quotations.filter(status='submitted').select_related('supplier')
    
    context = {
        'quotation_request': quotation_request,
        'quotations': quotations,
    }
    return render(request, 'quotations/quotation_compare.html', context)


@login_required
@transaction.atomic
def quotation_select(request, pk):
    """見積選定（社内ユーザー）"""
    if hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーは見積選定できません。')
        return redirect('quotations:supplier_request_list')
    
    quotation = get_object_or_404(Quotation, pk=pk)
    
    if request.method == 'POST':
        # 選定された見積
        quotation.status = 'selected'
        quotation.save()
        
        # 他の見積を不採用に
        Quotation.objects.filter(
            request=quotation.request
        ).exclude(pk=quotation.pk).update(status='rejected')
        
        # 見積依頼のステータス更新
        quotation.request.status = 'selected'
        quotation.request.save()
        
        messages.success(request, f'見積 {quotation.quotation_number} を選定しました。')
        return redirect('quotations:request_detail', pk=quotation.request.pk)
    
    context = {
        'quotation': quotation,
    }
    return render(request, 'quotations/quotation_select_confirm.html', context)


@login_required
def my_quotations(request):
    """自分の見積一覧（サプライヤー）"""
    if not hasattr(request.user, 'supplier'):
        return redirect('quotations:request_list')

    supplier = request.user.supplier
    quotations = Quotation.objects.filter(supplier=supplier).select_related('request')

    context = {
        'quotations': quotations,
    }
    return render(request, 'quotations/my_quotations.html', context)


@login_required
def quotation_detail_api(request, pk):
    """見積詳細API（JSON）"""
    from django.http import JsonResponse
    
    quotation = get_object_or_404(Quotation, pk=pk)
    
    # アクセス権限チェック
    if hasattr(request.user, 'supplier'):
        if quotation.supplier != request.user.supplier:
            return JsonResponse({'error': 'アクセス権限がありません'}, status=403)
    
    # 見積明細を取得
    items = []
    for item in quotation.items.all():
        items.append({
            'item_name': item.item_name,
            'quantity': str(item.quantity),
            'unit': item.unit,
            'unit_price': str(item.unit_price),
            'amount': str(item.amount),
            'notes': item.notes or '',
        })
    
    data = {
        'id': quotation.id,
        'quotation_number': quotation.quotation_number,
        'supplier': quotation.supplier.company_name,
        'subtotal': str(quotation.subtotal),
        'tax': str(quotation.tax),
        'total': str(quotation.total),
        'items': items,
    }
    
    return JsonResponse(data)
