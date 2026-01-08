from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.generic import CreateView
from django.urls import reverse_lazy
from .forms import SupplierRegistrationForm
from .models import Supplier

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
