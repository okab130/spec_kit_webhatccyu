"""
テストデータベース作成時にスキーマを作成
"""
from django.db.backends.postgresql.creation import DatabaseCreation as PostgreSQLDatabaseCreation


class TestDatabaseCreation(PostgreSQLDatabaseCreation):
    """webhaccyu_tスキーマを自動作成するデータベース作成クラス"""
    
    def _execute_create_test_db(self, cursor, parameters, keepdb=False):
        """テストデータベースを作成し、スキーマも作成"""
        super()._execute_create_test_db(cursor, parameters, keepdb)
        
        # テストデータベースにスキーマを作成
        test_db_name = parameters['dbname']
        cursor.execute(f"\\c {test_db_name}")
        cursor.execute("CREATE SCHEMA IF NOT EXISTS webhaccyu_t;")
