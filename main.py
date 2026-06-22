# src/main.py
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.server import get_app, cleanup
from src.middleware.sse_rewrite import SseEndpointRewriteMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handles safe startup and shutdown for the Databricks MCP server."""
    # 1. Startup: Force lazy-loading initialization of FastMCP & Databricks Client
    try:
        get_app()
    except Exception as e:
        raise RuntimeError(f"FastAPI lifespan failed to initialize MCP app: {e}")

    yield

    # 2. Shutdown: Clean up Databricks connections gracefully
    cleanup()

# Initialize FastAPI
app = FastAPI(
    title="Databricks MCP Gateway",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware for n8n Cloud cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Read server URL from environment variables (e.g., your ngrok URL)
SERVER_URL = os.getenv("MCP_SERVER_URL", "")

# Apply your custom rewrite middleware directly to FastAPI if SERVER_URL is provided
# if SERVER_URL:
#     app.add_middleware(SseEndpointRewriteMiddleware, server_url=SERVER_URL)

# Extract and mount the FastMCP ASGI application under /mcp
mcp_instance = get_app()

app.mount("/mcp", mcp_instance.http_app(transport=os.getenv("MCP_TRANSPORT", "sse")))

@app.get("/health")
async def health_check():
    """Simple verification route for ngrok / load balancers."""
    return {
        "status": "healthy",
        "service": "Databricks-Warehouse-Operator",
        "endpoints": {
            "sse": "/mcp/sse",
            "messages": "/mcp/messages"
        }
    }

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8767"))

    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=False,
        proxy_headers=True,
        forwarded_allow_ips="*"
    )