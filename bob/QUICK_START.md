# CEMEX Procurement System - Quick Start Guide

## 🚀 Get Started in 5 Minutes

This guide will help you quickly set up and run the CEMEX Procurement System locally or with Podman.

## Prerequisites Check

```bash
# Check Python version (need 3.11+)
python3 --version

# Check Podman (if using containers)
podman --version

# Check if you're in the right directory
pwd
# Should show: /Users/sabo/Desktop/cemex-procurement
```

## Option 1: Local Development (Recommended for Development)

### Step 1: Create Missing Application Files

The setup guides reference files that need to be created. Run these commands:

```bash
# Navigate to project directory
cd ~/Desktop/cemex-procurement

# Create run.py (application entry point)
cat > run.py << 'EOF'
"""
CEMEX Procurement Management System - Application Entry Point
"""
from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=True)
EOF

# Create app/__init__.py (Flask app factory)
cat > app/__init__.py << 'EOF'
"""
Flask application factory
"""
from flask import Flask
from flask_cors import CORS
from app.config import get_config
from app.database import init_db

def create_app():
    app = Flask(__name__)
    config = get_config()
    app.config.from_object(config)
    
    CORS(app, resources={r"/api/*": {"origins": config.CORS_ORIGINS}})
    init_db(app)
    
    @app.route('/health')
    def health():
        return {'status': 'healthy', 'service': 'CEMEX Procurement API'}, 200
    
    @app.route('/')
    def index():
        return {
            'message': 'CEMEX Procurement Management System API',
            'version': '1.0.0',
            'status': 'running'
        }, 200
    
    return app
EOF
```

### Step 2: Set Up Virtual Environment

```bash
# Create virtual environment
# python3 -m venv venv
uv venv -python 3.12

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Create .env file
cat > .env << 'EOF'
FLASK_ENV=development
SECRET_KEY=dev-secret-key-change-in-production
DB2_HOSTNAME=your-db2-hostname.cloud.ibm.com
DB2_PORT=50000
DB2_DATABASE=CEMEXDB
DB2_USERNAME=your-username
DB2_PASSWORD=your-password
CORS_ORIGINS=http://localhost:8080
EOF

# IMPORTANT: Edit .env with your actual DB2 credentials
nano .env  # or use: code .env
```

### Step 4: Initialize Database

```bash
# Connect to DB2 and run initialization script
# Option 1: Using DB2 CLI
db2 -tvf database/init_db2.sql

# Option 2: Using IBM Data Studio or DBeaver
# Open database/init_db2.sql and execute it
```

### Step 5: Run the Application

```bash
# Make sure virtual environment is activated
python run.py
```

You should see:
```
 * Running on http://0.0.0.0:8080
```

### Step 6: Test It

```bash
# In a new terminal
curl http://localhost:8080/health

# Expected: {"status":"healthy","service":"CEMEX Procurement API"}
```

## Option 2: Podman/Container (Recommended for Testing)

### Step 1: Create Container Files

```bash
cd ~/Desktop/cemex-procurement

# Create Dockerfile
cat > Dockerfile << 'EOF'
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y gcc g++ make wget unixodbc unixodbc-dev && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser
EXPOSE 8080
ENV PYTHONUNBUFFERED=1
ENV FLASK_ENV=production
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "4", "--timeout", "120", "run:app"]
EOF

# Create .dockerignore
cat > .dockerignore << 'EOF'
__pycache__/
*.py[cod]
venv/
.vscode/
.DS_Store
.git/
*.md
docs/
.env
.env.local
EOF

# Create .env.container
cat > .env.container << 'EOF'
FLASK_ENV=production
SECRET_KEY=change-this-in-production
DB2_HOSTNAME=your-db2-hostname.cloud.ibm.com
DB2_PORT=50000
DB2_DATABASE=CEMEXDB
DB2_USERNAME=your-username
DB2_PASSWORD=your-password
CORS_ORIGINS=*
EOF

# IMPORTANT: Edit .env.container with your DB2 credentials
nano .env.container  # or use: code .env.container
```

### Step 2: Create Application Files (Same as Local)

