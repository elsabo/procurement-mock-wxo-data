# CEMEX Procurement MCP server - Dockerfile
# Pin amd64 to match IBM Cloud Code Engine (and your build host if Apple Silicon).
FROM --platform=linux/amd64 python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY models.py server.py ./

# Streamable-HTTP transport. Code Engine injects PORT; the MCP endpoint is /mcp.
ENV MCP_TRANSPORT=http
ENV PORT=8080
# Point this at the Flask API. On Code Engine, use the procurement app's URL.
ENV PROCUREMENT_API_BASE=http://localhost:8080

EXPOSE 8080

CMD ["python", "server.py"]
