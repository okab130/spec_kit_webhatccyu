from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string
from django.core.mail import send_mail
from django.conf import settings
from .forms import SupplierRegistrationForm
from .models import Supplier

User = get_user_model()

def is_internal_user(user):
    """内部ユーザーかどうかをチェック"""
    return user.is_authenticated and user.user_type == 'internal'

class SupplierRegistrationView(CreateView):
    """サプライヤー登録ビュー"""
    model = Supplier
    form_class = SupplierRegistrationForm
    template_name = 'suppliers/registration.html'
    success_url = reverse_lazy('suppliers:registration_complete')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            '取引先登録申請を受け付けました。管理者の承認をお待ちください。承認後、パスワードをメールでお送りします。'
        )
        return response

def registration_complete(request):
    """登録完了ページ"""
    return render(request, 'suppliers/registration_complete.html')

@login_required
@user_passes_test(is_internal_user)
def pending_list(request):
    """承認待ちサプライヤー一覧"""
    pending_suppliers = User.objects.filter(
        user_type='supplier',
        is_active=False
    ).select_related('supplier').order_by('-date_joined')
    
    context = {
        'pending_suppliers': pending_suppliers,
        'suppliers': pending_suppliers,  # テンプレートとの互換性のため
    }
    return render(request, 'suppliers/pending_list.html', context)

@login_required
@user_passes_test(is_internal_user)
def approve_detail(request, pk):
    """サプライヤー承認詳細"""
    user = get_object_or_404(User, pk=pk, user_type='supplier')
    
    context = {
        'supplier_user': user,
        'supplier': user.supplier,  # テンプレートとの互換性のため
    }
    return render(request, 'suppliers/approve_detail.html', context)

@login_required
@user_passes_test(is_internal_user)
def approve_supplier(request, pk):
    """サプライヤー承認"""
    user = get_object_or_404(User, pk=pk, user_type='supplier')
    
    if request.method == 'POST':
        # ランダムパスワードを生成
        password = get_random_string(12)
        
        # パスワードを設定
        user.set_password(password)
        user.is_active = True
        user.save()
        
        # Supplierのステータスを更新
        if hasattr(user, 'supplier'):
            user.supplier.status = 'approved'
            user.supplier.approved_by = request.user
            user.supplier.save()
        
        # デバッグ用：パスワードをコンソールに出力
        print(f"=== サプライヤー承認 ===")
        print(f"メールアドレス: {user.email}")
        print(f"生成されたパスワード: {password}")
        print(f"is_active: {user.is_active}")
        print(f"has_usable_password: {user.has_usable_password()}")
        print("=" * 30)
        
        # パスワードをメールで送信
        try:
            subject = '【WEB発注システム】サプライヤー登録承認のお知らせ'
            message = f"""
{user.supplier.company_name} 様

この度は、WEB発注システムにご登録いただき、誠にありがとうございます。
サプライヤー登録が承認されましたので、お知らせいたします。

以下の認証情報でログインしてください。

ログインURL: {request.build_absolute_uri('/accounts/login/')}
メールアドレス: {user.email}
パスワード: {password}

※初回ログイン後、パスワードを変更してください。

ご不明な点がございましたら、お気軽にお問い合わせください。

--
WEB発注システム
"""
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
            messages.success(request, f'{user.email} を承認し、パスワードをメールで送信しました。')
        except Exception as e:
            messages.warning(request, f'{user.email} を承認しましたが、メール送信に失敗しました: {str(e)}')
        
        return redirect('suppliers:pending_list')
    
    return redirect('suppliers:approve_detail', pk=pk)

@login_required
@user_passes_test(is_internal_user)
def reject_supplier(request, pk):
    """サプライヤー却下"""
    user = get_object_or_404(User, pk=pk, user_type='supplier')
    
    if request.method == 'POST':
        email = user.email
        company_name = user.supplier.company_name if hasattr(user, 'supplier') else '御社'
        rejection_reason = request.POST.get('rejection_reason', '申請内容を確認した結果')
        
        # 却下通知メールを送信
        try:
            subject = '【WEB発注システム】サプライヤー登録申請について'
            message = f"""
{company_name} 様

この度は、WEB発注システムへのサプライヤー登録申請をいただき、誠にありがとうございます。

誠に申し訳ございませんが、今回の申請につきましては、
以下の理由により、承認を見送らせていただくこととなりました。

【理由】
{rejection_reason}

ご不明な点がございましたら、お気軽にお問い合わせください。

--
WEB発注システム
"""
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            messages.warning(request, f'{email} の申請を却下し、通知メールを送信しました。')
        except Exception as e:
            messages.warning(request, f'{email} の申請を却下しましたが、メール送信に失敗しました: {str(e)}')
        
        user.delete()
        return redirect('suppliers:pending_list')
    
    return redirect('suppliers:approve_detail', pk=pk)
