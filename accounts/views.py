from django.shortcuts import render, redirect
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages

def logout_view(request):
    """ログアウト"""
    logout(request)
    messages.success(request, 'ログアウトしました。')
    return redirect('home')

def login_view(request):
    """ログイン"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'ようこそ、{user.email} さん')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'メールアドレスまたはパスワードが正しくありません。')
    
    return render(request, 'accounts/login.html')

@login_required
def profile_view(request):
    """プロフィール表示"""
    return render(request, 'accounts/profile.html')

@login_required
def settings_view(request):
    """設定画面"""
    return render(request, 'accounts/settings.html')
