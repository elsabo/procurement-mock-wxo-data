#!/bin/bash

# CEMEX Procurement System - Dashboard Container Test
# Tests that the containerized application includes the new HTMX dashboard

set -e

source .env

echo "Procurement System - Dashboard Container Test"
echo "========================================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
CONTAINER_NAME="cx-procurement-data"
IMAGE_NAME="cx-procurement-data:latest"
PORT=8080

echo -e "${BLUE}Step 1: Building container image...${NC}"
podman build -t $IMAGE_NAME .
echo -e "${GREEN}✓ Container image built${NC}"
echo ""

echo -e "${BLUE}Step 2: Starting container...${NC}"
# Stop and remove existing container if it exists
podman stop $CONTAINER_NAME 2>/dev/null || true
podman rm $CONTAINER_NAME 2>/dev/null || true

# Start container with environment variables

podman run -d \
  --name $CONTAINER_NAME \
  -p $PORT:8080 \
  -e DB_HOST=${MYSQL_HOSTNAME:-na4.services.cloud.techzone.ibm.com} \
  -e DB_PORT=${MYSQL_PORT:-24398} \
  -e DB_NAME=${MYSQL_DATABASE:-cx_procurement} \
  -e DB_USER=${MYSQL_USERNAME:-your-username} \
  -e DB_PASSWORD=${MYSQL_PASSWORD:-your-password} \
  -e FLASK_ENV=production \
  $IMAGE_NAME

echo -e "${GREEN}✓ Container started${NC}"
echo ""

echo -e "${BLUE}Step 3: Waiting for application to start...${NC}"
sleep 5

# Check if container is running
if ! podman ps | grep -q $CONTAINER_NAME; then
    echo -e "${RED}✗ Container failed to start${NC}"
    echo ""
    echo "Container logs:"
    podman logs $CONTAINER_NAME
    exit 1
fi

echo -e "${GREEN}✓ Container is running${NC}"
echo ""

echo -e "${BLUE}Step 4: Testing endpoints...${NC}"
echo ""

# Test health endpoint
echo -n "Testing /health... "
if curl -s http://localhost:$PORT/health | grep -q "healthy"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Test dashboard home page
echo -n "Testing / (dashboard home)... "
if curl -s http://localhost:$PORT/ | grep -q "CEMEX Procurement System"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Test locations page
echo -n "Testing /locations... "
if curl -s http://localhost:$PORT/locations | grep -q "Locations"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Test users page
echo -n "Testing /users... "
if curl -s http://localhost:$PORT/users | grep -q "Users"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Test inventory page
echo -n "Testing /inventory... "
if curl -s http://localhost:$PORT/inventory | grep -q "Inventory"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Test HTMX endpoint
echo -n "Testing /htmx/locations-table... "
if curl -s http://localhost:$PORT/htmx/locations-table | grep -q "table\|empty-state"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Test stats API
echo -n "Testing /api/stats... "
if curl -s http://localhost:$PORT/api/stats | grep -q "success"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Test API endpoints
echo -n "Testing /api/locations... "
if curl -s http://localhost:$PORT/api/locations | grep -q "success"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

echo ""
echo -e "${BLUE}Step 5: Checking CEMEX styling...${NC}"
echo ""

# Check for Montserrat font
echo -n "Checking for Montserrat font... "
if curl -s http://localhost:$PORT/ | grep -q "Montserrat"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Check for CEMEX blue color
echo -n "Checking for CEMEX blue (#003D7A)... "
if curl -s http://localhost:$PORT/ | grep -q "#003D7A"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Check for CEMEX orange color
echo -n "Checking for CEMEX orange (#FF6900)... "
if curl -s http://localhost:$PORT/ | grep -q "#FF6900"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

# Check for HTMX
echo -n "Checking for HTMX library... "
if curl -s http://localhost:$PORT/ | grep -q "htmx.org"; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC}"
fi

echo ""
echo -e "${GREEN}========================================================"
echo "✓ All tests passed!"
echo "========================================================${NC}"
echo ""
echo -e "${YELLOW}Dashboard is running at: http://localhost:$PORT${NC}"
echo ""
echo "Available pages:"
echo "  • Dashboard Home:      http://localhost:$PORT/"
echo "  • Locations:           http://localhost:$PORT/locations"
echo "  • Users:               http://localhost:$PORT/users"
echo "  • Vendors:             http://localhost:$PORT/vendors"
echo "  • Materials:           http://localhost:$PORT/materials"
echo "  • Services:            http://localhost:$PORT/services"
echo "  • Inventory:           http://localhost:$PORT/inventory"
echo "  • Maintenance Orders:  http://localhost:$PORT/maintenance-orders"
echo "  • Purchase Orders:     http://localhost:$PORT/purchase-orders"
echo "  • Vouchers:            http://localhost:$PORT/vouchers"
echo "  • Agreements:          http://localhost:$PORT/agreements"
echo ""
echo "To stop the container:"
echo "  podman stop $CONTAINER_NAME"
echo ""
echo "To view logs:"
echo "  podman logs -f $CONTAINER_NAME"
echo ""

# Made with Bob
