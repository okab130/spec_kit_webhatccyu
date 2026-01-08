from django.urls import path
from . import views

app_name = 'acceptances'

urlpatterns = [
    path('', views.acceptance_list, name='acceptance_list'),
    path('<int:pk>/', views.acceptance_detail, name='acceptance_detail'),
    path('create/', views.acceptance_create, name='acceptance_create'),
    path('create/<int:delivery_id>/', views.acceptance_create, name='acceptance_create_from_delivery'),
    path('<int:pk>/update/', views.acceptance_update, name='acceptance_update'),
]
