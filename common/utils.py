"""
共通ユーティリティ関数
"""
import secrets
import string


def generate_random_password(length=12):
    """
    ランダムパスワードを生成する
    
    Args:
        length (int): パスワードの長さ（デフォルト: 12）
    
    Returns:
        str: 生成されたランダムパスワード
    """
    alphabet = string.ascii_letters + string.digits + '!@#$%^&*'
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password


def format_file_size(size_bytes):
    """
    ファイルサイズを人間が読みやすい形式に変換
    
    Args:
        size_bytes (int): バイト単位のファイルサイズ
    
    Returns:
        str: フォーマットされたファイルサイズ
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"
