"""
カスタムPostgreSQLデータベースバックエンド
テストDB作成時にスキーマを自動作成
"""
from django.db.backends.postgresql import base
from django.db.backends.postgresql.creation import DatabaseCreation as PostgreSQLDatabaseCreation


class DatabaseCreation(PostgreSQLDatabaseCreation):
    """スキーマ作成機能を持つデータベース作成クラス"""
    
    def _execute_create_test_db(self, cursor, parameters, keepdb=False):
        """テストデータベースを作成し、webhaccyu_tスキーマも作成"""
        try:
            super()._execute_create_test_db(cursor, parameters, keepdb)
        except Exception as e:
            if "already exists" in str(e) and keepdb:
                pass
            else:
                raise
        
        # 新しいテストデータベースに接続してスキーマを作成
        test_db_name = self._get_test_db_name()
        with self.connection._nodb_cursor() as cursor:
            cursor.execute(f"SELECT 1 FROM pg_database WHERE datname='{test_db_name}'")
            if cursor.fetchone():
                # テストDBに接続を切り替え
                self.connection.close()
                self.connection.settings_dict["NAME"] = test_db_name
                self.connection.connect()
                
                # スキーマを作成
                with self.connection.cursor() as schema_cursor:
                    schema_cursor.execute("CREATE SCHEMA IF NOT EXISTS webhaccyu_t;")
                    self.connection.commit()


class DatabaseWrapper(base.DatabaseWrapper):
    """カスタムデータベース作成クラスを使用"""
    creation_class = DatabaseCreation

