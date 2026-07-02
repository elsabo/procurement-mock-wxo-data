#!/bin/bash
# CEMEX Procurement System - Code Engine Deployment Script

set -e

# Load environment variables from .env file
if [ -f .env.production ]; then
    source .env.production
    echo "Loaded configuration from .env file"
else
    echo "Warning: .env.production file not found, using defaults"
fi

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="cx-procurement-demo"
APP_NAME="cx-procurement-data"
IMAGE_NAME="cx-procurement-data"
REGISTRY_NAMESPACE="cr-itz-8cosfjbo"

# REGISTRY_NAMESPACE="wxo-cemex-procurement"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}CEMEX Procurement - Code Engine Deploy${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check if IBM Cloud CLI is installed
if ! command -v ibmcloud &> /dev/null; then
    echo -e "${RED}Error: IBM Cloud CLI is not installed${NC}"
    echo "Install it from: https://cloud.ibm.com/docs/cli"
    exit 1
fi

# Check if Code Engine plugin is installed
if ! ibmcloud plugin list | grep -q "code-engine"; then
    echo -e "${YELLOW}Installing Code Engine plugin...${NC}"
    ibmcloud plugin install code-engine -f
fi

# Login check - use resource groups as the actual test
echo -e "${YELLOW}Checking IBM Cloud login status...${NC}"
if ! ibmcloud resource groups &> /dev/null; then
    echo -e "${YELLOW}Not logged in. Please login to IBM Cloud:${NC}"
    echo ""
    if ! ibmcloud login --sso; then
        echo -e "${RED}Login failed. Please try again.${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ Login successful${NC}"
    echo ""
fi

# Verify we can list resource groups (confirms we're actually logged in)
echo -e "${YELLOW}Verifying authentication...${NC}"
if ! ibmcloud resource groups &> /dev/null; then
    echo -e "${RED}Error: Authentication failed${NC}"
    echo "Please login manually: ibmcloud login --sso"
    exit 1
fi

echo -e "${GREEN}✓ Authenticated to IBM Cloud${NC}"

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
if ibmcloud ce project list --output json | jq -e ".[] | select(.name == \"cx-procurement-demo\")" &> /dev/null; then
    echo -e "${GREEN}Project '$PROJECT_NAME' exists${NC}"
    ibmcloud ce project select --name "$PROJECT_NAME"
else
    echo -e "${YELLOW}Creating project '$PROJECT_NAME'...${NC}"
    ibmcloud ce project create --name "$PROJECT_NAME"
    ibmcloud ce project select --name "$PROJECT_NAME"
fi

# Choose registry
echo ""
echo -e "${YELLOW}Select container registry:${NC}"
echo "1) IBM Container Registry (recommended)"
echo "2) Docker Hub"
read -p "Enter choice (1 or 2): " REGISTRY_CHOICE

if [ "$REGISTRY_CHOICE" = "1" ]; then
    # IBM Container Registry
    echo ""
    echo -e "${YELLOW}Using IBM Container Registry...${NC}"
    
    # Login to ICR with Podman client
    echo -e "${YELLOW}Logging in to IBM Container Registry...${NC}"
    echo $CR_API_KEY
    ibmcloud cr login --client podman
    podman login us.icr.io -u iamapikey -p $CR_API_KEY
    
    # Check if namespace exists

    #if ! ibmcloud cr namespace-list | grep -q "$REGISTRY_NAMESPACE"; then
    #    echo -e "${YELLOW}Creating namespace '$REGISTRY_NAMESPACE'...${NC}"
    #    ibmcloud cr namespace-add "$REGISTRY_NAMESPACE"
    #fi
    
    IMAGE_URL="us.icr.io/$REGISTRY_NAMESPACE/$IMAGE_NAME:latest"
    
    # Build image locally with Podman
    echo -e "${YELLOW}Building image with Podman...${NC}"
    podman build --arch amd64 -t "$IMAGE_URL" .
    
    # Push image to ICR
    echo -e "${YELLOW}Pushing image to IBM Container Registry...${NC}"
    podman push "$IMAGE_URL"
    
    # Create registry access secret in Code Engine if it doesn't exist
    REGISTRY_SECRET="icr-secret"
    echo -e "${YELLOW}Checking registry access secret...${NC}"
    if ! ibmcloud ce registry get --name "$REGISTRY_SECRET" &> /dev/null; then
        echo -e "${YELLOW}Creating registry access secret '$REGISTRY_SECRET'...${NC}"
        ibmcloud ce registry create --name "$REGISTRY_SECRET" --server us.icr.io --username iamapikey --password "$(ibmcloud iam api-key-create cemex-icr-key -d 'API key for CEMEX ICR access' --output json | jq -r '.apikey')"
    else
        echo -e "${GREEN}Registry secret '$REGISTRY_SECRET' already exists${NC}"
    fi
    
