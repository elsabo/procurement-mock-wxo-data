#!/bin/bash
# CEMEX Procurement MCP Server - Local Container Test
#
# Builds and runs the MCP server in podman, pointed at the LOCAL Flask API
# (which in turn talks to the local DB2 server container). Mirrors the API
# project's test-container.sh.
#
#   MCP container --HTTP--> local Flask API --> local DB2 server container
#
# Prereq: the Flask API must be running on the host (e.g. `python run.py`, or its
# own container publishing the API port) and configured for the local DB2 server.

set -e

# 1) MCP container config
if [ -f .env.container ]; then
    source .env.container
else
    echo "Error: mcp_server/.env.container not found"
    exit 1
fi

# 2) Derive the Flask API base from the API project's container config.
#    "Pick the values from the .env.container file for the API project": read the
#    API's published PORT and reach it via host.containers.internal (the host).
API_PORT=8080
if [ -f ../.env.container ]; then
    _p=$(grep -E '^PORT=' ../.env.container | tail -1 | cut -d= -f2 | tr -d '[:space:]')
    [ -n "$_p" ] && API_PORT="$_p"
fi
PROCUREMENT_API_BASE="${PROCUREMENT_API_BASE:-http://host.containers.internal:${API_PORT}}"

# Colors
GREEN='\033[0;32m'; BLUE='\033[0;34m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'

# Config
CONTAINER_NAME="cemex-procurement-mcp"
IMAGE_NAME="cemex-procurement-mcp:latest"
MCP_HOST_PORT=${MCP_HOST_PORT:-8765}
PORT=${PORT:-8080}
MCP_PATH=${MCP_PATH:-/mcp}

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}CEMEX Procurement MCP - Container Test${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "API base (from inside container): ${YELLOW}${PROCUREMENT_API_BASE}${NC}"
echo -e "MCP endpoint (on host):           ${YELLOW}http://localhost:${MCP_HOST_PORT}${MCP_PATH}${NC}"
echo ""

# Step 1: Build
echo -e "${BLUE}Step 1: Building container image...${NC}"
podman build --arch amd64 -t "$IMAGE_NAME" .
echo -e "${GREEN}✓ Image built${NC}"

# Step 2: Cleanup
echo -e "${BLUE}Step 2: Removing any existing container...${NC}"
podman rm -f "$CONTAINER_NAME" 2>/dev/null || true
echo -e "${GREEN}✓ Cleanup complete${NC}"

# Step 3: Run
echo -e "${BLUE}Step 3: Starting container...${NC}"
podman run -d \
    --name "$CONTAINER_NAME" \
    -p "${MCP_HOST_PORT}:${PORT}" \
    -e MCP_TRANSPORT="${MCP_TRANSPORT:-http}" \
    -e MCP_PATH="${MCP_PATH}" \
    -e PORT="${PORT}" \
    -e PROCUREMENT_API_BASE="${PROCUREMENT_API_BASE}" \
    ${PROCUREMENT_API_TOKEN:+-e PROCUREMENT_API_TOKEN="${PROCUREMENT_API_TOKEN}"} \
    "$IMAGE_NAME"
echo -e "${GREEN}✓ Container started${NC}"

# Step 4: Wait / confirm running
echo -e "${BLUE}Step 4: Waiting for startup...${NC}"
sleep 3
if ! podman ps | grep -q "$CONTAINER_NAME"; then
    echo -e "${RED}✗ Container failed to start${NC}"
    podman logs "$CONTAINER_NAME"
    exit 1
fi
echo -e "${GREEN}✓ Container is running${NC}"

# Step 5: MCP handshake
echo -e "${BLUE}Step 5: Testing MCP endpoint (initialize)...${NC}"
RESP=$(curl -s -X POST "http://localhost:${MCP_HOST_PORT}${MCP_PATH}" \
    -H 'Content-Type: application/json' \
    -H 'Accept: application/json, text/event-stream' \
    -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"test-container","version":"0"}}}')
if echo "$RESP" | grep -q '"jsonrpc"'; then
    echo -e "${GREEN}✓ MCP server responding${NC}"
else
    echo -e "${RED}✗ No valid MCP response${NC}"
    echo "$RESP"
    echo -e "${YELLOW}Container logs:${NC}"
    podman logs --tail 20 "$CONTAINER_NAME"
    exit 1
fi

echo ""
echo -e "${GREEN}MCP server is up at http://localhost:${MCP_HOST_PORT}${MCP_PATH}${NC}"
echo -e "${YELLOW}Logs:${NC} podman logs -f ${CONTAINER_NAME}"
echo -e "${YELLOW}Stop:${NC} podman rm -f ${CONTAINER_NAME}"
