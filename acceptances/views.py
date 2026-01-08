from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from datetime import datetime
from .models import Acceptance
from .forms import AcceptanceForm
from deliveries.models import Delivery

@login_required
def acceptance_list(request):
    if request.user.user_type == 'supplier':
        messages.error(request, '検収情報へのアクセス権限がありません。')
        return redirect('accounts:dashboard')

    acceptances = Acceptance.objects.all()
    
    # 検索
    from django.db import models as db_models
    search_query = request.GET.get('q', '')
    if search_query:
        acceptances = acceptances.filter(
            db_models.Q(acceptance_number__icontains=search_query) |
            db_models.Q(delivery__delivery_number__icontains=search_query) |
            db_models.Q(inspector__email__icontains=search_query)
        )
    
    # 結果フィルター
    result = request.GET.get('result', '')
    if result:
        acceptances = acceptances.filter(result=result)
    
    # ステータスフィルター
    status = request.GET.get('status', '')
    if status:
        acceptances = acceptances.filter(status=status)
    
    # 日付範囲フィルター
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        acceptances = acceptances.filter(acceptance_date__gte=date_from)
    if date_to:
        acceptances = acceptances.filter(acceptance_date__lte=date_to)
    
    acceptances = acceptances.order_by('-created_at')
    
    # ページネーション
    from django.core.paginator import Paginator
    paginator = Paginator(acceptances, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'acceptances/acceptance_list.html', {
        'page_obj': page_obj,
        'acceptances': page_obj,
        'search_query': search_query,
        'result_filter': result,
        'status_filter': status,
        'date_from': date_from,
        'date_to': date_to,
        'result_choices': Acceptance.RESULT_CHOICES,
        'status_choices': Acceptance.STATUS_CHOICES,
    })

@login_required
def acceptance_detail(request, pk):
    if request.user.user_type == 'supplier':
        messages.error(request, '検収情報へのアクセス権限がありません。')
        return redirect('accounts:dashboard')
    
    acceptance = get_object_or_404(Acceptance, pk=pk)
    
    return render(request, 'acceptances/acceptance_detail.html', {
        'acceptance': acceptance
    })

@login_required
def acceptance_create(request, delivery_id=None):
    if request.user.user_type == 'supplier':
        messages.error(request, '検収登録の権限がありません。')
        return redirect('accounts:dashboard')
    
    delivery = None
    if delivery_id:
        delivery = get_object_or_404(Delivery, pk=delivery_id)
        
        if hasattr(delivery, 'acceptance'):
            messages.warning(request, 'この納品は既に検収済みです。')
            return redirect('acceptances:acceptance_detail', pk=delivery.acceptance.pk)
    
    if request.method == 'POST':
        form = AcceptanceForm(request.POST)
        
        if form.is_valid():
            with transaction.atomic():
                acceptance = form.save(commit=False)
                
                today = datetime.now()
                acceptance_number = f"AC-{today.strftime('%Y%m%d')}-{Acceptance.objects.filter(acceptance_number__startswith=f'AC-{today.strftime('%Y%m%d')}').count() + 1:04d}"
                acceptance.acceptance_number = acceptance_number
                acceptance.inspector = request.user
                acceptance.save()
                
                delivery = acceptance.delivery
                if acceptance.status == 'accepted':
                    delivery.status = 'accepted'
                    delivery.purchase_order.status = 'accepted'
                    delivery.purchase_order.save()
                elif acceptance.status == 'rejected':
                    delivery.status = 'rejected'
                delivery.save()
                
                messages.success(request, f'検収情報を登録しました。検収番号: {acceptance_number}')
                return redirect('acceptances:acceptance_detail', pk=acceptance.pk)
    else:
        initial = {}
        if delivery:
            initial['delivery'] = delivery
            initial['acceptance_date'] = datetime.now().date()
        
        form = AcceptanceForm(initial=initial)
        
        if delivery:
            form.fields['delivery'].queryset = Delivery.objects.filter(pk=delivery.pk)
        else:
            form.fields['delivery'].queryset = Delivery.objects.filter(
                status='delivered'
            ).exclude(acceptance__isnull=False)
    
    return render(request, 'acceptances/acceptance_form.html', {
        'form': form,
        'delivery': delivery
    })

@login_required
def acceptance_update(request, pk):
    if request.user.user_type == 'supplier':
        messages.error(request, '検収情報を編集する権限がありません。')
        return redirect('accounts:dashboard')
    
    acceptance = get_object_or_404(Acceptance, pk=pk)
    
    if acceptance.status != 'pending':
        messages.error(request, '検収中状態の情報のみ編集可能です。')
        return redirect('acceptances:acceptance_detail', pk=pk)
    
    if request.method == 'POST':
        form = AcceptanceForm(request.POST, instance=acceptance)
        
        if form.is_valid():
            with transaction.atomic():
                acceptance = form.save()
                
                delivery = acceptance.delivery
                if acceptance.status == 'accepted':
                    delivery.status = 'accepted'
                    delivery.purchase_order.status = 'accepted'
                    delivery.purchase_order.save()
                elif acceptance.status == 'rejected':
                    delivery.status = 'rejected'
                delivery.save()
                
                messages.success(request, '検収情報を更新しました。')
                return redirect('acceptances:acceptance_detail', pk=acceptance.pk)
    else:
        form = AcceptanceForm(instance=acceptance)
        form.fields['delivery'].queryset = Delivery.objects.filter(pk=acceptance.delivery.pk)
    
    return render(request, 'acceptances/acceptance_form.html', {
        'form': form,
        'acceptance': acceptance
    })
