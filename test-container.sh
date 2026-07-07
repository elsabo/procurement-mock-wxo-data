#!/bin/bash
# CEMEX Procurement System - Comprehensive Container Test
# Tests API endpoints and dashboard functionality

set -e

# Load environment variables from .env file
if [ -f .env.container ]; then
    source .env.container
else
    echo "Error: .env file not found"
    exit 1
fi

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Configuration
CONTAINER_NAME="cemex-procurement"
IMAGE_NAME="cemex-procurement:latest"
PORT=${PORT:-8080}

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}CEMEX Procurement - Container Test${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Step 1: Build container image
echo -e "${BLUE}Step 1: Building container image...${NC}"
podman build --arch amd64 -t $IMAGE_NAME .
echo -e "${GREEN}✓ Container image built${NC}"
echo ""

# Step 2: Stop and remove existing container
echo -e "${BLUE}Step 2: Cleaning up existing container...${NC}"
if podman ps -a | grep -q $CONTAINER_NAME; then
    echo -e "${YELLOW}Stopping and removing existing container...${NC}"
    podman stop $CONTAINER_NAME 2>/dev/null || true
    podman rm $CONTAINER_NAME 2>/dev/null || true
fi
echo -e "${GREEN}✓ Cleanup complete${NC}"
echo ""


# Step 3: Start container with environment variables from .env
echo -e "${BLUE}Step 3: Starting container...${NC}"
podman run -d \
  --name $CONTAINER_NAME \
  -p $PORT:8080 \
  -e DB_HOST=${DB2_HOST} \
  -e DB_PORT=${DB2_PORT} \
  -e DB_NAME=${DB2_DATABASE} \
  -e DB_USER=${DB2_USER} \
  -e DB_PASSWORD=${DB2_PASSWORD} \
  -e DB2_SECURITY=${DB2_SECURITY:-SSL} \
  -e DB2_PROTOCOL=${DB2_PROTOCOL:-TCPIP} \
  -e FLASK_ENV=${FLASK_ENV:-production} \
  -e SECRET_KEY=${SECRET_KEY:-$(openssl rand -hex 32)} \
  $IMAGE_NAME

echo -e "${GREEN}✓ Container started${NC}"
echo ""

# Step 4: Wait for application to start
echo -e "${BLUE}Step 4: Waiting for application to start...${NC}"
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

# Step 5: Test health endpoint
echo -e "${BLUE}Step 5: Testing health endpoint...${NC}"
if curl -s -f http://localhost:$PORT/health > /dev/null; then
    echo -e "${GREEN}✓ Health check passed${NC}"
    curl -s http://localhost:$PORT/health | jq . 2>/dev/null || curl -s http://localhost:$PORT/health
else
    echo -e "${RED}✗ Health check failed${NC}"
    echo -e "${YELLOW}Container logs:${NC}"
    podman logs $CONTAINER_NAME
    exit 1
fi
echo ""

# Step 6: Test API endpoints
echo -e "${BLUE}Step 6: Testing API endpoints...${NC}"
echo ""

test_api_endpoint() {
    local endpoint=$1
    local name=$2
    echo -n "Testing $endpoint ($name)... "
    if curl -s -f http://localhost:$PORT$endpoint > /dev/null; then
        echo -e "${GREEN}✓${NC}"
        return 0
    else
        echo -e "${RED}✗${NC}"
        return 1
    fi
}

# Test core API endpoints
test_api_endpoint "/api/stats" "Dashboard Stats"
test_api_endpoint "/api/locations" "Locations API"
test_api_endpoint "/api/users" "Users API"
test_api_endpoint "/api/vendors" "Vendors API"
test_api_endpoint "/api/materials" "Materials API"
test_api_endpoint "/api/services" "Services API"
test_api_endpoint "/api/inventory" "Inventory API"
test_api_endpoint "/api/inventory/low-stock" "Low Stock API"
test_api_endpoint "/api/maintenance-orders" "Maintenance Orders API"
test_api_endpoint "/api/purchase-orders" "Purchase Orders API"
test_api_endpoint "/api/purchase-requests" "Purchase Requests API"
test_api_endpoint "/api/vouchers" "Vouchers API"
test_api_endpoint "/api/agreements" "Agreements API"

echo ""

# Step 7: Test dashboard pages
echo -e "${BLUE}Step 7: Testing dashboard pages...${NC}"
echo ""

test_dashboard_page() {
    local endpoint=$1
    local name=$2
    local search_text=$3
    echo -n "Testing $endpoint ($name)... "
    if curl -s http://localhost:$PORT$endpoint | grep -q "$search_text"; then
        echo -e "${GREEN}✓${NC}"
        return 0
    else
        echo -e "${RED}✗${NC}"
        return 1
    fi
}

test_dashboard_page "/" "Dashboard Home" "CEMEX Procurement System"
test_dashboard_page "/locations" "Locations Page" "Locations"
test_dashboard_page "/users" "Users Page" "Users"
test_dashboard_page "/vendors" "Vendors Page" "Vendors"
test_dashboard_page "/materials" "Materials Page" "Materials"
test_dashboard_page "/services" "Services Page" "Services"
test_dashboard_page "/inventory" "Inventory Page" "Inventory"
test_dashboard_page "/maintenance-orders" "Maintenance Orders Page" "Maintenance Orders"
test_dashboard_page "/purchase-orders" "Purchase Orders Page" "Purchase Orders"
test_dashboard_page "/vouchers" "Vouchers Page" "Vouchers"
test_dashboard_page "/agreements" "Agreements Page" "Agreements"

echo ""

# Step 8: Test HTMX endpoints
echo -e "${BLUE}Step 8: Testing HTMX endpoints...${NC}"
echo ""

test_api_endpoint "/htmx/locations-table" "Locations Table"
test_api_endpoint "/htmx/users-table" "Users Table"
test_api_endpoint "/htmx/inventory-table" "Inventory Table"

echo ""

# Step 9: Check CEMEX styling
echo -e "${BLUE}Step 9: Checking CEMEX styling...${NC}"
echo ""

check_styling() {
    local search_text=$1
    local name=$2
    echo -n "Checking for $name... "
    if curl -s http://localhost:$PORT/ | grep -q "$search_text"; then
        echo -e "${GREEN}✓${NC}"
        return 0
    else
        echo -e "${RED}✗${NC}"
        return 1
    fi
}

check_styling "Montserrat" "Montserrat font"
check_styling "#003D7A" "CEMEX blue (#003D7A)"
check_styling "#FF6900" "CEMEX orange (#FF6900)"
check_styling "htmx.org" "HTMX library"

echo ""

# Step 10: Display summary
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✓ All tests passed!${NC}"
echo -e "${GREEN}========================================${NC}"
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
echo -e "${YELLOW}Useful commands:${NC}"
echo "  View logs:    podman logs -f $CONTAINER_NAME"
echo "  Stop:         podman stop $CONTAINER_NAME"
echo "  Remove:       podman rm $CONTAINER_NAME"
echo "  Restart:      podman restart $CONTAINER_NAME"
echo ""
echo "To stop and remove the container:"
echo "  podman stop $CONTAINER_NAME && podman rm $CONTAINER_NAME"
echo ""
echo -e "${GREEN}Ready to deploy to Code Engine!${NC}"

# Built by Sabo with the help of Bob 