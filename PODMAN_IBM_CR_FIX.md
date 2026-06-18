# Fix: IBM Container Registry with Podman

## Problem
`ibmcloud cr login` fails with Podman because it tries to configure Docker by default.

## Solution Options

### Option 1: Use `ibmcloud cr build` (Recommended)
The `ibmcloud cr build` command builds directly in IBM Cloud, so you don't need local Podman login:

```bash
# No login needed - build directly in IBM Cloud
ibmcloud cr namespace-add cemex-apps
ibmcloud cr build --tag us.icr.io/cemex-apps/cemex-procurement:latest .
```

This is the **recommended approach** and what the deployment script uses.

---

### Option 2: Manual Podman Login to IBM CR

If you need to push images built locally with Podman:

#### Step 1: Get IBM Cloud API Key
```bash
# Create an API key
ibmcloud iam api-key-create cemex-cr-key -d "Key for Container Registry"

# Save the API key shown in the output
```

#### Step 2: Login to IBM CR with Podman
```bash
# Login using the API key as password
podman login us.icr.io -u iamapikey -p <YOUR_API_KEY>
```

#### Step 3: Build and Push
```bash
# Build image
podman build -t us.icr.io/cemex-apps/cemex-procurement:latest .

# Push to IBM CR
podman push us.icr.io/cemex-apps/cemex-procurement:latest
```

---

### Option 3: Use Docker Hub Instead

If IBM CR continues to have issues, use Docker Hub:

```bash
# Login to Docker Hub with Podman
podman login docker.io

# Build image
podman build -t <your-username>/cemex-procurement:latest .

# Push to Docker Hub
podman push <your-username>/cemex-procurement:latest

# Deploy to Code Engine
ibmcloud ce application create \
  --name cemex-procurement-api \
  --image <your-username>/cemex-procurement:latest \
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
  --env FLASK_ENV=production
```

---

## Complete Deployment with Option 1 (Recommended)

```bash
# 1. Login to IBM Cloud
ibmcloud login --sso
ibmcloud target -g <your-resource-group>

# 2. Create Code Engine project
ibmcloud ce project create --name cemex-procurement
ibmcloud ce project select --name cemex-procurement

# 3. Create Container Registry namespace
ibmcloud cr namespace-add cemex-apps

# 4. Build image directly in IBM Cloud (no local Podman login needed)
ibmcloud cr build --tag us.icr.io/cemex-apps/cemex-procurement:latest .

# 5. Deploy to Code Engine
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

# 6. Get application URL
ibmcloud ce application get --name cemex-procurement-api --output url

# 7. Test deployment
APP_URL=$(ibmcloud ce application get --name cemex-procurement-api --output url)
curl $APP_URL/health
```

---

## Troubleshooting

### Issue: `ibmcloud cr build` fails
```bash
# Check if you have the correct permissions
ibmcloud iam user-policies <your-email>

# Ensure you're in the correct region
ibmcloud target -r us-south

# Check namespace exists
ibmcloud cr namespace-list
```

### Issue: Build takes too long
```bash
# The build happens in IBM Cloud, so it may take 5-10 minutes
# Monitor progress in the terminal output
```

### Issue: Image not found after build
```bash
# List images in your namespace
ibmcloud cr images --restrict cemex-apps

# Verify the image exists
ibmcloud cr image-inspect us.icr.io/cemex-apps/cemex-procurement:latest
```

---

## Why Option 1 is Best

1. **No local Podman configuration needed** - Build happens in IBM Cloud
2. **Faster deployment** - No need to upload large images from local machine
3. **Better integration** - IBM Cloud handles authentication automatically
4. **Consistent builds** - Same build environment every time

---

## Alternative: Configure Podman as Docker Alias

If you really need `ibmcloud cr login` to work with Podman:

```bash
# Create a docker alias for podman
alias docker=podman

# Or create a symlink (requires sudo)
sudo ln -s $(which podman) /usr/local/bin/docker

# Then try ibmcloud cr login again
ibmcloud cr login
```

**Note**: This may cause other issues, so Option 1 is still recommended.

---

**Made with Bob** - CEMEX Procurement Management System