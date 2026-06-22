# CEMEX Procurement System - Troubleshooting Guide

## Apple Silicon (ARM64) Architecture Issue ⚠️

### Problem
**CRITICAL**: When building on Apple Silicon (M1/M2/M3 Mac) and deploying to IBM Code Engine, you get:
```
Revision failed
Contact IBM Support or try again later
```

### Root Cause
- **Mac builds ARM64** (Apple Silicon architecture)
- **IBM Code Engine expects AMD64** (x86_64 architecture)
- Architecture mismatch causes deployment to fail silently

### Solution ✅
The deployment script **already includes** the fix:

**Line 91 & 115 in [`deploy-code-engine.sh`](deploy-code-engine.sh:91)**:
```bash
podman build --arch amd64 -t "$IMAGE_URL" .
```

The `--arch amd64` flag forces Podman to build for AMD64 architecture even on ARM64 Macs.

### Verification
```bash
# Check your Mac architecture
uname -m
# Output: arm64 (Apple Silicon) or x86_64 (Intel)

# Verify image architecture after build
podman inspect us.icr.io/your-namespace/cx-procurement-data:latest | grep Architecture
# Should show: "Architecture": "amd64"
```

### Alternative: Docker Buildx
If using Docker instead of Podman:
```bash
docker buildx build --platform linux/amd64 -t your-image:latest .
```

---

## IBM Code Engine "Revision failed" Error

### Problem
When running `ibmcloud ce application create` or `ibmcloud ce application update`, you get:
```
Revision failed
Contact IBM Support or try again later
```

### Root Cause
This is a known IBM Code Engine service issue that can occur due to:
1. **Service Outage**: Temporary IBM Cloud Code Engine API issues
2. **Resource Quota**: Project has reached resource limits
3. **Stale Resources**: Previous failed deployments blocking new ones
4. **Region Issues**: Specific region experiencing problems

### Diagnostic Steps

#### 1. Check IBM Cloud Status
```bash
# Visit IBM Cloud Status page
open https://cloud.ibm.com/status

# Or check via CLI
ibmcloud resource service-instances --service-name codeengine
```

#### 2. Verify Project Access
```bash
# List projects
ibmcloud ce project list

# Select your project
ibmcloud ce project select --name your-project-name

# Check project details
ibmcloud ce project current
```

#### 3. Check Existing Applications
```bash
# List all applications
ibmcloud ce application list

# Get specific application details
ibmcloud ce application get --name cx-procurement-data
```

#### 4. Check Resource Quotas
```bash
# Check project quotas
ibmcloud ce project get --name your-project-name

# List all resources
ibmcloud ce application list
ibmcloud ce job list
ibmcloud ce configmap list
ibmcloud ce secret list
```

### Solutions

#### Solution 1: Delete and Recreate Application
```bash
# Delete the existing application
ibmcloud ce application delete --name cx-procurement-data --force

# Wait 30 seconds
sleep 30

# Recreate using deployment script
./deploy-code-engine.sh
```

#### Solution 2: Use Different Region
```bash
# List available regions
ibmcloud regions

# Target different region
ibmcloud target -r us-east

# Create new project in different region
ibmcloud ce project create --name cx-procurement-new

# Deploy to new project
./deploy-code-engine.sh
```

#### Solution 3: Clean Up Stale Resources
```bash
# Delete all applications
ibmcloud ce application list --output json | jq -r '.[].name' | xargs -I {} ibmcloud ce application delete --name {} --force

# Delete all jobs
ibmcloud ce job list --output json | jq -r '.[].name' | xargs -I {} ibmcloud ce job delete --name {} --force

# Wait and retry
sleep 30
./deploy-code-engine.sh
```

#### Solution 4: Create New Project
```bash
# Create fresh project
ibmcloud ce project create --name cx-procurement-fresh

# Select new project
ibmcloud ce project select --name cx-procurement-fresh

# Deploy
./deploy-code-engine.sh
```

#### Solution 5: Test Locally First
```bash
# Test container locally to verify it works
./test-dashboard-container.sh

# If local test passes, the issue is definitely IBM Cloud
# Try solutions 1-4 above
```

#### Solution 6: Use IBM Cloud Console
Sometimes the CLI fails but the web console works:

1. Go to https://cloud.ibm.com/codeengine/projects
2. Select your project
3. Click "Applications" → "Create"
4. Fill in:
   - **Name**: cx-procurement-data
   - **Image**: us.icr.io/your-namespace/cx-procurement-data:latest
   - **Port**: 8080
   - **Registry secret**: icr-secret
5. Add environment variables in "Environment variables" section
6. Click "Create"

### Workaround: Deploy to Different Platform

If IBM Code Engine continues to fail, you can deploy to:

#### Option A: IBM Cloud Kubernetes Service (IKS)
```bash
# Create Kubernetes deployment
kubectl create deployment cx-procurement --image=us.icr.io/your-namespace/cx-procurement-data:latest
kubectl expose deployment cx-procurement --type=LoadBalancer --port=8080
```

#### Option B: IBM Cloud Foundry
```bash
# Push to Cloud Foundry
ibmcloud cf push cx-procurement -o us.icr.io/your-namespace/cx-procurement-data:latest
```

#### Option C: Local Podman/Docker
```bash
# Run locally with Podman
./test-dashboard-container.sh

# Keep running and access at http://localhost:8080
```

### Prevention

To avoid this issue in the future:

1. **Regular Cleanup**: Delete unused applications/jobs
2. **Monitor Quotas**: Check resource usage regularly
3. **Use Stable Regions**: Prefer us-south or us-east
4. **Keep Backups**: Save working deployment configurations
5. **Test Locally**: Always test containers locally first

### Getting Help

If none of these solutions work:

1. **IBM Support**: Open a ticket at https://cloud.ibm.com/unifiedsupport/cases/add
2. **IBM Cloud Slack**: Join #code-engine channel
3. **Stack Overflow**: Tag questions with `ibm-cloud` and `code-engine`
4. **Check Status**: Monitor https://cloud.ibm.com/status for outages

### Known Issues

- **Issue**: "Revision failed" with no details
  - **Status**: Intermittent IBM Cloud service issue
  - **Workaround**: Delete and recreate, or use different region
  
- **Issue**: Application stuck in "Deploying" state
  - **Status**: Known Code Engine bug
  - **Workaround**: Delete application and recreate

- **Issue**: Registry secret not found
  - **Status**: Fixed in our deployment script
  - **Solution**: Script now auto-creates registry secret

### Contact

For project-specific issues, check:
- [`README.md`](README.md) - Setup instructions
- [`DEPLOYMENT.md`](DEPLOYMENT.md) - Deployment guide
- [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) - Complete project reference