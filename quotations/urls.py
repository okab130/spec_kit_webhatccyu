from django.urls import path
from . import views

app_name = 'quotations'

urlpatterns = [
    # 社内ユーザー向け
    path('requests/', views.quotation_request_list, name='request_list'),
    path('requests/create/', views.quotation_request_create, name='request_create'),
    path('requests/<int:pk>/', views.quotation_request_detail, name='request_detail'),
    path('requests/<int:request_pk>/compare/', views.quotation_compare, name='quotation_compare'),
    
    # サプライヤー向け
    path('supplier/requests/', views.supplier_request_list, name='supplier_request_list'),
    path('supplier/requests/<int:request_pk>/respond/', views.quotation_respond, name='quotation_respond'),
    path('supplier/my-quotations/', views.my_quotations, name='my_quotations'),
    
    # 共通
    path('quotations/<int:pk>/', views.quotation_detail, name='quotation_detail'),
    path('quotations/<int:pk>/api/', views.quotation_detail_api, name='quotation_detail_api'),
    path('quotations/<int:pk>/select/', views.quotation_select, name='quotation_select'),
]
