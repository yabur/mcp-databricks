FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
COPY src/ ./src/
# Copy your MCP script
COPY main.py .

RUN pip install --no-cache-dir -e .


# Expose any necessary ports (if running over SSE/HTTP instead of Stdio)
# EXPOSE 8000
EXPOSE 8767

CMD ["python", "-m", "main"]
