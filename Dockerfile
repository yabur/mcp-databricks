FROM python:3.12-slim

# Prevent Python from buffering stdout/stderr (Crucial for Stdio MCP)
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
COPY src/ ./src/
# Copy your MCP script
COPY main.py .

RUN pip install --no-cache-dir -e .

ENV MCP_TRANSPORT=sse
ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=8767

EXPOSE 8767

CMD ["python", "main.py"]
