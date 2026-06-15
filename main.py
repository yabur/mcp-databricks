import os
import re
import sys
import json
import uvicorn
from src.server import get_app


class SseEndpointRewriteMiddleware:
    """Rewrites the SSE endpoint event to an absolute URL (required for n8n Cloud / ngrok).

    FastMCP sends a relative path:  data: /messages/?session_id=xxx
    This middleware rewrites it to: data: https://your-ngrok-url/messages/?session_id=xxx

    Set MCP_SERVER_URL to your public URL to activate.
    """

    def __init__(self, app, server_url: str):
        self.app = app
        self.server_url = server_url.rstrip("/")

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not scope.get("path", "").endswith("/sse"):
            await self.app(scope, receive, send)
            return

        server_url = self.server_url
        replaced = False
        buf = b""

        async def patched_send(message):
            nonlocal replaced, buf
            if message["type"] != "http.response.body" or replaced:
                await send(message)
                return
            buf += message.get("body", b"")
            if b"event: endpoint" in buf:
                text = re.sub(
                    r"(data: )(/\S*)",
                    lambda m: m.group(1) + server_url + m.group(2),
                    buf.decode("utf-8", errors="replace"),
                    count=1,
                )
                replaced = True
                buf = b""
                await send({**message, "body": text.encode("utf-8")})
            elif not message.get("more_body", False):
                await send({**message, "body": buf})

        await self.app(scope, receive, patched_send)


if __name__ == "__main__":
    try:
        mcp = get_app()
        transport = os.getenv("MCP_TRANSPORT", "sse")
        host = os.getenv("MCP_HOST", "0.0.0.0")
        port = int(os.getenv("MCP_PORT", "8767"))
        server_url = os.getenv("MCP_SERVER_URL", "")

        if transport == "sse":
            app = mcp.http_app(transport="sse")
            if server_url:
                app = SseEndpointRewriteMiddleware(app, server_url)
            uvicorn.run(app, host=host, port=port, proxy_headers=True, forwarded_allow_ips="*")
        else:
            mcp.run(transport=transport)

    except Exception as e:
        sys.stderr.write(json.dumps({"error": str(e), "type": type(e).__name__}) + "\n")
        sys.stderr.flush()
        raise