elif [ "$REGISTRY_CHOICE" = "2" ]; then
    # Docker Hub (using Podman)
    echo ""
    read -p "Enter your Docker Hub username: " DOCKER_USERNAME
    
    IMAGE_URL="$DOCKER_USERNAME/$IMAGE_NAME:latest"
    
    echo -e "${YELLOW}Building image with Podman...${NC}"
    podman build --arch amd64 -t "$IMAGE_URL" .
    
    echo -e "${YELLOW}Pushing to Docker Hub with Podman...${NC}"
    podman push "$IMAGE_URL"
    
    REGISTRY_SECRET=""
else
    echo -e "${RED}Invalid choice${NC}"
    exit 1
fi

# Get database configuration (use .env values as defaults)
echo ""
echo -e "${YELLOW}Database Configuration (from .env.production):${NC}"
echo "  Host: ${DB2_HOST}"
echo "  Port: ${DB2_PORT}"
echo "  Database: ${DB2_DATABASE}"
echo "  User: ${DB2_USER}"
echo ""
read -p "Use these values? (Y/n): " USE_ENV_CONFIG
USE_ENV_CONFIG=${USE_ENV_CONFIG:-Y}

if [[ "$USE_ENV_CONFIG" =~ ^[Yy]$ ]]; then
    DB_HOST=${DB2_HOST}
    DB_PORT=${DB2_PORT}
    DB_NAME=${DB2_DATABASE}
    DB_USER=${DB2_USER}
    DB_PASSWORD=${DB2_PASSWORD}
    echo -e "${GREEN}Using configuration from .env.production file${NC}"
else
    read -p "Database Host: " DB_HOST
    read -p "Database Port: " DB_PORT
    read -p "Database Name: " DB_NAME
    read -p "Database User: " DB_USER
    read -sp "Database Password: " DB_PASSWORD
    echo ""
fi

# Secret key configuration
if [ -n "$SECRET_KEY" ] && [ "$SECRET_KEY" != "dev-secret-key-change-in-production" ]; then
    echo -e "${GREEN}Using SECRET_KEY from .env file${NC}"
else
    read -p "Flask Secret Key (press Enter to generate): " INPUT_SECRET_KEY
    if [ -z "$INPUT_SECRET_KEY" ]; then
        SECRET_KEY=$(openssl rand -hex 32)
        echo -e "${GREEN}Generated new secret key${NC}"
    else
        SECRET_KEY=$INPUT_SECRET_KEY
    fi
fi

