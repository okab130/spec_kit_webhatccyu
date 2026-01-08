"""
カスタムテストランナー
"""
from django.test.runner import DiscoverRunner
from django.test.utils import setup_databases


class CustomTestRunner(DiscoverRunner):
    """webhaccyu_tスキーマを使用するカスタムテストランナー"""
    
    def setup_databases(self, **kwargs):
        """テストデータベースをセットアップし、スキーマを作成"""
        # 親クラスのsetup_databasesでテストDBを作成
        old_config = super().setup_databases(**kwargs)
        
        # テストDB作成後にスキーマを作成
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("CREATE SCHEMA IF NOT EXISTS webhaccyu_t;")
        
        return old_config


