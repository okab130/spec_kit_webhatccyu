from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import PurchaseOrder, PurchaseOrderItem
from .forms import PurchaseOrderForm, PurchaseOrderItemFormSet
from contracts.models import Contract


@login_required
def order_list(request):
    """発注書一覧"""
    if request.user.user_type == 'supplier':
        # サプライヤーは自社への発注のみ
        orders = PurchaseOrder.objects.filter(
            contract__quotation__supplier__user=request.user
        )
    else:
        # 社内ユーザーは全発注
        orders = PurchaseOrder.objects.all()

    # 検索
    from django.db import models as db_models
    search_query = request.GET.get('q', '')
    if search_query:
        orders = orders.filter(
            db_models.Q(order_number__icontains=search_query) |
            db_models.Q(supplier__company_name__icontains=search_query) |
            db_models.Q(delivery_location__icontains=search_query)
        )
    
    # ステータスフィルター
    status = request.GET.get('status', '')
    if status:
        orders = orders.filter(status=status)
    
    # 日付範囲フィルター
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        orders = orders.filter(order_date__gte=date_from)
    if date_to:
        orders = orders.filter(order_date__lte=date_to)
    
    orders = orders.order_by('-created_at')
    
    # ページネーション
    from django.core.paginator import Paginator
    paginator = Paginator(orders, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'orders': page_obj,
        'search_query': search_query,
        'status_filter': status,
        'date_from': date_from,
        'date_to': date_to,
        'status_choices': PurchaseOrder.STATUS_CHOICES,
    }
    return render(request, 'orders/order_list.html', context)


@login_required
def order_detail(request, pk):
    """発注書詳細"""
    order = get_object_or_404(PurchaseOrder, pk=pk)
    
    # 権限チェック
    if request.user.user_type == 'supplier':
        if order.contract.quotation.supplier.user != request.user:
            messages.error(request, 'アクセス権限がありません。')
            return redirect('orders:order_list')
    
    context = {
        'order': order,
    }
    return render(request, 'orders/order_detail.html', context)


@login_required
def order_create(request):
    """発注書作成"""
    if request.user.user_type == 'supplier':
        messages.error(request, '発注書作成は社内ユーザーのみ可能です。')
        return redirect('orders:order_list')
    
    contract_id = request.GET.get('contract')
    contract = None
    
    if contract_id:
        contract = get_object_or_404(Contract, pk=contract_id, status='approved')
    
    if request.method == 'POST':
        form = PurchaseOrderForm(request.POST)
        formset = PurchaseOrderItemFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            order = form.save(commit=False)
            
            # 発注番号生成
            today = timezone.now()
            date_str = today.strftime('%Y%m%d')
            latest = PurchaseOrder.objects.filter(
                order_number__startswith=f'PO-{date_str}'
            ).order_by('-order_number').first()
            
            if latest:
                last_num = int(latest.order_number.split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            
            order.order_number = f'PO-{date_str}-{new_num:04d}'
            order.created_by = request.user
            order.status = 'issued'
            order.save()
            
            # 明細保存
            formset.instance = order
            formset.save()
            
            messages.success(request, f'発注書を作成しました。（発注番号: {order.order_number}）')
            return redirect('orders:order_detail', pk=order.pk)
    else:
        initial_data = {}
        if contract:
            # 契約から初期値をコピー
            initial_data = {
                'contract': contract,
                'order_date': timezone.now().date(),
                'total_amount': contract.contract_amount,
            }
        
        form = PurchaseOrderForm(initial=initial_data)
        formset = PurchaseOrderItemFormSet()
        
        # 契約明細から発注明細を生成
        if contract:
            formset_data = []
            for item in contract.items.all():
                formset_data.append({
                    'item_name': item.item_name,
                    'quantity': item.quantity,
                    'unit': item.unit,
                    'unit_price': item.unit_price,
                    'amount': item.amount,
                    'notes': item.notes,
                })
            formset.initial = formset_data
    
    context = {
        'form': form,
        'formset': formset,
        'contract': contract,
    }
    return render(request, 'orders/order_form.html', context)
