from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q
from .models import Notification


@login_required
def notification_list(request):
    """通知一覧"""
    # 未読のみフィルター
    show_unread_only = request.GET.get('unread', 'false') == 'true'
    
    notifications = Notification.objects.filter(recipient=request.user)
    
    if show_unread_only:
        notifications = notifications.filter(is_read=False)
    
    # ページング（後で実装）
    notifications = notifications[:50]  # 最新50件
    
    context = {
        'notifications': notifications,
        'show_unread_only': show_unread_only,
        'unread_count': Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()
    }
    
    return render(request, 'notifications/notification_list.html', context)


@login_required
def notification_detail(request, pk):
    """通知詳細（既読にして詳細へ）"""
    notification = get_object_or_404(
        Notification,
        pk=pk,
        recipient=request.user
    )
    
    # 既読にする
    notification.mark_as_read()
    
    # リンクURLがある場合はリダイレクト
    if notification.link_url:
        return redirect(notification.link_url)
    
    # なければ通知一覧に戻る
    return redirect('notifications:notification_list')


@login_required
def mark_all_as_read(request):
    """すべて既読にする"""
    if request.method == 'POST':
        Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
    
    return redirect('notifications:notification_list')


@login_required
def unread_count(request):
    """未読件数取得（AJAX用）"""
    count = Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).count()
    
    return JsonResponse({'unread_count': count})


def create_notification(recipient, notification_type, title, message, link_url=None):
    """通知作成ヘルパー関数"""
    notification = Notification.objects.create(
        recipient=recipient,
        notification_type=notification_type,
        title=title,
        message=message,
        link_url=link_url
    )
    return notification


def create_bulk_notifications(recipients, notification_type, title, message, link_url=None):
    """複数ユーザーへの通知作成"""
    notifications = []
    for recipient in recipients:
        notifications.append(
            Notification(
                recipient=recipient,
                notification_type=notification_type,
                title=title,
                message=message,
                link_url=link_url
            )
        )
    
    Notification.objects.bulk_create(notifications)
    return notifications
