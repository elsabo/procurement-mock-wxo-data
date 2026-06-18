# Quick Start - Deploy to IBM Code Engine (with Podman)

## 🚀 One-Command Deployment

```bash
./deploy-code-engine.sh
```

The script will guide you through:
1. IBM Cloud login
2. Project creation/selection
3. Container registry choice (IBM CR or Docker Hub)
4. Database configuration
5. Application deployment

---

## 📋 Prerequisites

Before running the deployment script, ensure you have:

1. **IBM Cloud CLI** installed:
   ```bash
   curl -fsSL https://clis.cloud.ibm.com/install/linux | sh
   ```

2. **IBM Cloud Account** with:
   - Code Engine access
   - Container Registry access (if using IBM CR)

3. **Podman** installed:
   ```bash
   # Verify Podman is installed
   podman --version
   
   # If not installed (macOS)
   brew install podman
   
   # If not installed (Linux)
   sudo apt-get install podman  # Debian/Ubuntu
   sudo dnf install podman      # Fedora/RHEL
   ```

---

## 🎯 Manual Deployment (Step-by-Step)

If you prefer manual control:

### 1. Login to IBM Cloud
```bash
ibmcloud login --sso
ibmcloud target -g <your-resource-group>
```

### 2. Create Code Engine Project
```bash
ibmcloud ce project create --name cemex-procurement
ibmcloud ce project select --name cemex-procurement
```

### 3. Build and Push Image

**Option A: IBM Container Registry (Recommended)**
```bash
ibmcloud cr login
ibmcloud cr namespace-add cemex-apps
ibmcloud cr build --tag us.icr.io/cemex-apps/cemex-procurement:latest .
```

**Option B: Docker Hub with Podman**
```bash
# Build with Podman
podman build -t <username>/cemex-procurement:latest .

# Login to Docker Hub
podman login docker.io

# Push to Docker Hub
podman push <username>/cemex-procurement:latest
```

### 4. Deploy Application

**Using IBM Container Registry:**
```bash
ibmcloud ce application create \
  --name cemex-procurement-api \
  --image us.icr.io/cemex-apps/cemex-procurement:latest \
  --registry-secret icr-secret \
  --port 8080 \
  --min-scale 1 \
  --max-scale 5 \
  --cpu 0.5 \
  --memory 1G \
  --env DB_HOST=na4.services.cloud.techzone.ibm.com \
  --env DB_PORT=24398 \
  --env DB_NAME=cx_procurement \
  --env DB_USER=root \
  --env DB_PASSWORD=password \
  --env FLASK_ENV=production \
  --env SECRET_KEY=$(openssl rand -hex 32)
```

**Using Docker Hub:**
```bash
ibmcloud ce application create \
  --name cemex-procurement-api \
  --image <username>/cemex-procurement:latest \
  --port 8080 \
  --min-scale 1 \
  --max-scale 5 \
  --cpu 0.5 \
  --memory 1G \
  --env DB_HOST=na4.services.cloud.techzone.ibm.com \
  --env DB_PORT=24398 \
  --env DB_NAME=cx_procurement \
  --env DB_USER=root \
  --env DB_PASSWORD=password \
  --env FLASK_ENV=production \
  --env SECRET_KEY=$(openssl rand -hex 32)
```

### 5. Get Application URL
```bash
ibmcloud ce application get --name cemex-procurement-api --output url
```

### 6. Test Deployment
```bash
APP_URL=$(ibmcloud ce application get --name cemex-procurement-api --output url)
curl $APP_URL/health
curl $APP_URL/api/locations
```

---

## 🔄 Update Existing Deployment

### Quick Update (Same Image Tag)
```bash
# Rebuild image with IBM CR
ibmcloud cr build --tag us.icr.io/cemex-apps/cemex-procurement:latest .

# OR rebuild with Podman
podman build -t <username>/cemex-procurement:latest .
podman push <username>/cemex-procurement:latest

# Update application
ibmcloud ce application update --name cemex-procurement-api
```

### Update with New Version
```bash
# Build with version tag (IBM CR)
ibmcloud cr build --tag us.icr.io/cemex-apps/cemex-procurement:v1.1.0 .

# OR with Podman
podman build -t <username>/cemex-procurement:v1.1.0 .
podman push <username>/cemex-procurement:v1.1.0

# Update to new version
ibmcloud ce application update \
  --name cemex-procurement-api \
  --image us.icr.io/cemex-apps/cemex-procurement:v1.1.0
```

### Update Environment Variables
```bash
ibmcloud ce application update \
  --name cemex-procurement-api \
  --env DB_HOST=new-host \
  --env DB_PASSWORD=new-password
```

---

## 🐳 Podman-Specific Commands

### Build Image
```bash
podman build -t cemex-procurement:latest .
```

### Run Locally with Podman
```bash
# Run container
podman run -d \
  --name cemex-api \
  -p 8080:8080 \
  -e DB_HOST=na4.services.cloud.techzone.ibm.com \
  -e DB_PORT=24398 \
  -e DB_NAME=cx_procurement \
  -e DB_USER=root \
  -e DB_PASSWORD=password \
  cemex-procurement:latest

# Check logs
podman logs -f cemex-api

# Stop container
podman stop cemex-api

# Remove container
podman rm cemex-api
```

### Tag and Push to Registry
```bash
# Tag for Docker Hub
podman tag cemex-procurement:latest <username>/cemex-procurement:latest

# Tag for IBM CR
podman tag cemex-procurement:latest us.icr.io/cemex-apps/cemex-procurement:latest

# Push to Docker Hub
podman login docker.io
podman push <username>/cemex-procurement:latest

# Push to IBM CR (after ibmcloud cr login)
podman push us.icr.io/cemex-apps/cemex-procurement:latest
```

