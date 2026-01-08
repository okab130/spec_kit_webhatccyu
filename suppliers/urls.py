from django.urls import path
from . import views

app_name = 'suppliers'

urlpatterns = [
    path('register/', views.SupplierRegistrationView.as_view(), name='register'),
    path('register/complete/', views.registration_complete, name='registration_complete'),
]
