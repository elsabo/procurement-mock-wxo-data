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

### Step 1: Review .env.production file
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

### Step 2: Run CE deployment script
```bash
# Run script
deploy-code-engine.sh 
```

---

### Step 5: Verify Deployment

```bash
# Get application details
ibmcloud ce application get --name cemex-procurement-data

# Get the application URL
ibmcloud ce application get --name cemex-procurement-data --output url

# Test the health endpoint
curl $(ibmcloud ce application get --name cemex-procurement-data --output url)/health
```

---

## Configuration Options

### Scaling Configuration

```bash
# Update scaling settings
ibmcloud ce application update \
  --name cemex-procurement-data \
  --min-scale 2 \
  --max-scale 4 \
  --scale-down-delay 300
```

### Resource Allocation

```bash
# Update CPU and memory
ibmcloud ce application update \
  --name cemex-procurement-api \
  --cpu 2 \
  --memory 8G
```

### Environment Variables

```bash
# Add or update environment variables
ibmcloud ce application update \
  --name cemex-procurement-data \
  --env DB_HOST=new-host \
  --env DB_PORT=3306
```

---

## Updating the Application

### Re-run deployment script 

```bash
# Rebuild image

```

---

## Monitoring and Logs

### View Application Logs

```bash
# Stream logs in real-time
ibmcloud ce application logs --name cemex-procurement-data --follow

# Get recent logs
ibmcloud ce application logs --name cemex-procurement-data --tail 100
```

### View Application Events

```bash
# Get application events
ibmcloud ce application events --name cemex-procurement-data
```

### Check Application Status

```bash
# Get detailed status
ibmcloud ce application get --name cemex-procurement-data

# List all applications
ibmcloud ce application list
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
  --name cemex-procurement-data \
  --min-scale 1 \
  --visibility project
```

---

## Troubleshooting

### Application Not Starting

```bash
# Check logs for errors
ibmcloud ce application logs --name cemex-procurement-data --tail 200

# Check application events
ibmcloud ce application events --name cemex-procurement-data

# Verify environment variables
ibmcloud ce application get --name cemex-procurement-data
```
---

### Memory or CPU Issues

```bash
# Increase resources
ibmcloud ce application update \
  --name cemex-procurement-data \
  --cpu 4 \
  --memory 16G
```

---

## Cost Optimization

### Auto-scaling Configuration

```bash
# Scale to zero when idle (saves costs)
ibmcloud ce application update \
  --name cemex-procurement-data \
  --min-scale 0 \
  --max-scale 5 \
  --scale-down-delay 60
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
          ibmcloud ce application update --name cemex-procurement-data
```

---

## Testing the Deployed Application

```bash
# Get the application URL
APP_URL=$(ibmcloud ce application get --name cemex-procurement-data --output url)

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
ibmcloud ce application delete --name cemex-procurement-data --force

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

**Made with Bob updated by Sabo** - CEMEX Procurement Management System