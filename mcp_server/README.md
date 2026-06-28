# CEMEX Procurement — MCP Server

A [Model Context Protocol](https://modelcontextprotocol.io) server that exposes
the CEMEX Procurement Flask API as MCP tools. It is a **thin HTTP client** over
the existing REST API — it holds no database connection of its own, so all
validation, business rules and the Db2 connection pool stay in the Flask app.

```
MCP client (watsonx Orchestrate / Claude Desktop / web)
      │  MCP (Streamable HTTP at /mcp)
      ▼
  MCP server  ──HTTP──►  Flask API  ──pooled──►  Db2 SaaS
```

Generated from [`docs/MCP_Server_API_Specification.MD`](../docs/MCP_Server_API_Specification.MD).
Tools are named `<resource>_<operation>` (e.g. `purchase_request_convert_to_po`,
`material_get_by_code`, `inventory_low_stock`) — ~70 tools across 11 resources
plus `system_stats` / `system_health`.

## Layout

| File | Purpose |
|------|---------|
| `server.py` | FastMCP app: all tool definitions + transport selection |
| `models.py` | Pydantic input models (typed create/update payloads) |
| `requirements.txt` | `fastmcp`, `httpx`, `pydantic` |
| `Dockerfile` | amd64 image for Code Engine |

## Configuration (env)

| Var | Default | Notes |
|-----|---------|-------|
| `PROCUREMENT_API_BASE` | `http://localhost:8080` | Base URL of the Flask API |
| `MCP_TRANSPORT` | `http` | `http` (Streamable HTTP) or `stdio` |
| `PORT` | `8080` | HTTP bind port (Code Engine injects this) |
| `MCP_PATH` | `/mcp` | Path the MCP endpoint is served on |
| `PROCUREMENT_API_TOKEN` | — | Optional bearer token forwarded to the API |

## Run locally

Against your already-running Flask app on :8080:

```bash
cd mcp_server
pip install -r requirements.txt

# Streamable HTTP (what Code Engine runs) -> http://localhost:8080/mcp
PROCUREMENT_API_BASE=http://localhost:8080 python server.py

# …or stdio, for Claude Desktop / quick local testing
MCP_TRANSPORT=stdio PROCUREMENT_API_BASE=http://localhost:8080 python server.py
```

Inspect/try the tools with the MCP Inspector:

```bash
npx @modelcontextprotocol/inspector
# connect to http://localhost:8080/mcp (Streamable HTTP)
```

## Deploy to Code Engine

The MCP server runs as its **own** Code Engine app, pointed at the existing
procurement app. Give it the procurement app's URL via `PROCUREMENT_API_BASE`
(use the internal/private URL if both are in the same project):

```bash
cd mcp_server
IMAGE_URL="us.icr.io/cr-itz-8cosfjbo/cx-procurement-mcp:latest"

podman build --arch amd64 -t "$IMAGE_URL" .
podman push "$IMAGE_URL"

ibmcloud ce application create \
  --name cx-procurement-mcp \
  --image "$IMAGE_URL" \
  --registry-secret icr-secret \
  --port 8080 \
  --min-scale 1 --max-scale 3 \
  --env MCP_TRANSPORT=http \
  --env PROCUREMENT_API_BASE="https://cx-procurement-data.<your-region>.codeengine.appdomain.cloud"
```

Your MCP endpoint will be `https://cx-procurement-mcp.<region>.codeengine.appdomain.cloud/mcp`.

## Connect from a client

**Claude Desktop** (`claude_desktop_config.json`) — local stdio:

```json
{
  "mcpServers": {
    "cemex-procurement": {
      "command": "python",
      "args": ["/absolute/path/to/mcp_server/server.py"],
      "env": {
        "MCP_TRANSPORT": "stdio",
        "PROCUREMENT_API_BASE": "http://localhost:8080"
      }
    }
  }
}
```

**watsonx Orchestrate / remote clients** — point them at the deployed
Streamable-HTTP URL (`…/mcp`).

## Notes / next steps

- **Auth**: the API spec declares `authentication: none`. For a public Code
  Engine MCP endpoint, add a token: set `PROCUREMENT_API_TOKEN` here and verify
  it in the Flask app, and/or front the MCP route with an auth layer.
- **Schemas**: create/update tools use the Pydantic models in `models.py`, so
  clients get full JSON Schemas (enums, required fields, `maxLength`, nested
  line items). List/filter tools take typed query params directly.
- **Errors**: the Flask API's structured error body (`{"success": false,
  "error": ...}`) is surfaced back to the model on non-2xx responses.
