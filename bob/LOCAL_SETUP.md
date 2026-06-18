# CEMEX Procurement System - Local Development Setup

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.11+** - [Download Python](https://www.python.org/downloads/)
- **IBM DB2** - Access to an IBM DB2 database instance
- **Git** - For version control
- **VS Code** (optional) - Recommended IDE

## Step-by-Step Local Setup

### 1. Navigate to Project Directory

```bash
cd ~/Desktop/cemex-procurement
```

### 2. Create Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### 3. Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt
```

**Note**: Installing `ibm-db` may take several minutes as it compiles native extensions.

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```bash
touch .env
```

Add the following configuration (replace with your actual DB2 credentials):

```env
# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-in-production

# DB2 Database Configuration
DB2_HOSTNAME=your-db2-hostname.cloud.ibm.com
DB2_PORT=50000
DB2_DATABASE=CEMEXDB
DB2_USERNAME=your-username
DB2_PASSWORD=your-password
DB2_PROTOCOL=TCPIP

# CORS Configuration
CORS_ORIGINS=http://localhost:8080,http://127.0.0.1:8080
```

### 5. Initialize Database

Connect to your DB2 instance and run the initialization script:

```bash
# Option 1: Using DB2 Command Line
db2 -tvf database/init_db2.sql

# Option 2: Using IBM Data Studio or DBeaver
# Open database/init_db2.sql and execute it
```

This will:
- Create all 17 tables
- Set up foreign keys and constraints
- Create indexes for performance
- Insert sample data for testing

### 6. Create Missing Application Files

We need to create the Flask application entry point and routes. Let me create these files:

#### Create `run.py` (Application Entry Point)

```bash
cat > run.py << 'EOF'
"""
CEMEX Procurement Management System - Application Entry Point
"""
from app import create_app
import os

# Create Flask application
app = create_app()

if __name__ == '__main__':
    # Get port from environment or use default
    port = int(os.getenv('PORT', 8080))
    
    # Run the application
    app.run(
        host='0.0.0.0',
        port=port,
        debug=True
    )
EOF
```

#### Create `app/__init__.py` (Flask App Factory)

```bash
cat > app/__init__.py << 'EOF'
"""
Flask application factory
"""
from flask import Flask
from flask_cors import CORS
from app.config import get_config
from app.database import init_db

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Load configuration
    config = get_config()
    app.config.from_object(config)
    
    # Initialize CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": config.CORS_ORIGINS
        }
    })
    
    # Initialize database
    init_db(app)
    
    # Register blueprints (routes)
    # TODO: Register route blueprints here
    
    # Health check endpoint
    @app.route('/health')
    def health():
        return {'status': 'healthy', 'service': 'CEMEX Procurement API'}, 200
    
    @app.route('/')
    def index():
        return {
            'message': 'CEMEX Procurement Management System API',
            'version': '1.0.0',
            'endpoints': {
                'health': '/health',
                'api': '/api/*'
            }
        }, 200
    
    return app
EOF
```

### 7. Run the Application

```bash
# Make sure virtual environment is activated
python run.py
```

You should see output like:

```
 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment.
 * Running on http://0.0.0.0:8080
Press CTRL+C to quit
```

### 8. Test the Application

Open a new terminal and test the endpoints:

```bash
# Test health endpoint
curl http://localhost:8080/health

# Expected response:
# {"status":"healthy","service":"CEMEX Procurement API"}

# Test root endpoint
curl http://localhost:8080/

# Expected response:
# {"message":"CEMEX Procurement Management System API","version":"1.0.0",...}
```

### 9. Access in Browser

Open your browser and navigate to:
- http://localhost:8080 - API root
- http://localhost:8080/health - Health check

## Development Workflow

### Running the Application

```bash
# Activate virtual environment
source venv/bin/activate

# Run the application
python run.py
```

### Stopping the Application

Press `CTRL+C` in the terminal where the app is running.

### Deactivating Virtual Environment

```bash
deactivate
```

### Installing New Dependencies

```bash
# Install package
pip install package-name

# Update requirements.txt
pip freeze > requirements.txt
```

## Troubleshooting

### Issue: `ibm-db` Installation Fails

**Solution**: Install system dependencies first:

**macOS**:
```bash
brew install gcc
```

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get update
sudo apt-get install gcc python3-dev
```

### Issue: Cannot Connect to DB2

**Solution**: 
1. Verify DB2 credentials in `.env` file
2. Check network connectivity to DB2 host
3. Ensure DB2 port (50000) is accessible
4. Verify database name is correct

### Issue: Port 8080 Already in Use

**Solution**: Use a different port:
```bash
PORT=8081 python run.py
```

### Issue: Module Import Errors

**Solution**: 
1. Ensure virtual environment is activated
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Check Python version: `python --version` (should be 3.11+)

## Next Steps

1. **Implement API Routes** - Create CRUD endpoints for all entities
2. **Build Frontend** - Create HTML/CSS/JavaScript interface
3. **Add Tests** - Write unit and integration tests
4. **Deploy** - Follow PODMAN_SETUP.md for containerization

## Useful Commands

```bash
# Check Python version
python --version

# List installed packages
pip list

# Check if virtual environment is active
which python

# View application logs
# (Logs appear in terminal where app is running)

# Format code (if black is installed)
black app/

# Run linter (if pylint is installed)
pylint app/
```

## Project Structure

```
cemex-procurement/
├── venv/                   # Virtual environment (created)
├── .env                    # Environment variables (created)
├── run.py                  # Application entry point (created)
├── app/
│   ├── __init__.py        # Flask app factory (created)
│   ├── config.py          # Configuration
│   ├── database.py        # Database connection
│   ├── models/            # SQLAlchemy models
│   ├── routes/            # API endpoints (to be created)
│   └── utils/             # Utilities
├── database/
│   └── init_db2.sql       # Database initialization
└── requirements.txt       # Python dependencies
```

## Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [IBM DB2 Python Driver](https://github.com/ibmdb/python-ibmdb)
- [Python Virtual Environments](https://docs.python.org/3/tutorial/venv.html)