```bash
# Create run.py
cat > run.py << 'EOF'
from app import create_app
import os
app = create_app()
if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=True)
EOF

# Create app/__init__.py
cat > app/__init__.py << 'EOF'
from flask import Flask
from flask_cors import CORS
from app.config import get_config
from app.database import init_db

def create_app():
    app = Flask(__name__)
    config = get_config()
    app.config.from_object(config)
    CORS(app, resources={r"/api/*": {"origins": config.CORS_ORIGINS}})
    init_db(app)
    
    @app.route('/health')
    def health():
        return {'status': 'healthy', 'service': 'CEMEX Procurement API'}, 200
    
    @app.route('/')
    def index():
        return {'message': 'CEMEX Procurement Management System API', 'version': '1.0.0'}, 200
    
    return app
EOF
```

### Step 3: Build Container

```bash
podman build -t cemex-procurement:latest .
```

### Step 4: Run Container

```bash
podman run -d \
  --name cemex-procurement \
  --env-file .env.container \
  -p 8080:8080 \
  cemex-procurement:latest
```

### Step 5: Test It

```bash
# Check container is running
podman ps

# View logs
podman logs cemex-procurement

# Test endpoint
curl http://localhost:8080/health
```

## Common Commands

### Local Development

```bash
# Start app
source venv/bin/activate
python run.py

# Stop app
# Press CTRL+C

# Deactivate venv
deactivate
```

### Podman

```bash
# View logs
podman logs -f cemex-procurement

# Stop container
podman stop cemex-procurement

# Start container
podman start cemex-procurement

# Remove container
podman rm -f cemex-procurement

# Rebuild
podman build -t cemex-procurement:latest .
```

## Troubleshooting

### "Module not found" errors
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### "Cannot connect to DB2"
```bash
# Check .env file has correct credentials
cat .env

# Test DB2 connection
python -c "import ibm_db; print('DB2 driver loaded')"
```

### "Port 8080 already in use"
```bash
# Use different port
PORT=8081 python run.py

# Or for Podman
podman run -d --name cemex-procurement --env-file .env.container -p 8081:8080 cemex-procurement:latest
```

### Container won't start
```bash
# Check logs
podman logs cemex-procurement

# Remove and recreate
podman rm -f cemex-procurement
podman run -d --name cemex-procurement --env-file .env.container -p 8080:8080 cemex-procurement:latest
```

## Next Steps

1. ✅ Application is running
2. 📝 Review [`LOCAL_SETUP.md`](LOCAL_SETUP.md:1) for detailed local setup
3. 🐳 Review [`PODMAN_SETUP.md`](PODMAN_SETUP.md:1) for detailed container setup
4. 📚 Check [`docs/API_Reference.md`](docs/API_Reference.md:1) for API documentation
5. 🏗️ Start implementing API routes (see [`PROGRESS.md`](PROGRESS.md:1))

## File Checklist

Before running, ensure these files exist:

- [x] `requirements.txt` - Python dependencies
- [x] `app/config.py` - Configuration
- [x] `app/database.py` - Database connection
- [x] `app/models/` - All model files
- [x] `app/utils/` - Utility functions
- [x] `database/init_db2.sql` - Database schema
- [ ] `run.py` - **Create using commands above**
- [ ] `app/__init__.py` - **Create using commands above**
- [ ] `.env` - **Create and configure**
- [ ] `Dockerfile` - **Create if using Podman**
- [ ] `.env.container` - **Create if using Podman**

## Getting Help

- Review error messages carefully
- Check logs: `podman logs cemex-procurement` or terminal output
- Verify DB2 credentials in `.env` or `.env.container`
- Ensure all files are created correctly
- Check Python version: `python3 --version` (need 3.11+)

## Success Indicators

✅ Virtual environment activated (see `(venv)` in terminal)  
✅ Dependencies installed without errors  
✅ Application starts without errors  
✅ Health endpoint returns 200 OK  
✅ No error messages in logs  

## Quick Test Script

```bash
#!/bin/bash
echo "Testing CEMEX Procurement System..."
echo ""
echo "1. Testing health endpoint..."
curl -s http://localhost:8080/health | python3 -m json.tool
echo ""
echo "2. Testing root endpoint..."
curl -s http://localhost:8080/ | python3 -m json.tool
echo ""
echo "✅ If you see JSON responses above, the system is working!"
```

Save as `test.sh`, make executable with `chmod +x test.sh`, and run with `./test.sh`