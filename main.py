import sys
import json
from src.server import get_app

if __name__ == "__main__":
    try:
        app = get_app()
        app.run(transport="stdio")
    except Exception as e:
        error_msg = {
            "error": str(e),
            "type": type(e).__name__,
            "traceback": str(e)
        }
        sys.stderr.write(json.dumps(error_msg) + "\n")
        sys.stderr.flush()
        raise
