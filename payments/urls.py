from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/create/', views.invoice_create, name='invoice_create'),
    path('invoices/<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('payments/', views.payment_list, name='payment_list'),
    path('payments/pending/', views.payment_pending_list, name='payment_pending_list'),
    path('payments/<int:pk>/', views.payment_detail, name='payment_detail'),
    path('payments/create/<int:invoice_id>/', views.payment_create, name='payment_create'),
]
