#!/bin/bash
# Test the container locally before deploying to Code Engine

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Testing CEMEX Container Locally${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check if container is already running
if podman ps | grep -q cemex-api; then
    echo -e "${YELLOW}Stopping existing container...${NC}"
    podman stop cemex-api
    podman rm cemex-api
fi

# Run the container
echo -e "${YELLOW}Starting container...${NC}"
podman run -d \
  --name cemex-api \
  -p 8080:8080 \
  -e DB_HOST=na4.services.cloud.techzone.ibm.com \
  -e DB_PORT=24398 \
  -e DB_NAME=cx_procurement \
  -e DB_USER=root \
  -e DB_PASSWORD=password \
  -e FLASK_ENV=production \
  -e SECRET_KEY=$(openssl rand -hex 32) \
  cemex-procurement:latest

echo -e "${GREEN}✓ Container started${NC}"
echo ""

# Wait for container to be ready
echo -e "${YELLOW}Waiting for application to start...${NC}"
sleep 5

# Check if container is running
if ! podman ps | grep -q cemex-api; then
    echo -e "${RED}✗ Container failed to start${NC}"
    echo -e "${YELLOW}Checking logs:${NC}"
    podman logs cemex-api
    exit 1
fi

echo -e "${GREEN}✓ Container is running${NC}"
echo ""

# Test health endpoint
echo -e "${YELLOW}Testing health endpoint...${NC}"
if curl -s -f http://localhost:8080/health > /dev/null; then
    echo -e "${GREEN}✓ Health check passed${NC}"
    curl -s http://localhost:8080/health | jq .
else
    echo -e "${RED}✗ Health check failed${NC}"
    echo -e "${YELLOW}Container logs:${NC}"
    podman logs cemex-api
    exit 1
fi

echo ""

# Test API endpoints
echo -e "${YELLOW}Testing API endpoints...${NC}"

echo -e "${YELLOW}1. Testing /api/locations${NC}"
if curl -s -f http://localhost:8080/api/locations > /dev/null; then
    echo -e "${GREEN}✓ Locations API working${NC}"
    LOCATION_COUNT=$(curl -s http://localhost:8080/api/locations | jq '.count')
    echo "   Found $LOCATION_COUNT locations"
else
    echo -e "${RED}✗ Locations API failed${NC}"
fi

echo -e "${YELLOW}2. Testing /api/users${NC}"
if curl -s -f http://localhost:8080/api/users > /dev/null; then
    echo -e "${GREEN}✓ Users API working${NC}"
    USER_COUNT=$(curl -s http://localhost:8080/api/users | jq '.count')
    echo "   Found $USER_COUNT users"
else
    echo -e "${RED}✗ Users API failed${NC}"
fi

echo -e "${YELLOW}3. Testing /api/inventory${NC}"
if curl -s -f http://localhost:8080/api/inventory > /dev/null; then
    echo -e "${GREEN}✓ Inventory API working${NC}"
    INVENTORY_COUNT=$(curl -s http://localhost:8080/api/inventory | jq '.count')
    echo "   Found $INVENTORY_COUNT inventory items"
else
    echo -e "${RED}✗ Inventory API failed${NC}"
fi

echo -e "${YELLOW}4. Testing /api/inventory/low-stock${NC}"
if curl -s -f http://localhost:8080/api/inventory/low-stock > /dev/null; then
    echo -e "${GREEN}✓ Low stock API working${NC}"
    LOW_STOCK_COUNT=$(curl -s http://localhost:8080/api/inventory/low-stock | jq '.count')
    echo "   Found $LOW_STOCK_COUNT low stock items"
else
    echo -e "${RED}✗ Low stock API failed${NC}"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Local Testing Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}Container is running at: http://localhost:8080${NC}"
echo ""
echo -e "${YELLOW}Useful commands:${NC}"
echo "  View logs:    podman logs -f cemex-api"
echo "  Stop:         podman stop cemex-api"
echo "  Remove:       podman rm cemex-api"
echo "  Restart:      podman restart cemex-api"
echo ""
echo -e "${YELLOW}To stop the container:${NC}"
echo "  podman stop cemex-api && podman rm cemex-api"
echo ""
echo -e "${GREEN}Ready to deploy to Code Engine!${NC}"

# Made with Bob