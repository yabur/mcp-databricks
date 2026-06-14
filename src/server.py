# src/server.py
import sys
import atexit
from mcp.server.fastmcp import FastMCP
from src.db.client import DatabricksClient
from src.tools.metadata import register_metadata_tools
from src.tools.warehouse import register_warehouse_tools

_db_client = None

def create_app() -> FastMCP:
    global _db_client

    mcp = FastMCP("Databricks-Warehouse-Operator")

    try:
        # Initialize Databricks connection client
        _db_client = DatabricksClient()
    except Exception as e:
        import json
        error_msg = {
            "error": f"Failed to initialize Databricks client: {str(e)}",
            "type": type(e).__name__
        }
        sys.stderr.write(json.dumps(error_msg) + "\n")
        sys.stderr.flush()
        raise

    # Register grouped tools
    register_metadata_tools(mcp, _db_client)
    register_warehouse_tools(mcp, _db_client)

    return mcp

def cleanup():
    """Cleanup function to ensure graceful shutdown."""
    global _db_client
    if _db_client is not None:
        try:
            # Attempt to close any connections
            if hasattr(_db_client, 'close'):
                _db_client.close()
        except Exception:
            pass

# Register cleanup to run at exit
atexit.register(cleanup)

# Only create mcp_app at module level when imported, will be recreated in main
mcp_app = None

def get_app() -> FastMCP:
    """Lazily create and return the MCP app."""
    global mcp_app
    if mcp_app is None:
        mcp_app = create_app()
    return mcp_app

if __name__ == "__main__":
    # Run server via Stdio (default for most LLM clients like Claude Desktop)
    app = get_app()
    app.run(transport="stdio")