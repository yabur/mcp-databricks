from mcp.server.fastmcp import FastMCP

from src.db.client import DatabricksClient
from src.db.operations import DatabricksOperations
from src.models.operations import AlterColumnRequest


def register_warehouse_tools(mcp: FastMCP, db_client: DatabricksClient) -> None:
    ops = DatabricksOperations(db_client)

    @mcp.tool()
    def alter_column(
        catalog: str,
        schema_name: str,
        table_name: str,
        column_name: str,
        action: str,
        new_type: str | None = None,
        new_name: str | None = None,
    ) -> str:
        """Modify a table column (ADD, DROP, or RENAME)."""
        request = AlterColumnRequest(
            catalog=catalog,
            schema_name=schema_name,
            table_name=table_name,
            column_name=column_name,
            action=action,
            new_type=new_type,
            new_name=new_name,
        )
        ops.alter_column(request)
        table = f"{request.catalog}.{request.schema_name}.{request.table_name}"
        return (
            f"Successfully executed {request.action.upper()} on "
            f"{table}.{request.column_name}"
        )
