# CEMEX Procurement System - MySQL Setup Guide

## Overview

This guide covers setting up the CEMEX Procurement System with MySQL database instead of DB2. This resolves Apple Silicon compatibility issues and provides a more straightforward setup process.

## Database Information

**Connection Details:**
- **Hostname:** na4.services.cloud.techzone.ibm.com
- **Port:** 24398
- **Database:** cx_procurement
- **Username:** root
- **Password:** password

## Prerequisites

- Python 3.12+
- Podman or Docker installed
- Access to the MySQL database (credentials provided above)

## Quick Start

### Option 1: Run with Podman (Recommended)

1. **Build the container:**
```bash
podman build -t cemex-procurement:latest .
```

2. **Run the container:**
```bash
podman run -d \
  --name cemex-procurement \
  --env-file .env.container \
  -p 8080:8080 \
  cemex-procurement:latest
```

3. **Check logs:**
```bash
podman logs -f cemex-procurement
```

4. **Test the application:**
```bash
curl http://localhost:8080/health
```

### Option 2: Local Development (macOS/Linux)

1. **Install dependencies:**
```bash
# Using uv (recommended)
uv pip install -r requirements.txt

# Or using pip
pip install -r requirements.txt
```

2. **Verify .env file:**
The `.env` file should already be configured with MySQL credentials:
```bash
cat .env
```

3. **Run the application:**
```bash
python run.py
```

4. **Test the application:**
```bash
curl http://localhost:8080/health
```

## Database Initialization

The database schema needs to be created in MySQL. You have two options:

### Option A: Using MySQL Client

1. **Connect to MySQL:**
```bash
mysql -h na4.services.cloud.techzone.ibm.com \
      -P 24398 \
      -u root \
      -p cx_procurement
# Enter password: password
```

2. **Run the initialization script:**
```bash
mysql -h na4.services.cloud.techzone.ibm.com \
      -P 24398 \
      -u root \
      -p cx_procurement < database/init_mysql.sql
```

### Option B: Using MySQL Workbench or DBeaver

1. Create a new connection with the credentials above
2. Open `database/init_mysql.sql`
3. Execute the script

## Database Schema

The MySQL schema includes:

### Core Tables (10)
1. **Location** - Plants and offices (6 sample locations)
2. **User** - System users (8 sample users)
3. **Vendor** - Suppliers (6 sample vendors)
4. **Materials** - Product catalog (6 sample materials)
5. **Services** - Service catalog (4 sample services)
6. **Inventory** - Stock management (8 sample inventory items)
7. **MaintenanceOrders** - Maintenance tracking (4 sample orders)
8. **PurchaseOrders** - Purchase requests (4 sample orders)
9. **Vouchers** - QR-coded vouchers (4 sample vouchers)
10. **Agreements** - Contracts (4 sample agreements)

### Junction Tables (7)
- VendorLocation
- ServiceVendor
- MaintenanceOrderMaterials
- PurchaseOrderMaterials
- PurchaseOrderServices
- AgreementMaterials
- AgreementServices

### Sample Data
- **Doubled from original:** All sample data has been doubled for better testing
- **Total records:** 50+ sample records across all tables
- **Realistic data:** Mexican locations, Spanish names, realistic scenarios

## Key Differences from DB2

### 1. Auto-increment Syntax
- **DB2:** `GENERATED ALWAYS AS IDENTITY`
- **MySQL:** `AUTO_INCREMENT`

### 2. Data Types
- **DB2:** `CLOB` → **MySQL:** `TEXT`
- **DB2:** `TIMESTAMP` → **MySQL:** `TIMESTAMP`
- **DB2:** `CHECK` constraints → **MySQL:** `ENUM` types

### 3. Reserved Words
- **MySQL:** `User` is a reserved word, so we use backticks: `` `User` ``

### 4. Foreign Key Checks
- MySQL requires explicit `SET FOREIGN_KEY_CHECKS = 0/1` for safe table drops

## Testing the Setup

### 1. Health Check
```bash
curl http://localhost:8080/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "CEMEX Procurement System",
  "version": "1.0.0"
}
```

### 2. Root Endpoint
```bash
curl http://localhost:8080/
```

