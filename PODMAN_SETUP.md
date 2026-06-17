# CEMEX Procurement System - Podman Setup & Testing

## Prerequisites

- **Podman** installed - [Install Podman](https://podman.io/getting-started/installation)
- **IBM DB2** - Access to an IBM DB2 database instance
- **Git** - For version control

## What is Podman?

Podman is a daemonless container engine for developing, managing, and running OCI Containers. It's a drop-in replacement for Docker and works with the same commands.

## Step-by-Step Podman Setup

### 1. Navigate to Project Directory

```bash
cd ~/Desktop/cemex-procurement
```

### 2. Create Dockerfile

Create a `Dockerfile` in the project root:

```bash
cat > Dockerfile << 'EOF'
# Use official Python runtime as base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies for IBM DB2
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    make \
    wget \
    unixodbc \
    unixodbc-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user for security
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8080

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV FLASK_ENV=production

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8080/health')" || exit 1

# Run the application
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "4", "--timeout", "120", "run:app"]
EOF
```

### 3. Create .dockerignore

```bash
cat > .dockerignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Git
.git/
.gitignore

# Documentation
*.md
docs/

# Environment
.env
.env.local

# Testing
.pytest_cache/
htmlcov/
.coverage

# Build
build/
dist/
*.egg-info/
EOF
```

### 4. Create Environment File for Container

```bash
cat > .env.container << 'EOF'
# Flask Configuration
FLASK_ENV=production
SECRET_KEY=change-this-in-production-use-random-string

# DB2 Database Configuration
DB2_HOSTNAME=your-db2-hostname.cloud.ibm.com
DB2_PORT=50000
DB2_DATABASE=CEMEXDB
DB2_USERNAME=your-username
DB2_PASSWORD=your-password
DB2_PROTOCOL=TCPIP

# CORS Configuration
CORS_ORIGINS=*
EOF
```

**Important**: Edit `.env.container` with your actual DB2 credentials!

### 5. Build the Container Image

```bash
# Build the image
podman build -t cemex-procurement:latest .

# This will take several minutes on first build
```

Expected output:
```
STEP 1/12: FROM python:3.11-slim
STEP 2/12: WORKDIR /app
...
STEP 12/12: CMD ["gunicorn", "--bind", "0.0.0.0:8080", ...]
COMMIT cemex-procurement:latest
Successfully tagged localhost/cemex-procurement:latest
```

### 6. Verify Image was Created

```bash
podman images

# You should see:
# REPOSITORY                    TAG         IMAGE ID      CREATED        SIZE
# localhost/cemex-procurement   latest      <image-id>    1 minute ago   XXX MB
```

### 7. Run the Container

```bash
# Run container with environment file
podman run -d \
  --name cemex-procurement \
  --env-file .env.container \
  -p 8080:8080 \
  cemex-procurement:latest

# Explanation:
# -d                    : Run in detached mode (background)
# --name                : Give container a name
# --env-file            : Load environment variables from file
# -p 8080:8080         : Map host port 8080 to container port 8080
# cemex-procurement:latest : Image to run
```

### 8. Check Container Status

```bash
# List running containers
podman ps

# You should see:
# CONTAINER ID  IMAGE                               COMMAND     CREATED        STATUS        PORTS                   NAMES
# <id>          localhost/cemex-procurement:latest  gunicorn... 1 minute ago   Up 1 minute   0.0.0.0:8080->8080/tcp  cemex-procurement
```

### 9. View Container Logs

```bash
# View logs
podman logs cemex-procurement

# Follow logs in real-time
podman logs -f cemex-procurement

# View last 50 lines
podman logs --tail 50 cemex-procurement
```

### 10. Test the Application

```bash
# Test health endpoint
curl http://localhost:8080/health

# Expected response:
# {"status":"healthy","service":"CEMEX Procurement API"}

# Test root endpoint
curl http://localhost:8080/

# Test in browser
open http://localhost:8080
```

## Container Management Commands

### Stop Container

```bash
podman stop cemex-procurement
```

### Start Container

```bash
podman start cemex-procurement
```

### Restart Container

```bash
podman restart cemex-procurement
```

### Remove Container

```bash
# Stop and remove
podman stop cemex-procurement
podman rm cemex-procurement
```

### Execute Commands Inside Container

```bash
# Open shell in running container
podman exec -it cemex-procurement /bin/bash

# Run Python command
podman exec cemex-procurement python -c "print('Hello from container')"

# Check Python version
podman exec cemex-procurement python --version
```

### View Container Resource Usage

```bash
# Real-time stats
podman stats cemex-procurement

# One-time stats
podman stats --no-stream cemex-procurement
```

## Advanced Podman Operations

### Build with Different Tag

```bash
podman build -t cemex-procurement:v1.0.0 .
```

### Run with Custom Port

```bash
podman run -d \
  --name cemex-procurement-8081 \
  --env-file .env.container \
  -p 8081:8080 \
  cemex-procurement:latest
```

### Run with Volume Mount (for development)

```bash
# Mount local code into container
podman run -d \
  --name cemex-procurement-dev \
  --env-file .env.container \
  -p 8080:8080 \
  -v $(pwd)/app:/app/app:Z \
  cemex-procurement:latest
```

### Inspect Container

```bash
# View detailed container information
podman inspect cemex-procurement

# View specific field
podman inspect --format='{{.State.Status}}' cemex-procurement
```

### Export Container Logs

```bash
# Save logs to file
podman logs cemex-procurement > container-logs.txt
```

## Podman Compose (Optional)

For more complex setups, create a `podman-compose.yml`:

```yaml
version: '3.8'

services:
  app:
    build: .
    container_name: cemex-procurement
    ports:
      - "8080:8080"
    env_file:
      - .env.container
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

Run with:
```bash
podman-compose up -d
```

## Troubleshooting

### Issue: Container Exits Immediately

**Solution**: Check logs for errors
```bash
podman logs cemex-procurement
```

Common causes:
- Missing environment variables
- Database connection failure
- Port already in use

### Issue: Cannot Connect to DB2 from Container

**Solution**: 
1. Verify DB2 hostname is accessible from container
2. Check firewall rules
3. Ensure DB2 credentials are correct in `.env.container`
4. Test connection:
```bash
podman exec cemex-procurement python -c "import ibm_db; print('DB2 driver loaded')"
```

### Issue: Port 8080 Already in Use

**Solution**: Use different port
```bash
podman run -d --name cemex-procurement --env-file .env.container -p 8081:8080 cemex-procurement:latest
```

### Issue: Build Fails on ibm-db Installation

**Solution**: The Dockerfile includes necessary system dependencies. If it still fails:
1. Check internet connection
2. Try building with `--no-cache`:
```bash
podman build --no-cache -t cemex-procurement:latest .
```

### Issue: Permission Denied Errors

**Solution**: Check SELinux context (on Linux):
```bash
# Add :Z flag to volume mounts
-v $(pwd)/app:/app/app:Z
```

## Performance Optimization

### Reduce Image Size

```bash
# Use multi-stage build (advanced)
# See Dockerfile.optimized for example
```

### Limit Container Resources

```bash
podman run -d \
  --name cemex-procurement \
  --env-file .env.container \
  -p 8080:8080 \
  --memory="512m" \
  --cpus="1.0" \
  cemex-procurement:latest
```

## Pushing to Registry (Optional)

### Tag for Registry

```bash
# For IBM Container Registry
podman tag cemex-procurement:latest us.icr.io/your-namespace/cemex-procurement:latest

# For Docker Hub
podman tag cemex-procurement:latest your-username/cemex-procurement:latest
```

### Push to Registry

```bash
# Login to registry
podman login us.icr.io

# Push image
podman push us.icr.io/your-namespace/cemex-procurement:latest
```

## Cleanup

### Remove All Stopped Containers

```bash
podman container prune
```

### Remove Unused Images

```bash
podman image prune
```

### Complete Cleanup

```bash
# Stop and remove container
podman stop cemex-procurement
podman rm cemex-procurement

# Remove image
podman rmi cemex-procurement:latest

# Remove all unused data
podman system prune -a
```

## Testing Checklist

- [ ] Container builds successfully
- [ ] Container starts without errors
- [ ] Health endpoint responds
- [ ] Application logs show no errors
- [ ] Can connect to DB2 from container
- [ ] API endpoints are accessible
- [ ] Container restarts properly
- [ ] Resource usage is acceptable

## Next Steps

1. **Deploy to IBM Code Engine** - Use the container image
2. **Set up CI/CD** - Automate builds and deployments
3. **Add Monitoring** - Implement logging and metrics
4. **Security Scan** - Scan image for vulnerabilities

## Useful Commands Reference

```bash
# Build
podman build -t cemex-procurement:latest .

# Run
podman run -d --name cemex-procurement --env-file .env.container -p 8080:8080 cemex-procurement:latest

# Logs
podman logs -f cemex-procurement

# Stop
podman stop cemex-procurement

# Start
podman start cemex-procurement

# Remove
podman rm -f cemex-procurement

# Shell access
podman exec -it cemex-procurement /bin/bash

# Stats
podman stats cemex-procurement
```

## Additional Resources

- [Podman Documentation](https://docs.podman.io/)
- [Podman vs Docker](https://docs.podman.io/en/latest/markdown/podman.1.html)
- [IBM Code Engine](https://cloud.ibm.com/docs/codeengine)
- [Container Best Practices](https://docs.docker.com/develop/dev-best-practices/)