# Check if application exists
echo ""
if ibmcloud ce application get --name "$APP_NAME" &> /dev/null; then
    echo -e "${YELLOW}Application exists. Updating...${NC}"
    
    if [ -n "$REGISTRY_SECRET" ]; then
        ibmcloud ce application update \
            --name "$APP_NAME" \
            --image "$IMAGE_URL" \
            --registry-secret "$REGISTRY_SECRET" \
            --env DB_HOST="$DB_HOST" \
            --env DB_PORT="$DB_PORT" \
            --env DB_NAME="$DB_NAME" \
            --env DB_USER="$DB_USER" \
            --env DB_PASSWORD="$DB_PASSWORD" \
            --env SECRET_KEY="$SECRET_KEY" \
            --env DB2_SECURITY="${DB2_SECURITY:-SSL}" \
            --env DB2_PROTOCOL="${DB2_PROTOCOL:-TCPIP}" \
            --env FLASK_ENV="production"
    else
        ibmcloud ce application update \
            --name "$APP_NAME" \
            --image "$IMAGE_URL" \
            --env DB_HOST="$DB_HOST" \
            --env DB_PORT="$DB_PORT" \
            --env DB_NAME="$DB_NAME" \
            --env DB_USER="$DB_USER" \
            --env DB_PASSWORD="$DB_PASSWORD" \
            --env SECRET_KEY="$SECRET_KEY" \
            --env DB2_SECURITY="${DB2_SECURITY:-SSL}" \
            --env DB2_PROTOCOL="${DB2_PROTOCOL:-TCPIP}" \
            --env FLASK_ENV="production"
    fi
else
    echo -e "${YELLOW}Creating new application...${NC}"
    
    if [ -n "$REGISTRY_SECRET" ]; then
        ibmcloud ce application create \
            --name "$APP_NAME" \
            --image "$IMAGE_URL" \
            --registry-secret "$REGISTRY_SECRET" \
            --port 8080 \
            --min-scale 1 \
            --max-scale 5 \
            --cpu 4 \
            --memory 16G \
            --env DB_HOST="$DB_HOST" \
            --env DB_PORT="$DB_PORT" \
            --env DB_NAME="$DB_NAME" \
            --env DB_USER="$DB_USER" \
            --env DB_PASSWORD="$DB_PASSWORD" \
            --env SECRET_KEY="$SECRET_KEY" \
            --env DB2_SECURITY="${DB2_SECURITY:-SSL}" \
            --env DB2_PROTOCOL="${DB2_PROTOCOL:-TCPIP}" \
            --env FLASK_ENV="production"
    else
        ibmcloud ce application create \
            --name "$APP_NAME" \
            --image "$IMAGE_URL" \
            --port 8080 \
            --min-scale 1 \
            --max-scale 5 \
            --cpu 4 \
            --memory 16G \
            --env DB_HOST="$DB_HOST" \
            --env DB_PORT="$DB_PORT" \
            --env DB_NAME="$DB_NAME" \
            --env DB_USER="$DB_USER" \
            --env DB_PASSWORD="$DB_PASSWORD" \
            --env SECRET_KEY="$SECRET_KEY" \
            --env DB2_SECURITY="${DB2_SECURITY:-SSL}" \
            --env DB2_PROTOCOL="${DB2_PROTOCOL:-TCPIP}" \
            --env FLASK_ENV="production"
    fi
fi

# Get application URL
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

APP_URL=$(ibmcloud ce application get --name "$APP_NAME" --output url)
echo -e "${GREEN}Application URL: ${NC}$APP_URL"
echo ""

# Test the deployment
echo -e "${YELLOW}Testing deployment...${NC}"
sleep 5

if curl -s -f "$APP_URL/health" > /dev/null; then
    echo -e "${GREEN}✓ Health check passed${NC}"
    echo ""
    echo -e "${YELLOW}Testing API endpoints:${NC}"
    echo "  Health: $APP_URL/health"
    echo "  Locations: $APP_URL/api/locations"
    echo "  Users: $APP_URL/api/users"
    echo "  Inventory: $APP_URL/api/inventory"
    echo ""
    echo -e "${GREEN}Deployment successful!${NC}"
else
    echo -e "${RED}✗ Health check failed${NC}"
    echo -e "${YELLOW}Check logs with: ibmcloud ce application logs --name $APP_NAME${NC}"
fi

echo ""
echo -e "${YELLOW}Useful commands:${NC}"
echo "  View logs: ibmcloud ce application logs --name $APP_NAME --follow"
echo "  Get status: ibmcloud ce application get --name $APP_NAME"
echo "  Update app: ibmcloud ce application update --name $APP_NAME"
echo "  Delete app: ibmcloud ce application delete --name $APP_NAME"

# Made with Bob