### 3. Test Database Connection
```bash
# From within the container
podman exec cemex-procurement python -c "
from app import create_app
app = create_app()
with app.app_context():
    from app.database import db
    print('Database connection successful!')
"
```

## Troubleshooting

### Issue: Container fails to start

**Check logs:**
```bash
podman logs cemex-procurement
```

**Common causes:**
- Database connection failure
- Missing environment variables
- Port 8080 already in use

### Issue: Cannot connect to MySQL

**Verify connection:**
```bash
mysql -h na4.services.cloud.techzone.ibm.com -P 24398 -u root -p
```

**Check firewall:**
- Ensure port 24398 is accessible
- Check if VPN is required

### Issue: PyMySQL import error

**Reinstall dependencies:**
```bash
uv pip install --force-reinstall PyMySQL cryptography
```

### Issue: Port 8080 already in use

**Use different port:**
```bash
podman run -d \
  --name cemex-procurement \
  --env-file .env.container \
  -p 8081:8080 \
  cemex-procurement:latest
```

## Container Management

### View logs
```bash
podman logs -f cemex-procurement
```

### Stop container
```bash
podman stop cemex-procurement
```

### Start container
```bash
podman start cemex-procurement
```

### Restart container
```bash
podman restart cemex-procurement
```

### Remove container
```bash
podman stop cemex-procurement
podman rm cemex-procurement
```

### Rebuild and restart
```bash
podman stop cemex-procurement
podman rm cemex-procurement
podman build -t cemex-procurement:latest .
podman run -d --name cemex-procurement --env-file .env.container -p 8080:8080 cemex-procurement:latest
```

## API Endpoints

Once running, the following endpoints are available:

### Health & Info
- `GET /health` - Health check
- `GET /` - API information

### Future Endpoints (to be implemented)
- `/api/locations` - Location management
- `/api/users` - User management
- `/api/vendors` - Vendor management
- `/api/materials` - Material catalog
- `/api/services` - Service catalog
- `/api/inventory` - Inventory management
- `/api/maintenance-orders` - Maintenance tracking
- `/api/purchase-orders` - Purchase management
- `/api/vouchers` - Voucher management
- `/api/agreements` - Agreement management

## Development Workflow

### 1. Make code changes
Edit files in `app/` directory

### 2. Rebuild container
```bash
podman build -t cemex-procurement:latest .
```

### 3. Restart container
```bash
podman stop cemex-procurement
podman rm cemex-procurement
podman run -d --name cemex-procurement --env-file .env.container -p 8080:8080 cemex-procurement:latest
```

### 4. Check logs
```bash
podman logs -f cemex-procurement
```

## Production Deployment

For production deployment to IBM Code Engine:

1. **Tag the image:**
```bash
podman tag cemex-procurement:latest us.icr.io/your-namespace/cemex-procurement:latest
```

2. **Push to IBM Container Registry:**
```bash
podman login us.icr.io
podman push us.icr.io/your-namespace/cemex-procurement:latest
```

3. **Deploy to Code Engine:**
```bash
ibmcloud ce application create \
  --name cemex-procurement \
  --image us.icr.io/your-namespace/cemex-procurement:latest \
  --port 8080 \
  --env-from-secret mysql-credentials
```

## Next Steps

1. ✅ Database schema created
2. ✅ Sample data loaded (doubled)
3. ✅ Application configured for MySQL
4. ✅ Container setup complete
5. ⏳ Implement API routes (see `app/routes/`)
6. ⏳ Add authentication
7. ⏳ Create frontend interface
8. ⏳ Deploy to production

## Additional Resources

- [MySQL Documentation](https://dev.mysql.com/doc/)
- [PyMySQL Documentation](https://pymysql.readthedocs.io/)
- [Flask-SQLAlchemy Documentation](https://flask-sqlalchemy.palletsprojects.com/)
- [Podman Documentation](https://docs.podman.io/)

## Support

For issues or questions:
1. Check the logs: `podman logs cemex-procurement`
2. Verify database connection
3. Review this documentation
4. Check `PODMAN_SETUP.md` for additional container help

---

**Built with Bob - AI Assistant**  
**For CEMEX - Building Materials Company**  
**Date:** June 2026