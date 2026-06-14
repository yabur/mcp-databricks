# src/db/client.py
from databricks import sql
from src.config import settings

class DatabricksClient:
    def __init__(self):
        self.host = settings.DATABRICKS_HOST
        self.http_path = settings.DATABRICKS_HTTP_PATH
        self.access_token = settings.DATABRICKS_TOKEN.get_secret_value()
        self._connection_pool = []

    def get_connection(self):
        return sql.connect(
            server_hostname=self.host,
            http_path=self.http_path,
            access_token=self.access_token,
        )

    def execute_query(self, query: str, params: dict = None):
        # In production, use a connection pooler or context manager
        with sql.connect(server_hostname=self.host,
                         http_path=self.http_path,
                         access_token=self.access_token) as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                if cursor.description: # If it returns rows
                    return cursor.fetchall(), cursor.description
                return None, None

    def close(self):
        """Close all connections and cleanup resources."""
        for conn in self._connection_pool:
            try:
                conn.close()
            except Exception:
                pass
        self._connection_pool.clear()