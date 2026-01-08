from django.urls import path
from . import views

app_name = 'storage'

urlpatterns = [
    path('', views.storage_home, name='home'),
    path('folder/<int:folder_id>/', views.folder_detail, name='folder_detail'),
    path('folder/create/', views.create_folder, name='create_folder'),
    path('folder/<int:parent_id>/create/', views.create_folder, name='create_subfolder'),
    path('folder/<int:folder_id>/upload/', views.upload_file, name='upload_file'),
    path('folder/<int:folder_id>/delete/', views.delete_folder, name='delete_folder'),
    path('file/<int:file_id>/download/', views.download_file, name='download_file'),
    path('file/<int:file_id>/delete/', views.delete_file, name='delete_file'),
]
