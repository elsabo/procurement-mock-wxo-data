# DB2 Quick Start Guide

## 🚀 Quick Setup (5 minutes)

### 1. Start DB2 Container
```bash
docker run -itd --name db2server --privileged=true \
  -p 50000:50000 \
  -e LICENSE=accept \
  -e DB2INST1_PASSWORD=password \
  -e DBNAME=cxprocdb \
  icr.io/db2_community/db2

# Wait 2-3 minutes for DB2 to initialize
docker logs -f db2server
# Press Ctrl+C when you see "Setup has completed"
```

### 2. Install Python Dependencies
```bash
pip install ibm_db==3.2.3 ibm_db_sa==0.4.0
# Or: pip install -r requirements.txt
```

### 3. Configure Environment
```bash
# .env file is already configured for local DB2
cat .env
```

### 4. Test & Load Data
```bash
# Test connection and create tables
python test_db2_local.py

# Load sample data (150+ records)
python load_sample_data.py
```

### 5. Start Application
```bash
python run.py
```

### 6. Verify
- **API**: http://localhost:5000/api/locations
- **Dashboard**: http://localhost:5000
- **Health**: http://localhost:5000/health

## 📊 What's Included

### Database
- **21 Tables**: 11 main entities + 10 junction tables
- **150+ Records**: Complete sample data across all entities
- **Purchase Requests**: 18 requests with 44 vendor quotes

### API
- **60+ Endpoints**: Full REST API
- **11 Resources**: All CRUD operations
- **Multi-vendor Quotes**: Purchase request system

### Dashboard
- **HTMX Interface**: Real-time updates
- **11 Data Tables**: All entities viewable
- **Search & Filter**: Advanced data exploration

## 🔧 Common Commands

```bash
# Check DB2 container status
docker ps | grep db2server

# View DB2 logs
docker logs db2server

# Stop DB2 container
docker stop db2server

# Start DB2 container
docker start db2server

# Remove DB2 container
docker rm -f db2server

# Test connection
python test_db2_local.py

# Reload data
python load_sample_data.py

# Start app
python run.py
```

## 📝 Key Files

| File | Purpose |
|------|---------|
| `database/init_db2.sql` | DB2 schema (21 tables) |
| `database/sample_data_db2.sql` | Sample data (150+ records) |
| `test_db2_local.py` | Connection & CRUD tests |
| `load_sample_data.py` | Data loader script |
| `.env` | Local DB2 configuration |
| `.env.production` | IBM Cloud DB2 config |
| `DB2_MIGRATION_GUIDE.md` | Complete documentation |

## 🎯 Quick Tests

```bash
# Test locations
curl http://localhost:5000/api/locations

# Test users
curl http://localhost:5000/api/users

# Test purchase requests
curl http://localhost:5000/api/purchase-requests

# Test vendor quotes
curl http://localhost:5000/api/purchase-requests/1/vendors
```

## 🐛 Troubleshooting

### Connection Refused
```bash
# Ensure DB2 is running
docker ps | grep db2server
docker logs db2server
```

### Authentication Failed
```bash
# Check credentials
cat .env | grep DB2
```

### Import Error
```bash
# Install DB2 drivers
pip install ibm_db ibm_db_sa
```

## 📚 Full Documentation

See [`DB2_MIGRATION_GUIDE.md`](DB2_MIGRATION_GUIDE.md) for:
- Complete setup instructions
- Configuration details
- Troubleshooting guide
- Schema documentation
- API reference

---

**Ready to go!** 🎉