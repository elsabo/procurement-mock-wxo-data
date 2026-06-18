# IBM Code Engine Deployment Guide

## Prerequisites

1. **IBM Cloud CLI** installed
2. **Code Engine plugin** installed
3. **IBM Cloud account** with Code Engine access
4. **Container registry** access (IBM Container Registry or Docker Hub)

## Quick Setup

```bash
# Install IBM Cloud CLI (if not installed)
curl -fsSL https://clis.cloud.ibm.com/install/linux | sh

# Install Code Engine plugin
ibmcloud plugin install code-engine

# Login to IBM Cloud
ibmcloud login --sso

# Target your resource group
ibmcloud target -g <your-resource-group>
```

---

## Deployment Steps

### Step 1: Create Code Engine Project

```bash
# Create a new Code Engine project
ibmcloud ce project create --name cemex-procurement

# Select the project
ibmcloud ce project select --name cemex-procurement
```

### Step 2: Build and Push Container Image

#### Option A: Using IBM Container Registry

```bash
# Login to IBM Container Registry
ibmcloud cr login

# Create a namespace (if you don't have one)
ibmcloud cr namespace-add cemex-apps

# Build and push the image
ibmcloud cr build --tag us.icr.io/cemex-apps/cemex-procurement:latest .

# Verify the image
ibmcloud cr images --restrict cemex-apps
```

#### Option B: Using Docker Hub

```bash
# Build the image locally
docker build -t <your-dockerhub-username>/cemex-procurement:latest .

# Push to Docker Hub
docker push <your-dockerhub-username>/cemex-procurement:latest
```

### Step 3: Configure Environment Variables

Create a file named `env-vars.txt` with your database configuration:

```bash
# Database Configuration
DB_HOST=na4.services.cloud.techzone.ibm.com
DB_PORT=24398
DB_NAME=cx_procurement
DB_USER=root
DB_PASSWORD=password

# Flask Configuration
FLASK_ENV=production
SECRET_KEY=your-secret-key-here-change-this-in-production
```

### Step 4: Deploy Application to Code Engine

#### Using IBM Container Registry:

```bash
# Create the application
ibmcloud ce application create \
  --name cemex-procurement-api \
  --image us.icr.io/cemex-apps/cemex-procurement:latest \
  --registry-secret icr-secret \
  --port 8080 \
  --min-scale 1 \
  --max-scale 5 \
  --cpu 0.5 \
  --memory 1G \
  --env-from-file env-vars.txt
```

#### Using Docker Hub:

```bash
# Create the application
ibmcloud ce application create \
  --name cemex-procurement-api \
  --image <your-dockerhub-username>/cemex-procurement:latest \
  --port 8080 \
  --min-scale 1 \
  --max-scale 5 \
  --cpu 0.5 \
  --memory 1G \
  --env-from-file env-vars.txt
```

### Step 5: Verify Deployment

```bash
# Get application details
ibmcloud ce application get --name cemex-procurement-api

# Get the application URL
ibmcloud ce application get --name cemex-procurement-api --output url

# Test the health endpoint
curl $(ibmcloud ce application get --name cemex-procurement-api --output url)/health
```

---

## Configuration Options

### Scaling Configuration

```bash
# Update scaling settings
ibmcloud ce application update \
  --name cemex-procurement-api \
  --min-scale 2 \
  --max-scale 10 \
  --scale-down-delay 300
```

### Resource Allocation

```bash
# Update CPU and memory
ibmcloud ce application update \
  --name cemex-procurement-api \
  --cpu 1 \
  --memory 2G
```

### Environment Variables

```bash
# Add or update environment variables
ibmcloud ce application update \
  --name cemex-procurement-api \
  --env DB_HOST=new-host \
  --env DB_PORT=3306
```

---

## Updating the Application

### Method 1: Rebuild and Update

```bash
# Rebuild the image
ibmcloud cr build --tag us.icr.io/cemex-apps/cemex-procurement:latest .

# Update the application (Code Engine will automatically pull the new image)
ibmcloud ce application update --name cemex-procurement-api
```

### Method 2: Update with New Image Tag

```bash
# Build with version tag
ibmcloud cr build --tag us.icr.io/cemex-apps/cemex-procurement:v1.1.0 .

# Update application to use new version
ibmcloud ce application update \
  --name cemex-procurement-api \
  --image us.icr.io/cemex-apps/cemex-procurement:v1.1.0
```

---

## Monitoring and Logs

### View Application Logs

```bash
# Stream logs in real-time
ibmcloud ce application logs --name cemex-procurement-api --follow

# Get recent logs
ibmcloud ce application logs --name cemex-procurement-api --tail 100
```

### View Application Events

```bash
# Get application events
ibmcloud ce application events --name cemex-procurement-api
```

### Check Application Status

```bash
# Get detailed status
ibmcloud ce application get --name cemex-procurement-api

# List all applications
ibmcloud ce application list
```

---

## Database Connection

### Using IBM Cloud Databases for MySQL

If you want to use IBM Cloud Databases instead of the TechZone MySQL:

