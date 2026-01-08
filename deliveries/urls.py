from django.urls import path
from . import views

app_name = 'deliveries'

urlpatterns = [
    path('', views.delivery_list, name='delivery_list'),
    path('<int:pk>/', views.delivery_detail, name='delivery_detail'),
    path('create/', views.delivery_create, name='delivery_create'),
    path('create/<int:po_id>/', views.delivery_create, name='delivery_create_from_po'),
    path('<int:pk>/update/', views.delivery_update, name='delivery_update'),
]
