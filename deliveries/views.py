from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from datetime import datetime
from .models import Delivery, DeliveryItem
from .forms import DeliveryForm, DeliveryItemFormSet
from orders.models import PurchaseOrder

@login_required
def delivery_list(request):
    if request.user.user_type == 'supplier':
        supplier = request.user.supplier
        deliveries = Delivery.objects.filter(purchase_order__contract__quotation__supplier=supplier)
    else:
        deliveries = Delivery.objects.all()
    
    # 検索
    from django.db import models as db_models
    search_query = request.GET.get('q', '')
    if search_query:
        deliveries = deliveries.filter(
            db_models.Q(delivery_number__icontains=search_query) |
            db_models.Q(purchase_order__order_number__icontains=search_query) |
            db_models.Q(delivery_location__icontains=search_query)
        )
    
    # ステータスフィルター
    status = request.GET.get('status', '')
    if status:
        deliveries = deliveries.filter(status=status)
    
    # 日付範囲フィルター
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        deliveries = deliveries.filter(delivery_date__gte=date_from)
    if date_to:
        deliveries = deliveries.filter(delivery_date__lte=date_to)
    
    deliveries = deliveries.order_by('-created_at')
    
    # ページネーション
    from django.core.paginator import Paginator
    paginator = Paginator(deliveries, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'deliveries/delivery_list.html', {
        'page_obj': page_obj,
        'deliveries': page_obj,
        'search_query': search_query,
        'status_filter': status,
        'date_from': date_from,
        'date_to': date_to,
        'status_choices': Delivery.STATUS_CHOICES,
    })

@login_required
def delivery_detail(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    
    if request.user.user_type == 'supplier':
        if delivery.purchase_order.contract.quotation.supplier != request.user.supplier:
            messages.error(request, 'この納品情報にアクセスする権限がありません。')
            return redirect('deliveries:delivery_list')
    
    return render(request, 'deliveries/delivery_detail.html', {
        'delivery': delivery
    })

@login_required
def delivery_create(request, po_id=None):
    if request.user.user_type != 'supplier':
        messages.error(request, 'サプライヤーのみ納品登録が可能です。')
        return redirect('deliveries:delivery_list')
    
    supplier = request.user.supplier
    purchase_order = None
    
    if po_id:
        purchase_order = get_object_or_404(PurchaseOrder, pk=po_id, contract__quotation__supplier=supplier)
    
    if request.method == 'POST':
        form = DeliveryForm(request.POST)
        formset = DeliveryItemFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                delivery = form.save(commit=False)
                
                today = datetime.now()
                delivery_number = f"DL-{today.strftime('%Y%m%d')}-{Delivery.objects.filter(delivery_number__startswith=f'DL-{today.strftime('%Y%m%d')}').count() + 1:04d}"
                delivery.delivery_number = delivery_number
                delivery.delivered_by = request.user
                delivery.status = 'delivered'
                delivery.save()
                
                formset.instance = delivery
                formset.save()
                
                purchase_order = delivery.purchase_order
                purchase_order.status = 'delivered'
                purchase_order.save()
                
                messages.success(request, f'納品情報を登録しました。納品番号: {delivery_number}')
                return redirect('deliveries:delivery_detail', pk=delivery.pk)
    else:
        initial = {}
        if purchase_order:
            initial['purchase_order'] = purchase_order
            initial['delivery_location'] = purchase_order.delivery_location
        
        form = DeliveryForm(initial=initial)
        formset = DeliveryItemFormSet()
        
        if purchase_order:
            form.fields['purchase_order'].queryset = PurchaseOrder.objects.filter(pk=purchase_order.pk)
        else:
            form.fields['purchase_order'].queryset = PurchaseOrder.objects.filter(
                contract__quotation__supplier=supplier,
                status__in=['issued', 'confirmed', 'in_progress']
            ).exclude(
                status='delivered'
            )
    
    return render(request, 'deliveries/delivery_form.html', {
        'form': form,
        'formset': formset,
        'purchase_order': purchase_order
    })

@login_required
def delivery_update(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    
    if request.user.user_type == 'supplier':
        if delivery.purchase_order.contract.quotation.supplier != request.user.supplier:
            messages.error(request, 'この納品情報を編集する権限がありません。')
            return redirect('deliveries:delivery_list')
    
    if delivery.status != 'draft':
        messages.error(request, '下書き状態の納品情報のみ編集可能です。')
        return redirect('deliveries:delivery_detail', pk=pk)
    
    if request.method == 'POST':
        form = DeliveryForm(request.POST, instance=delivery)
        formset = DeliveryItemFormSet(request.POST, instance=delivery)
        
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()
                
                messages.success(request, '納品情報を更新しました。')
                return redirect('deliveries:delivery_detail', pk=delivery.pk)
    else:
        form = DeliveryForm(instance=delivery)
        formset = DeliveryItemFormSet(instance=delivery)
        form.fields['purchase_order'].queryset = PurchaseOrder.objects.filter(pk=delivery.purchase_order.pk)
    
    return render(request, 'deliveries/delivery_form.html', {
        'form': form,
        'formset': formset,
        'delivery': delivery
    })
