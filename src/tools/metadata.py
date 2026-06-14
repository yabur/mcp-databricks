import json
from typing import Optional

from mcp.server.fastmcp import FastMCP

from src.config import settings
from src.db.client import DatabricksClient
from src.db.operations import DatabricksOperations
from src.models.metadata import TableMetadataResponse


def register_metadata_tools(mcp: FastMCP, db_client: DatabricksClient) -> None:
    ops = DatabricksOperations(db_client)

    @mcp.tool()
    def list_catalogs() -> str:
        """List all catalogs in the Databricks workspace."""
        catalogs = ops.list_catalogs()
        return json.dumps(catalogs, indent=2)

    @mcp.tool()
    def list_schemas(catalog: Optional[str] = None) -> str:
        """List all schemas in a given catalog."""
        catalog = catalog or settings.DEFAULT_CATALOG
        schemas = ops.list_schemas(catalog)
        return json.dumps({"catalog": catalog, "schemas": schemas}, indent=2)

    @mcp.tool()
    def list_tables(
        catalog: Optional[str] = None, schema: Optional[str] = None
    ) -> str:
        """List all tables in a given schema."""
        catalog = catalog or settings.DEFAULT_CATALOG
        schema = schema or settings.DEFAULT_SCHEMA
        tables = ops.list_tables(catalog, schema)
        return json.dumps(
            {"catalog": catalog, "schema": schema, "tables": tables},
            indent=2,
        )

    @mcp.tool()
    def get_table_metadata(catalog: str, schema: str, table: str) -> str:
        """Fetch column names, types, and comments for a Databricks table."""
        columns = ops.describe_table(catalog, schema, table)
        response = TableMetadataResponse(
            catalog=catalog,
            schema_name=schema,
            table_name=table,
            columns=columns,
        )
        return response.model_dump_json(indent=2)

    @mcp.tool()
    def read_table_data(
        catalog: str,
        schema: str,
        table: str,
        limit: int = 100,
    ) -> str:
        """Read sample rows from a table for agent inspection."""
        data = ops.read_table(catalog, schema, table, limit=limit)
        return json.dumps(
            {
                "catalog": catalog,
                "schema": schema,
                "table": table,
                "limit": limit,
                **data,
            },
            indent=2,
        )