### List Images
```bash
podman images
```

### Remove Images
```bash
podman rmi cemex-procurement:latest
```

---

## 📊 Monitoring

### View Logs
```bash
# Real-time logs
ibmcloud ce application logs --name cemex-procurement-api --follow

# Recent logs
ibmcloud ce application logs --name cemex-procurement-api --tail 100
```

### Check Status
```bash
# Application details
ibmcloud ce application get --name cemex-procurement-api

# List all applications
ibmcloud ce application list
```

### View Events
```bash
ibmcloud ce application events --name cemex-procurement-api
```

---

## ⚙️ Configuration

### Scaling
```bash
# Auto-scale configuration
ibmcloud ce application update \
  --name cemex-procurement-api \
  --min-scale 1 \
  --max-scale 10 \
  --scale-down-delay 300

# Scale to zero when idle (cost savings)
ibmcloud ce application update \
  --name cemex-procurement-api \
  --min-scale 0 \
  --max-scale 5
```

### Resources
```bash
# Increase CPU and memory
ibmcloud ce application update \
  --name cemex-procurement-api \
  --cpu 1 \
  --memory 2G

# Reduce for cost savings
ibmcloud ce application update \
  --name cemex-procurement-api \
  --cpu 0.25 \
  --memory 512M
```

---

## 🔒 Security Best Practices

### Use Secrets for Credentials
```bash
# Create secret
ibmcloud ce secret create \
  --name db-credentials \
  --from-literal DB_USER=root \
  --from-literal DB_PASSWORD=secure-password

# Update app to use secret
ibmcloud ce application update \
  --name cemex-procurement-api \
  --env-from-secret db-credentials
```

### Generate Secure Secret Key
```bash
# Generate a secure secret key
openssl rand -hex 32
```

---

## 🧪 Testing

### Test Health Endpoint
```bash
APP_URL=$(ibmcloud ce application get --name cemex-procurement-api --output url)
curl $APP_URL/health
```

### Test API Endpoints
```bash
# Get all locations
curl $APP_URL/api/locations

# Get users
curl $APP_URL/api/users

# Get low stock inventory
curl $APP_URL/api/inventory/low-stock

# Get pending maintenance orders
curl $APP_URL/api/maintenance-orders/status/Pending

# Create a new location
curl -X POST $APP_URL/api/locations \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Planta Querétaro",
    "address": "Av. Industrial 100",
    "city": "Querétaro",
    "state": "Querétaro",
    "location_type": "Plant"
  }'
```

### Load Testing
```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Run load test
ab -n 1000 -c 10 $APP_URL/health
```

---

## 🐛 Troubleshooting

### Application Won't Start
```bash
# Check logs
ibmcloud ce application logs --name cemex-procurement-api --tail 200

# Check events
ibmcloud ce application events --name cemex-procurement-api

# Verify environment variables
ibmcloud ce application get --name cemex-procurement-api
```

### Database Connection Issues
```bash
# Test database connectivity
ibmcloud ce job create \
  --name db-test \
  --image python:3.12-slim \
  --command python \
  --argument "-c" \
  --argument "import pymysql; conn = pymysql.connect(host='na4.services.cloud.techzone.ibm.com', port=24398, user='root', password='password', database='cx_procurement'); print('Success')" \
  --env DB_HOST=na4.services.cloud.techzone.ibm.com

ibmcloud ce jobrun submit --job db-test
```

### Podman Issues

**Issue: Permission denied**
```bash
# Run podman with sudo or configure rootless
podman system migrate
```

**Issue: Cannot connect to Podman socket**
```bash
# Start Podman machine (macOS)
podman machine start

# Check status
podman machine list
```

**Issue: Image push fails**
```bash
# Login to registry
podman login docker.io
# or
podman login us.icr.io
```

### Memory/CPU Issues
```bash
# Check resource usage in logs
ibmcloud ce application logs --name cemex-procurement-api | grep -i "memory\|cpu"

# Increase resources
ibmcloud ce application update \
  --name cemex-procurement-api \
  --cpu 1 \
  --memory 2G
```

---

## 🗑️ Cleanup

### Delete Application
```bash
ibmcloud ce application delete --name cemex-procurement-api --force
```

### Delete Project
```bash
ibmcloud ce project delete --name cemex-procurement --force
```

### Delete Container Images

**From IBM Container Registry:**
```bash
ibmcloud cr image-rm us.icr.io/cemex-apps/cemex-procurement:latest
```

**From Local Podman:**
```bash
podman rmi <username>/cemex-procurement:latest
podman rmi us.icr.io/cemex-apps/cemex-procurement:latest
```

---

## 📚 Additional Resources

- **Full Documentation**: See [`CODE_ENGINE_DEPLOYMENT.md`](CODE_ENGINE_DEPLOYMENT.md)
- **API Reference**: See [`API_ENDPOINTS.md`](API_ENDPOINTS.md)
- **Podman Setup**: See [`PODMAN_SETUP.md`](PODMAN_SETUP.md)
- **Code Engine Docs**: https://cloud.ibm.com/docs/codeengine
- **Podman Docs**: https://docs.podman.io/
- **CLI Reference**: https://cloud.ibm.com/docs/codeengine?topic=codeengine-cli

---

## 💡 Tips

1. **Use IBM Container Registry** for better integration with Code Engine
2. **Podman is Docker-compatible** - most Docker commands work with Podman
3. **Enable auto-scaling** to handle traffic spikes
4. **Set min-scale to 0** for development to save costs
5. **Use secrets** for sensitive data like database passwords
6. **Monitor logs** regularly to catch issues early
7. **Tag images** with versions for easier rollbacks
8. **Test locally with Podman** before deploying to Code Engine

---

**Made with Bob** - CEMEX Procurement Management System