```bash
# Create MySQL instance
ibmcloud resource service-instance-create \
  cemex-mysql \
  databases-for-mysql \
  standard \
  us-south \
  -p '{"members_memory_allocation_mb": "3072", "members_disk_allocation_mb": "20480"}'

# Get connection details
ibmcloud resource service-key-create cemex-mysql-key Manager --instance-name cemex-mysql

# Update application with new database credentials
ibmcloud ce application update \
  --name cemex-procurement-api \
  --env DB_HOST=<new-host> \
  --env DB_PORT=<new-port> \
  --env DB_USER=<new-user> \
  --env DB_PASSWORD=<new-password>
```

---

## Security Best Practices

### 1. Use Secrets for Sensitive Data

```bash
# Create a secret for database credentials
ibmcloud ce secret create \
  --name db-credentials \
  --from-literal DB_USER=root \
  --from-literal DB_PASSWORD=your-secure-password

# Update application to use secret
ibmcloud ce application update \
  --name cemex-procurement-api \
  --env-from-secret db-credentials
```

### 2. Enable HTTPS

Code Engine automatically provides HTTPS endpoints. Ensure your application URL uses `https://`.

### 3. Restrict Access

```bash
# Set minimum TLS version
ibmcloud ce application update \
  --name cemex-procurement-api \
  --min-scale 1 \
  --visibility project
```

---

## Troubleshooting

### Application Not Starting

```bash
# Check logs for errors
ibmcloud ce application logs --name cemex-procurement-api --tail 200

# Check application events
ibmcloud ce application events --name cemex-procurement-api

# Verify environment variables
ibmcloud ce application get --name cemex-procurement-api
```

### Database Connection Issues

1. Verify database credentials in environment variables
2. Check if database host is accessible from Code Engine
3. Ensure database allows connections from Code Engine IP ranges
4. Test connection using a debug job:

```bash
ibmcloud ce job create \
  --name db-test \
  --image python:3.12-slim \
  --command python \
  --argument "-c" \
  --argument "import pymysql; conn = pymysql.connect(host='$DB_HOST', port=int('$DB_PORT'), user='$DB_USER', password='$DB_PASSWORD', database='$DB_NAME'); print('Connection successful')" \
  --env-from-file env-vars.txt

ibmcloud ce jobrun submit --job db-test
ibmcloud ce jobrun logs --jobrun db-test-jobrun-xxxxx
```

### Memory or CPU Issues

```bash
# Increase resources
ibmcloud ce application update \
  --name cemex-procurement-api \
  --cpu 1 \
  --memory 2G
```

---

## Cost Optimization

### Auto-scaling Configuration

```bash
# Scale to zero when idle (saves costs)
ibmcloud ce application update \
  --name cemex-procurement-api \
  --min-scale 0 \
  --max-scale 5 \
  --scale-down-delay 60
```

### Resource Right-sizing

Monitor your application's resource usage and adjust:

```bash
# For light workloads
ibmcloud ce application update \
  --name cemex-procurement-api \
  --cpu 0.25 \
  --memory 512M

# For heavy workloads
ibmcloud ce application update \
  --name cemex-procurement-api \
  --cpu 2 \
  --memory 4G
```

---

## CI/CD Integration

### Using GitHub Actions

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Code Engine

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Install IBM Cloud CLI
        run: |
          curl -fsSL https://clis.cloud.ibm.com/install/linux | sh
          ibmcloud plugin install code-engine
      
      - name: Login to IBM Cloud
        run: |
          ibmcloud login --apikey ${{ secrets.IBM_CLOUD_API_KEY }} -r us-south
          ibmcloud target -g ${{ secrets.RESOURCE_GROUP }}
          ibmcloud ce project select --name cemex-procurement
      
      - name: Build and Deploy
        run: |
          ibmcloud cr login
          ibmcloud cr build --tag us.icr.io/cemex-apps/cemex-procurement:latest .
          ibmcloud ce application update --name cemex-procurement-api
```

---

## Testing the Deployed Application

```bash
# Get the application URL
APP_URL=$(ibmcloud ce application get --name cemex-procurement-api --output url)

# Test health endpoint
curl $APP_URL/health

# Test API endpoints
curl $APP_URL/api/locations
curl $APP_URL/api/users
curl $APP_URL/api/inventory/low-stock

# Test with authentication (if implemented)
curl -H "Authorization: Bearer <token>" $APP_URL/api/users
```

---

## Cleanup

### Delete Application

```bash
# Delete the application
ibmcloud ce application delete --name cemex-procurement-api --force

# Delete the project
ibmcloud ce project delete --name cemex-procurement --force
```

### Delete Container Images

```bash
# Delete from IBM Container Registry
ibmcloud cr image-rm us.icr.io/cemex-apps/cemex-procurement:latest
```

---

## Additional Resources

- [IBM Code Engine Documentation](https://cloud.ibm.com/docs/codeengine)
- [Code Engine CLI Reference](https://cloud.ibm.com/docs/codeengine?topic=codeengine-cli)
- [Container Registry Documentation](https://cloud.ibm.com/docs/Registry)

---

**Made with Bob** - CEMEX Procurement Management System