from django.urls import path
from . import views

app_name = 'suppliers'

urlpatterns = [
    path('register/', views.SupplierRegistrationView.as_view(), name='register'),
    path('register/complete/', views.registration_complete, name='registration_complete'),
    path('pending/', views.pending_list, name='pending_list'),
    path('approve/<int:pk>/', views.approve_detail, name='approve_detail'),
    path('approve/<int:pk>/approve/', views.approve_supplier, name='approve_supplier'),
    path('approve/<int:pk>/reject/', views.reject_supplier, name='reject_supplier'),
]
