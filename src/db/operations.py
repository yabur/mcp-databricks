import re
from typing import Any

from src.db.client import DatabricksClient
from src.models.metadata import ColumnMetadata
from src.models.operations import AlterColumnRequest

_IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9_]+$")
_MAX_READ_LIMIT = 1000


class DatabricksOperations:
    def __init__(self, client: DatabricksClient):
        self._client = client

    def _validate_identifier(self, name: str, label: str) -> str:
        if not _IDENTIFIER_RE.match(name):
            raise ValueError(f"Invalid {label}: {name!r}")
        return name

    def _qualify(
        self, catalog: str, schema: str, table: str | None = None
    ) -> str:
        catalog = self._validate_identifier(catalog, "catalog")
        schema = self._validate_identifier(schema, "schema")
        parts = [f"`{catalog}`", f"`{schema}`"]
        if table is not None:
            table = self._validate_identifier(table, "table")
            parts.append(f"`{table}`")
        return ".".join(parts)

    def _fetch_first_column(self, query: str) -> list[str]:
        rows, _ = self._client.execute_query(query)
        if not rows:
            return []
        return [row[0] for row in rows]

    def list_catalogs(self) -> list[str]:
        return self._fetch_first_column("SHOW CATALOGS")

    def list_schemas(self, catalog: str) -> list[str]:
        catalog = self._validate_identifier(catalog, "catalog")
        return self._fetch_first_column(f"SHOW SCHEMAS IN `{catalog}`")

    def list_tables(self, catalog: str, schema: str) -> list[str]:
        return self._fetch_first_column(
            f"SHOW TABLES IN {self._qualify(catalog, schema)}"
        )

    def describe_table(
        self, catalog: str, schema: str, table: str
    ) -> list[ColumnMetadata]:
        query = f"DESCRIBE TABLE {self._qualify(catalog, schema, table)}"
        rows, _ = self._client.execute_query(query)

        columns: list[ColumnMetadata] = []
        for row in rows:
            col_name = row[0]
            if col_name and not str(col_name).startswith("#"):
                columns.append(
                    ColumnMetadata(
                        name=col_name,
                        type=row[1],
                        comment=row[2] if len(row) > 2 else None,
                    )
                )
        return columns

    def read_table(
        self, catalog: str, schema: str, table: str, limit: int = 100
    ) -> dict[str, Any]:
        limit = min(max(1, limit), _MAX_READ_LIMIT)
        query = (
            f"SELECT * FROM {self._qualify(catalog, schema, table)} LIMIT {limit}"
        )
        rows, description = self._client.execute_query(query)
        columns = [col[0] for col in description] if description else []
        serializable_rows = [
            [self._serialize_value(value) for value in row] for row in (rows or [])
        ]
        return {"columns": columns, "rows": serializable_rows}

    def alter_column(self, request: AlterColumnRequest) -> None:
        table = self._qualify(
            request.catalog, request.schema_name, request.table_name
        )
        column = self._validate_identifier(request.column_name, "column_name")
        action = request.action.upper()

        if action == "ADD":
            if not request.new_type:
                raise ValueError("new_type is required for ADD action")
            sql = f"ALTER TABLE {table} ADD COLUMNS (`{column}` {request.new_type})"
        elif action == "DROP":
            sql = f"ALTER TABLE {table} DROP COLUMN `{column}`"
        elif action == "RENAME":
            if not request.new_name:
                raise ValueError("new_name is required for RENAME action")
            new_name = self._validate_identifier(request.new_name, "new_name")
            sql = (
                f"ALTER TABLE {table} RENAME COLUMN `{column}` TO `{new_name}`"
            )
        else:
            raise ValueError(
                f"Unsupported action: {request.action!r}. Use ADD, DROP, or RENAME."
            )

        self.execute_ddl(sql)

    def execute_ddl(self, sql: str) -> None:
        self._client.execute_query(sql)

    @staticmethod
    def _serialize_value(value: Any) -> Any:
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        return str(value)
