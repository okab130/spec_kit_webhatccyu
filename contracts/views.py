from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Contract, ContractItem
from .forms import ContractForm, ContractItemFormSet
from quotations.models import Quotation


@login_required
def contract_list(request):
    """契約一覧"""
    if request.user.user_type == 'supplier':
        # サプライヤーは自社の契約のみ
        contracts = Contract.objects.filter(
            quotation__supplier__user=request.user
        )
    else:
        # 社内ユーザーは全契約
        contracts = Contract.objects.all()

    # 検索
    from django.db import models as db_models
    search_query = request.GET.get('q', '')
    if search_query:
        contracts = contracts.filter(
            db_models.Q(contract_number__icontains=search_query) |
            db_models.Q(quotation__supplier__company_name__icontains=search_query) |
            db_models.Q(terms__icontains=search_query)
        )
    
    # ステータスフィルター
    status = request.GET.get('status', '')
    if status:
        contracts = contracts.filter(status=status)
    
    # 日付範囲フィルター
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    if date_from:
        contracts = contracts.filter(contract_date__gte=date_from)
    if date_to:
        contracts = contracts.filter(contract_date__lte=date_to)
    
    contracts = contracts.order_by('-created_at')
    
    # ページネーション
    from django.core.paginator import Paginator
    paginator = Paginator(contracts, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'contracts': page_obj,
        'search_query': search_query,
        'status_filter': status,
        'date_from': date_from,
        'date_to': date_to,
        'status_choices': Contract.STATUS_CHOICES,
    }
    return render(request, 'contracts/contract_list.html', context)


@login_required
def contract_detail(request, pk):
    """契約詳細"""
    contract = get_object_or_404(Contract, pk=pk)
    
    # 権限チェック
    if request.user.user_type == 'supplier':
        if contract.quotation.supplier.user != request.user:
            messages.error(request, 'アクセス権限がありません。')
            return redirect('contracts:contract_list')
    
    context = {
        'contract': contract,
    }
    return render(request, 'contracts/contract_detail.html', context)


@login_required
def contract_create(request):
    """契約作成"""
    if request.user.user_type == 'supplier':
        messages.error(request, '契約作成は社内ユーザーのみ可能です。')
        return redirect('contracts:contract_list')
    
    quotation_id = request.GET.get('quotation')
    quotation = None
    
    if quotation_id:
        quotation = get_object_or_404(Quotation, pk=quotation_id, status='selected')
    
    if request.method == 'POST':
        form = ContractForm(request.POST, request.FILES)
        formset = ContractItemFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            contract = form.save(commit=False)
            
            # 契約番号生成
            today = timezone.now()
            date_str = today.strftime('%Y%m%d')
            latest = Contract.objects.filter(
                contract_number__startswith=f'CT-{date_str}'
            ).order_by('-contract_number').first()
            
            if latest:
                last_num = int(latest.contract_number.split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            
            contract.contract_number = f'CT-{date_str}-{new_num:04d}'
            contract.created_by = request.user
            contract.save()
            
            # 明細保存
            formset.instance = contract
            formset.save()
            
            messages.success(request, f'契約を作成しました。（契約番号: {contract.contract_number}）')
            return redirect('contracts:contract_detail', pk=contract.pk)
    else:
        initial_data = {}
        if quotation:
            # 見積から初期値をコピー
            initial_data = {
                'quotation': quotation,
                'contract_amount': quotation.total,
                'start_date': timezone.now().date(),
            }
        
        form = ContractForm(initial=initial_data)
        formset = ContractItemFormSet()
        
        # 見積明細から契約明細を生成
        if quotation:
            formset_data = []
            for item in quotation.items.all():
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
        'quotation': quotation,
    }
    return render(request, 'contracts/contract_form.html', context)


@login_required
def contract_submit(request, pk):
    """契約を承認待ちに変更"""
    if request.user.user_type == 'supplier':
        messages.error(request, '契約の提出は社内ユーザーのみ可能です。')
        return redirect('contracts:contract_list')
    
    contract = get_object_or_404(Contract, pk=pk)
    
    if contract.status != 'draft':
        messages.error(request, '下書き状態の契約のみ提出できます。')
        return redirect('contracts:contract_detail', pk=pk)
    
    if request.method == 'POST':
        contract.status = 'pending'
        contract.save()
        messages.success(request, '契約を承認待ちに変更しました。')
        return redirect('contracts:contract_detail', pk=pk)
    
    context = {
        'contract': contract,
    }
    return render(request, 'contracts/contract_submit_confirm.html', context)


@login_required
def contract_approve(request, pk):
    """契約を承認"""
    if request.user.user_type == 'supplier':
        messages.error(request, '契約の承認は社内ユーザーのみ可能です。')
        return redirect('contracts:contract_list')
    
    contract = get_object_or_404(Contract, pk=pk)
    
    if contract.status != 'pending':
        messages.error(request, '承認待ち状態の契約のみ承認できます。')
        return redirect('contracts:contract_detail', pk=pk)
    
    if request.method == 'POST':
        contract.status = 'approved'
        contract.save()
        messages.success(request, '契約を承認しました。')
        return redirect('contracts:contract_detail', pk=pk)
    
    context = {
        'contract': contract,
    }
    return render(request, 'contracts/contract_approve_confirm.html', context)


@login_required
def contract_activate(request, pk):
    """契約を有効化"""
    if request.user.user_type == 'supplier':
        messages.error(request, '契約の有効化は社内ユーザーのみ可能です。')
        return redirect('contracts:contract_list')
    
    contract = get_object_or_404(Contract, pk=pk)
    
    if contract.status != 'approved':
        messages.error(request, '承認済みの契約のみ有効化できます。')
        return redirect('contracts:contract_detail', pk=pk)
    
    if request.method == 'POST':
        contract.status = 'active'
        contract.save()
        messages.success(request, '契約を有効化しました。')
        return redirect('contracts:contract_detail', pk=pk)
    
    context = {
        'contract': contract,
    }
    return render(request, 'contracts/contract_activate_confirm.html', context)


@login_required
def contract_reject(request, pk):
    """契約を却下（下書きに戻す）"""
    if request.user.user_type == 'supplier':
        messages.error(request, '契約の却下は社内ユーザーのみ可能です。')
        return redirect('contracts:contract_list')
    
    contract = get_object_or_404(Contract, pk=pk)
    
    if contract.status not in ['pending', 'approved']:
        messages.error(request, '承認待ちまたは承認済みの契約のみ却下できます。')
        return redirect('contracts:contract_detail', pk=pk)
    
    if request.method == 'POST':
        reason = request.POST.get('reason', '')
        contract.status = 'draft'
        if reason:
            contract.notes = f"{contract.notes}\n\n[却下理由]\n{reason}" if contract.notes else f"[却下理由]\n{reason}"
        contract.save()
        messages.success(request, '契約を却下しました。')
        return redirect('contracts:contract_detail', pk=pk)
    
    context = {
        'contract': contract,
    }
    return render(request, 'contracts/contract_reject_confirm.html', context)
