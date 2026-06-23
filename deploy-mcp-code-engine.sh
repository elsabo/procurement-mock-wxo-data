#!/bin/bash
# CEMEX Procurement MCP Server - Code Engine Deployment Script
#
# Deploys the MCP server (mcp_server/) as its own Code Engine app, pointed at
# the already-deployed Flask API via PROCUREMENT_API_BASE. Mirrors the
# conventions in deploy-code-engine.sh.

set -e

# Load shared config (CR_API_KEY, etc.) from the same file the API deploy uses.
if [ -f .env.production ]; then
    source .env.production
    echo "Loaded configuration from .env.production"
else
    echo "Warning: .env.production not found, continuing with defaults"
fi

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'

# Configuration
PROJECT_NAME="cx-procurement-demo"
REGISTRY_NAMESPACE="cr-itz-8cosfjbo"
API_APP_NAME="cx-procurement-data"        # the Flask API app
APP_NAME="cx-procurement-mcp"             # this MCP server app
IMAGE_NAME="cx-procurement-mcp"
BUILD_CONTEXT="mcp_server"                # Dockerfile lives in mcp_server/
REGISTRY_SECRET="icr-secret"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}CEMEX Procurement MCP - Code Engine Deploy${NC}"
echo -e "${GREEN}========================================${NC}"

# --- Preconditions --------------------------------------------------------
command -v ibmcloud >/dev/null || { echo -e "${RED}IBM Cloud CLI not installed${NC}"; exit 1; }
if ! ibmcloud resource groups &>/dev/null; then
    echo -e "${YELLOW}Not logged in. Run: ibmcloud login --sso${NC}"; exit 1
fi
ibmcloud ce project select --name "$PROJECT_NAME"

# --- Wire up PROCUREMENT_API_BASE via the PRIVATE in-cluster endpoint ------
# The API and MCP run as separate apps in the same Code Engine project, so the
# MCP server reaches the API over the project-internal DNS
# (http://<app>.<project-subdomain>.svc.cluster.local). This keeps traffic
# inside the project instead of going out over the public internet.
PROJECT_SUBDOMAIN="${PROJECT_SUBDOMAIN:-2bdirzw58lto}"
API_URL="${PROCUREMENT_API_BASE:-http://${API_APP_NAME}.${PROJECT_SUBDOMAIN}.svc.cluster.local}"
echo -e "${GREEN}PROCUREMENT_API_BASE = $API_URL${NC}  ${YELLOW}(private in-cluster endpoint)${NC}"

# --- Build & push the image (amd64 for Code Engine) -----------------------
IMAGE_URL="us.icr.io/$REGISTRY_NAMESPACE/$IMAGE_NAME:latest"
echo -e "${YELLOW}Logging in to IBM Container Registry...${NC}"
ibmcloud cr login --client podman
podman login us.icr.io -u iamapikey -p "$CR_API_KEY"

echo -e "${YELLOW}Building $IMAGE_URL (amd64) from ./$BUILD_CONTEXT ...${NC}"
podman build --arch amd64 -t "$IMAGE_URL" "$BUILD_CONTEXT"
echo -e "${YELLOW}Pushing image...${NC}"
podman push "$IMAGE_URL"

# --- Create or update the Code Engine app ---------------------------------
COMMON_ENV=(
    --env MCP_TRANSPORT=http
    --env MCP_PATH=/mcp
    --env PROCUREMENT_API_BASE="$API_URL"
)
# If you set an API token, forward it so the MCP server authenticates to the API.
[ -n "$PROCUREMENT_API_TOKEN" ] && COMMON_ENV+=(--env PROCUREMENT_API_TOKEN="$PROCUREMENT_API_TOKEN")

if ibmcloud ce application get --name "$APP_NAME" &>/dev/null; then
    echo -e "${YELLOW}Updating existing app '$APP_NAME'...${NC}"
    ibmcloud ce application update \
        --name "$APP_NAME" \
        --image "$IMAGE_URL" \
        --registry-secret "$REGISTRY_SECRET" \
        "${COMMON_ENV[@]}"
else
    echo -e "${YELLOW}Creating app '$APP_NAME'...${NC}"
    ibmcloud ce application create \
        --name "$APP_NAME" \
        --image "$IMAGE_URL" \
        --registry-secret "$REGISTRY_SECRET" \
        --port 8080 \
        --min-scale 1 --max-scale 3 \
        --cpu 1 --memory 2G \
        "${COMMON_ENV[@]}"
fi

# --- Report ---------------------------------------------------------------
MCP_URL=$(ibmcloud ce application get --name "$APP_NAME" --output url)
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}MCP server deployed${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "MCP endpoint: ${GREEN}${MCP_URL}/mcp${NC}"
echo ""
echo -e "${YELLOW}Logs:${NC}   ibmcloud ce application logs --name $APP_NAME --follow"
echo -e "${YELLOW}Status:${NC} ibmcloud ce application get  --name $APP_NAME"
