from django.urls import path
from . import views

app_name = 'contracts'

urlpatterns = [
    path('', views.contract_list, name='contract_list'),
    path('<int:pk>/', views.contract_detail, name='contract_detail'),
    path('create/', views.contract_create, name='contract_create'),
    path('<int:pk>/submit/', views.contract_submit, name='contract_submit'),
    path('<int:pk>/approve/', views.contract_approve, name='contract_approve'),
    path('<int:pk>/activate/', views.contract_activate, name='contract_activate'),
    path('<int:pk>/reject/', views.contract_reject, name='contract_reject'),
]
