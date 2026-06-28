#!/bin/bash
# CEMEX Procurement MCP Server - Code Engine Deployment Script
#
# Run from the mcp_server/ folder. Builds THIS folder as its own image and
# deploys it as a separate Code Engine app (cx-procurement-mcp), pointed at the
# already-deployed Flask API over the project-private in-cluster endpoint.
#
# The API has its own build/deploy (../deploy-code-engine.sh); this one only
# touches the MCP server.

set -e

# Load MCP deploy config (CR_API_KEY, PROJECT_SUBDOMAIN, optional overrides).
if [ -f .env.production ]; then
    source .env.production
    echo "Loaded configuration from mcp_server/.env.production"
else
    echo "Warning: mcp_server/.env.production not found, continuing with defaults"
fi

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'

# Configuration
PROJECT_NAME="cx-procurement-demo"
REGISTRY_NAMESPACE="cr-itz-8cosfjbo"
API_APP_NAME="cx-procurement-data"        # the Flask API app (deployed separately)
APP_NAME="cx-procurement-mcp"             # this MCP server app
IMAGE_NAME="cx-procurement-mcp"
BUILD_CONTEXT="."                         # Dockerfile lives here in mcp_server/
REGISTRY_SECRET="icr-secret"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}CEMEX Procurement MCP - Code Engine Deploy${NC}"
echo -e "${GREEN}========================================${NC}"

# --- Preconditions --------------------------------------------------------
command -v ibmcloud >/dev/null || { echo -e "${RED}IBM Cloud CLI not installed${NC}"; exit 1; }
if ! ibmcloud resource groups &>/dev/null; then
    echo -e "${YELLOW}Not logged in. Run: ibmcloud login --sso${NC}";
    if ! ibmcloud login --sso; then
        echo -e "${RED}Login failed. Please try again.${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ Login successful${NC}"
    echo ""
fi

# Select resource group
echo ""
echo -e "${YELLOW}Available resource groups:${NC}"
ibmcloud resource groups

echo ""
read -p "Enter your resource group name (or press Enter for 'default'): " RESOURCE_GROUP
RESOURCE_GROUP=${RESOURCE_GROUP:-default}

if ! ibmcloud target -g "$RESOURCE_GROUP"; then
    echo -e "${RED}Error: Failed to target resource group '$RESOURCE_GROUP'${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Targeted resource group: $RESOURCE_GROUP${NC}"

# Check if project exists, create if not
echo ""
echo -e "${YELLOW}Checking Code Engine project...${NC}"
if ibmcloud ce project get --name "$PROJECT_NAME" &> /dev/null; then
    echo -e "${GREEN}Project '$PROJECT_NAME' exists${NC}"
    ibmcloud ce project select --name "$PROJECT_NAME"
else
    echo -e "${YELLOW}Creating project '$PROJECT_NAME'...${NC}"
    ibmcloud ce project create --name "$PROJECT_NAME"
    ibmcloud ce project select --name "$PROJECT_NAME"
fi

# reomved by S -- ibmcloud ce project select --name "$PROJECT_NAME"

# --- Wire up PROCUREMENT_API_BASE via the PRIVATE in-cluster endpoint ------
# API and MCP run as separate apps in the same project, so the MCP server reaches
# the API over project-internal DNS. Traffic never leaves the project.
PROJECT_SUBDOMAIN="${PROJECT_SUBDOMAIN:-2bdirzw58lto}"
API_URL="${PROCUREMENT_API_BASE:-http://${API_APP_NAME}.${PROJECT_SUBDOMAIN}.svc.cluster.local}"
echo -e "${GREEN}PROCUREMENT_API_BASE = $API_URL${NC}  ${YELLOW}(private in-cluster endpoint)${NC}"

# --- Build & push the image (amd64 for Code Engine) -----------------------
IMAGE_URL="us.icr.io/$REGISTRY_NAMESPACE/$IMAGE_NAME:latest"
echo -e "${YELLOW}Logging in to IBM Container Registry...${NC}"
podman login us.icr.io -u iamapikey -p "$CR_API_KEY"
ibmcloud cr login --client podman

echo -e "${YELLOW}Building $IMAGE_URL (amd64)...${NC}"
podman build --arch amd64 -t "$IMAGE_URL" "$BUILD_CONTEXT"
echo -e "${YELLOW}Pushing image...${NC}"
podman push "$IMAGE_URL"

# --- Create or update the Code Engine app ---------------------------------
# Minimal env: only override the API base. The image already defaults
# MCP_TRANSPORT=http and MCP_PATH=/mcp, and Code Engine injects PORT.
COMMON_ENV=(
    --env PROCUREMENT_API_BASE="$API_URL"
)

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
        --cpu 2 --memory 4G \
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
