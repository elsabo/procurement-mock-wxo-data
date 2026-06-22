# CEMEX Procurement System - DB2 Migration Guide

## Overview

This guide covers the complete migration from MySQL to IBM DB2, supporting both:
- **Local Development**: DB2 container on localhost:50000
- **Production**: IBM Cloud DB2 SaaS

## Migration Status

### ✅ Completed Phases

#### Phase 1: Dependencies & Configuration
- Updated `requirements.txt` with DB2 drivers
- Modified `app/config.py` for dual environment support
- Created environment configuration files

#### Phase 2: Database Schema
- Created `database/init_db2.sql` with 21 tables
- All table names converted to UPPERCASE
- Applied DB2-specific syntax conversions

#### Phase 3: Sample Data
- Created `database/sample_data_db2.sql`
- 150+ records across all entities
- Includes Purchase Request system data

#### Phase 4: Model Updates
- Updated all 11 model files to UPPERCASE table names
- Converted Enum types to String with CHECK constraints
- Updated all foreign key references

### 🔄 Current Phase

#### Phase 5: Local Testing (In Progress)

## Prerequisites

### 1. DB2 Container Setup (Local Development)

```bash
# Pull DB2 image
docker pull icr.io/db2_community/db2

# Run DB2 container
docker run -itd \
  --name db2server \
  --privileged=true \
  -p 50000:50000 \
  -e LICENSE=accept \
  -e DB2INST1_PASSWORD=password \
  -e DBNAME=cxprocdb \
  icr.io/db2_community/db2

# Wait for DB2 to start (may take 2-3 minutes)
docker logs -f db2server

# When you see "Setup has completed", DB2 is ready
```

### 2. Python Dependencies

```bash
# Install DB2 drivers
pip install ibm_db==3.2.3
pip install ibm_db_sa==0.4.0

# Or install all requirements
pip install -r requirements.txt
```

## Configuration

### Local Development (.env)

```env
# DB2 Local Container Configuration
DB2_HOST=localhost
DB2_PORT=50000
DB2_DATABASE=cxprocdb
DB2_USER=db2inst1
DB2_PASSWORD=password
DB2_SECURITY=

# Flask Configuration
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
```

### Production (.env.production)

```env
# IBM Cloud DB2 SaaS Configuration
DB2_HOST=b0aebb68-94fa-46ec-a1fc-1c999edb6187.c3n41cmd0nqnrk39u98g.databases.appdomain.cloud
DB2_PORT=31249
DB2_DATABASE=bludb
DB2_USER=yfd48029
DB2_PASSWORD=your-production-password
DB2_SECURITY=SSL
DB2_PROTOCOL=TCPIP

# Flask Configuration
FLASK_APP=run.py
FLASK_ENV=production
SECRET_KEY=your-production-secret-key
```

## Testing Steps

### Step 1: Test DB2 Connection

```bash
# Run connection test
python test_db2_local.py
```

This script will:
1. Verify environment configuration
2. Test IBM DB2 driver imports
3. Test Flask app configuration
4. Test database connection
5. Create tables from models
6. Test basic CRUD operations

### Step 2: Load Sample Data

```bash
# Load sample data into DB2
python load_sample_data.py
```

This script will:
1. Read `database/sample_data_db2.sql`
2. Parse SQL statements
3. Execute INSERT statements
4. Verify data was loaded

### Step 3: Start Application

```bash
# Start Flask application
python run.py
```

### Step 4: Test API Endpoints

```bash
# Test locations endpoint
curl http://localhost:5000/api/locations

# Test users endpoint
curl http://localhost:5000/api/users

# Test purchase requests endpoint
curl http://localhost:5000/api/purchase-requests
```

### Step 5: Access Dashboard

Open browser: http://localhost:5000

## Key Differences: MySQL vs DB2

### 1. Table Names
- **MySQL**: lowercase (`location`, `user`, `vendor`)
- **DB2**: UPPERCASE (`LOCATION`, `USER`, `VENDOR`)

