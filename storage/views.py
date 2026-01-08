from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
from .models import Folder, File
from .forms import FolderForm, FileUploadForm
import mimetypes

@login_required
def storage_home(request):
    """ストレージホーム"""
    if not hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーアカウントでログインしてください。')
        return redirect('home')
    
    supplier = request.user.supplier
    root_folders = Folder.objects.filter(supplier=supplier, parent=None)
    
    context = {
        'supplier': supplier,
        'folders': root_folders,
    }
    return render(request, 'storage/home.html', context)

@login_required
def folder_detail(request, folder_id):
    """フォルダ詳細"""
    if not hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーアカウントでログインしてください。')
        return redirect('home')
    
    folder = get_object_or_404(Folder, id=folder_id, supplier=request.user.supplier)
    subfolders = folder.subfolders.all()
    files = folder.files.all()
    
    context = {
        'folder': folder,
        'subfolders': subfolders,
        'files': files,
    }
    return render(request, 'storage/folder_detail.html', context)

@login_required
def create_folder(request, parent_id=None):
    """フォルダ作成"""
    if not hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーアカウントでログインしてください。')
        return redirect('home')
    
    parent_folder = None
    if parent_id:
        parent_folder = get_object_or_404(Folder, id=parent_id, supplier=request.user.supplier)
    
    if request.method == 'POST':
        form = FolderForm(request.POST)
        if form.is_valid():
            folder = form.save(commit=False)
            folder.supplier = request.user.supplier
            folder.parent = parent_folder
            folder.created_by = request.user
            folder.save()
            messages.success(request, f'フォルダ「{folder.name}」を作成しました。')
            
            if parent_folder:
                return redirect('storage:folder_detail', folder_id=parent_folder.id)
            return redirect('storage:home')
    else:
        form = FolderForm()
    
    context = {
        'form': form,
        'parent_folder': parent_folder,
    }
    return render(request, 'storage/create_folder.html', context)

@login_required
def upload_file(request, folder_id):
    """ファイルアップロード"""
    if not hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーアカウントでログインしてください。')
        return redirect('home')
    
    folder = get_object_or_404(Folder, id=folder_id, supplier=request.user.supplier)
    
    if request.method == 'POST':
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file_obj = form.save(commit=False)
            file_obj.folder = folder
            file_obj.uploaded_by = request.user
            
            # ファイル名が入力されていない場合はアップロードファイル名を使用
            if not file_obj.name and file_obj.file:
                file_obj.name = file_obj.file.name
            
            # MIMEタイプを設定
            if file_obj.file:
                mime_type, _ = mimetypes.guess_type(file_obj.file.name)
                if mime_type:
                    file_obj.mime_type = mime_type
            
            file_obj.save()
            messages.success(request, f'ファイル「{file_obj.name}」をアップロードしました。')
            return redirect('storage:folder_detail', folder_id=folder.id)
    else:
        form = FileUploadForm()
    
    context = {
        'form': form,
        'folder': folder,
    }
    return render(request, 'storage/upload_file.html', context)

@login_required
def download_file(request, file_id):
    """ファイルダウンロード"""
    if not hasattr(request.user, 'supplier'):
        raise Http404
    
    file_obj = get_object_or_404(File, id=file_id, folder__supplier=request.user.supplier)
    
    try:
        response = FileResponse(file_obj.file.open('rb'))
        response['Content-Type'] = file_obj.mime_type or 'application/octet-stream'
        response['Content-Disposition'] = f'attachment; filename="{file_obj.name}"'
        return response
    except Exception:
        raise Http404

@login_required
def delete_folder(request, folder_id):
    """フォルダ削除"""
    if not hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーアカウントでログインしてください。')
        return redirect('home')
    
    folder = get_object_or_404(Folder, id=folder_id, supplier=request.user.supplier)
    parent = folder.parent
    
    if request.method == 'POST':
        folder_name = folder.name
        folder.delete()
        messages.success(request, f'フォルダ「{folder_name}」を削除しました。')
        
        if parent:
            return redirect('storage:folder_detail', folder_id=parent.id)
        return redirect('storage:home')
    
    context = {
        'folder': folder,
    }
    return render(request, 'storage/delete_folder.html', context)

@login_required
def delete_file(request, file_id):
    """ファイル削除"""
    if not hasattr(request.user, 'supplier'):
        messages.error(request, 'サプライヤーアカウントでログインしてください。')
        return redirect('home')
    
    file_obj = get_object_or_404(File, id=file_id, folder__supplier=request.user.supplier)
    folder = file_obj.folder
    
    if request.method == 'POST':
        file_name = file_obj.name
        file_obj.file.delete()  # 実ファイルも削除
        file_obj.delete()
        messages.success(request, f'ファイル「{file_name}」を削除しました。')
        return redirect('storage:folder_detail', folder_id=folder.id)
    
    context = {
        'file': file_obj,
    }
    return render(request, 'storage/delete_file.html', context)