### 2. Auto-Increment
- **MySQL**: `INT AUTO_INCREMENT`
- **DB2**: `INTEGER GENERATED ALWAYS AS IDENTITY`

### 3. Enum Types
- **MySQL**: `ENUM('Office', 'Plant')`
- **DB2**: `VARCHAR(20)` with `CHECK (LOCATION_TYPE IN ('Office', 'Plant'))`

### 4. Text Fields
- **MySQL**: `TEXT`
- **DB2**: `CLOB`

### 5. Timestamps
- **MySQL**: `TIMESTAMP DEFAULT CURRENT_TIMESTAMP`
- **DB2**: `TIMESTAMP DEFAULT CURRENT TIMESTAMP`

### 6. Connection String
- **MySQL**: `mysql+pymysql://user:pass@host:port/db`
- **DB2**: `db2+ibm_db://user:pass@host:port/db`

## Troubleshooting

### Issue: Connection Refused

**Solution**: Ensure DB2 container is running
```bash
docker ps | grep db2server
docker logs db2server
```

### Issue: Authentication Failed

**Solution**: Verify credentials in `.env`
```bash
# Check environment variables
cat .env | grep DB2
```

### Issue: Table Not Found

**Solution**: Ensure tables are created
```bash
python test_db2_local.py
```

### Issue: Import Error (ibm_db)

**Solution**: Install DB2 drivers
```bash
pip install ibm_db ibm_db_sa
```

### Issue: SSL Connection Error (Production)

**Solution**: Ensure `DB2_SECURITY=SSL` is set in `.env.production`

## Database Schema

### Main Tables (11)
1. `LOCATION` - Plants and offices
2. `USER` - System users
3. `VENDOR` - Suppliers and service providers
4. `MATERIALS` - Materials catalog
5. `SERVICES` - Services catalog
6. `INVENTORY` - Material inventory at locations
7. `MAINTENANCEORDERS` - Maintenance work orders
8. `PURCHASEORDERS` - Purchase orders
9. `PURCHASEREQUESTS` - Purchase requests with multi-vendor quotes
10. `VOUCHERS` - Inventory vouchers with QR codes
11. `AGREEMENTS` - Location-material-service agreements

### Junction Tables (10)
1. `VENDORLOCATION` - Vendor-Location relationships
2. `SERVICEVENDOR` - Service-Vendor relationships
3. `MAINTENANCEORDERMATERIALS` - Maintenance order materials
4. `PURCHASEORDERMATERIALS` - Purchase order materials
5. `PURCHASEORDERSERVICES` - Purchase order services
6. `PURCHASEREQUESTVENDORS` - Purchase request vendor quotes
7. `PURCHASEREQUESTMATERIALS` - Purchase request materials
8. `PURCHASEREQUESTSERVICES` - Purchase request services
9. `AGREEMENTMATERIALS` - Agreement materials
10. `AGREEMENTSERVICES` - Agreement services

## API Endpoints

All 60+ endpoints remain unchanged. The API layer is database-agnostic thanks to SQLAlchemy.

### Example Endpoints
- `GET /api/locations` - List all locations
- `GET /api/users` - List all users
- `GET /api/purchase-requests` - List purchase requests
- `GET /api/purchase-requests/{id}/vendors` - Get vendor quotes
- `POST /api/purchase-requests` - Create purchase request
- `PUT /api/purchase-requests/{id}/vendors/{vendor_id}` - Update vendor quote

## Next Steps

1. ✅ Complete local testing (Phase 5)
2. ⏳ Test with IBM Cloud DB2 SaaS (Phase 6)
3. ⏳ Update deployment scripts (Phase 7)
4. ⏳ Update documentation (Phase 8)

## Support

For issues or questions:
1. Check this guide's Troubleshooting section
2. Review DB2 container logs: `docker logs db2server`
3. Verify environment configuration in `.env`
4. Test connection with `test_db2_local.py`

---

**Made with Bob** - DB2 Migration Guide