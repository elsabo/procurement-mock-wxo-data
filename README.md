# CEMEX Procurement Management System

An API to simulate procurement records and transactions for CEMEX, a leading building materials company based in Mexico.
This API provides complete CRUD operations and transaction management for procurement activity including
- materials
- services
- inventory
- maintenance orders
- purchase orders
- and more.

## 🎯 Overview

This demo application simulates a complete procurement workflow with:
- **10 Core Entities**: User, Vendor, Materials, Services, Inventory, Location, Maintenance Orders, Purchase Orders, Vouchers, and Agreements
- **Full CRUD Operations**: Create, Read, Update, Delete for all entities
- **Carbon React Dashboard**: IBM Carbon Design System SPA (`frontend/`) — Flask serves it as static files and is otherwise a pure JSON API
- **Transaction Endpoints**: Specialized endpoints for complex business operations
- **QR Code Generation**: Automatic QR code generation for vouchers
- **DB2 Database**: Reliable and scalable DB2 database backend
- **REST API**: Complete RESTful API with JSON responses
- **IBM Code Engine Ready**: Containerized and ready for cloud deployment

## 📋 Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [API Documentation](#api-documentation)
- [Database Schema](#database-schema)
- [Deployment](#deployment)
- [Development](#development)
- [Testing](#testing)
- [Contributing](#contributing)

## ✨ Features

### Core Entities

1. **Users** - Employee management with roles and locations
2. **Vendors** - Supplier information and contact details
3. **Materials** - Product catalog with internal codes and units
4. **Services** - Service catalog with vendor associations
5. **Inventory** - Stock management with reorder points
6. **Locations** - Office and plant management
7. **Maintenance Orders** - Equipment maintenance tracking
8. **Purchase Orders** - Material and service procurement
9. **Vouchers** - Inventory vouchers with QR codes
10. **Agreements** - Location-material-service contracts

### Transaction Operations

- Create purchase orders for materials
- Create purchase orders for services
- List purchase orders by user
- List purchase orders by location/plant
- List maintenance orders by location/plant
- List maintenance orders by user
- Query inventory by location
- Create vouchers with automatic QR generation

### Key Capabilities

- ✅ JWT login (`/api/auth/login`) + API keys (`/api/apikeys`), gating an authenticated `/api/v2/*` mirror of the whole API
- ✅ Complete CRUD operations for all entities
- ✅ Advanced filtering and search
- ✅ Relationship management (one-to-many, many-to-many)
- ✅ Data validation and error handling
- ✅ QR code generation for vouchers
- ✅ Low stock detection
- ✅ Status tracking for orders
- ✅ Date range management
- ✅ Cost calculations
- ✅ Pagination support

## 🛠 Technology Stack

### Backend
- **Python 3.12** - Programming language
- **Flask 3.0.0** - Web framework
- **SQLAlchemy 2.0.23** - ORM
- **MySQL** - Database (PyMySQL connector)
- **Flask-CORS** - Cross-origin resource sharing
- **Gunicorn 21.2.0** - Production WSGI server

### Frontend
- **React 19 + TypeScript** - `frontend/`, built with Vite
- **@carbon/react** - IBM Carbon Design System components (UI Shell with Header/Navigation/Actions/SideNav, DataTable, Modal, etc.)
- **React Router** - Client-side routing (Flask serves the built SPA + a catch-all route)
- **@tanstack/react-query** - Server-state fetching, caching, and mutation invalidation
- **AuthContext + Login page** - JWT held in `localStorage`, gates the app behind `/api/auth/login`, calls `/api/v2/*` exclusively

### Additional Libraries
- **PyMySQL** - MySQL database connector
- **qrcode** - QR code generation
- **Pillow** - Image processing
- **python-dotenv** - Environment management

### Deployment
- **Gunicorn** - Production-grade WSGI HTTP server
- **Podman/Docker** - Containerization
- **IBM Code Engine** - Cloud platform
- **IBM Container Registry** - Image storage

## 📁 Project Structure

```
cemex-procurement/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration management
│   ├── database.py              # Database connection
│   ├── models/                  # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── location.py
│   │   ├── user.py
│   │   ├── vendor.py
│   │   ├── material.py
│   │   ├── service.py
│   │   ├── inventory.py
│   │   ├── maintenance_order.py
│   │   ├── purchase_order.py
│   │   ├── voucher.py
│   │   └── agreement.py
│   ├── routes/                  # API endpoints
│   │   ├── __init__.py
│   │   ├── locations.py
│   │   ├── users.py
│   │   ├── vendors.py
│   │   ├── materials.py
│   │   ├── services.py
│   │   ├── inventory.py
│   │   ├── maintenance_orders.py
│   │   ├── purchase_orders.py
│   │   ├── vouchers.py
│   │   ├── agreements.py
│   │   └── transactions.py
│   └── utils/                   # Utility functions
│       ├── __init__.py
│       ├── qr_generator.py
│       └── validators.py
├── frontend/                     # Carbon React SPA (Vite + TypeScript)
│   ├── src/
│   │   ├── api/                  # Fetch client + per-entity react-query hooks
│   │   ├── components/           # DataTablePage, EntityModal, RelationManager, StatusTag
│   │   ├── pages/                 # One page per entity + DashboardPage
│   │   └── App.tsx               # Carbon UI shell (Header/SideNav) + routes
│   ├── dist/                      # Build output — copied into the Docker image, not committed
│   └── package.json
├── database/
│   └── ...
├── docs/
│   └── ...
├── .dockerignore
├── .env.
├── .gitignore
├── Dockerfile                  # Multi-stage: Node builds frontend/, then Python runtime
├── requirements.txt           # Python dependencies
└── run.py                     # Application entry point
```

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- DB2 database instance
- pip (Python package manager)
- Podman (for containerization)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd cemex-procurement
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate       # On Windows: .venv\Scripts\activate
   ```
   Some Python installs (notably python.org/pyenv builds on macOS) create a venv without `pip`. If `pip` isn't found after activating, bootstrap it once with:
   ```bash
   python -m ensurepip --upgrade
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
      3 env files
      .env for Development
      .env.container for local podman deployment
      .env.production for Code Engine
   # Edit .env with your DB credentials
   

5. **Initialize database**
   # Deploy local DB2 podman container
   Make sure you have --rootful flag on podman
```bash
 podman machine set --rootful
```
   # Prepare env file
LICENSE=accept
DB2INSTANCE=db2inst1
DB2INST1_PASSWORD=<local_pwd>
DBNAME=testdb
BLU=false
ENABLE_ORACLE_COMPATIBILITY=false
UPDATEAVAIL=NO
TO_CREATE_SAMPLEDB=false
REPODB=false
IS_OSXFS=true
PERSISTENT_HOME=false
HADR_ENABLED=false
ETCD_ENDPOINT=
ETCD_USERNAME=
ETCD_PASSWORD=


   # Deploy container
```bash
podman run -h db2server \
--name db2server \
--platform linux/amd64 \
--privileged=true \
-p 50000:50000 \
--env-file .env_list \
-v db2_data:/database \
-d icr.io/db2_community/db2
```


   # Connect to container and create DB2 database:
```bash
podman exec -it db2server bash -c "su - db2inst1"


```
   # Once in the command line of the container manually create the database
```bash
db2start

db2 "CREATE DATABASE cxprocdb USING CODESET UTF-8 TERRITORY US COLLATE USING SYSTEM"
```

   # Connect an external database IDE nd connect to the local server

   Use localhost server listeining on port 50000 use user and password on env_lis
   
   The /database folder contains the scripts for DB creation and sample data 

6. **Run the application**
   ```bash
   python run.py
   ```

7. **Access the dashboard**
   ```
   http://localhost:8080
   ```
   Flask serves the pre-built Carbon React SPA from `frontend/dist`. If that folder doesn't exist yet (fresh clone), build it first — see step 8.

8. **(Optional) Build or develop the frontend**
   ```bash
   cd frontend
   npm install
   npm run build   # production build -> served by Flask at http://localhost:8080
   # or, for live-reload development against the Flask API above:
   npm run dev      # Vite dev server at http://localhost:5173, proxies /api to :8080
   ```

## 📚 API Documentation

### Base URL
```
http://localhost:8080/api
```

### Response Format
All endpoints return JSON in this format:
```json
{
  "success": true|false,
  "data": {...}|[...],
  "error": "error message (if success=false)",
  "count": number (for list endpoints)
}
```

### Status Codes
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `404` - Not Found
- `500` - Server Error
- `501` - Not Implemented

### Core Endpoints

#### Locations
- `GET /api/locations` - List all locations
- `GET /api/locations/<id>` - Get location by ID
- `POST /api/locations` - Create location
- `PUT /api/locations/<id>` - Update location
- `DELETE /api/locations/<id>` - Delete location

#### Users
- `GET /api/users` - List all users
- `GET /api/users/<id>` - Get user by ID
- `POST /api/users` - Create user
- `PUT /api/users/<id>` - Update user
- `DELETE /api/users/<id>` - Delete user

#### Materials
- `GET /api/materials` - List all materials
- `GET /api/materials/<id>` - Get material by ID
- `POST /api/materials` - Create material
- `PUT /api/materials/<id>` - Update material
- `DELETE /api/materials/<id>` - Delete material
- `GET /api/materials/by-vendor/<vendor_id>` - Get materials by vendor

#### Services
- `GET /api/services` - List all services
- `GET /api/services/<id>` - Get service by ID
- `POST /api/services` - Create service
- `PUT /api/services/<id>` - Update service
- `DELETE /api/services/<id>` - Delete service
- `POST /api/services/<id>/vendors` - Add vendor to service
- `DELETE /api/services/<id>/vendors/<vendor_id>` - Remove vendor

#### Inventory
- `GET /api/inventory` - List all inventory
- `GET /api/inventory/<id>` - Get inventory item
- `POST /api/inventory` - Create inventory item
- `PUT /api/inventory/<id>` - Update inventory
- `POST /api/inventory/<id>/adjust` - Adjust quantity
- `DELETE /api/inventory/<id>` - Delete inventory
- `GET /api/inventory/low-stock` - Get low stock items

#### Purchase Orders
- `GET /api/purchase-orders` - List all purchase orders
- `GET /api/purchase-orders/<id>` - Get purchase order
- `POST /api/purchase-orders` - Create purchase order
- `PUT /api/purchase-orders/<id>` - Update purchase order
- `DELETE /api/purchase-orders/<id>` - Delete purchase order

#### Maintenance Orders
- `GET /api/maintenance-orders` - List all maintenance orders
- `GET /api/maintenance-orders/<id>` - Get maintenance order
- `POST /api/maintenance-orders` - Create maintenance order
- `PUT /api/maintenance-orders/<id>` - Update maintenance order
- `DELETE /api/maintenance-orders/<id>` - Delete maintenance order
- `POST /api/maintenance-orders/<id>/materials` - Add material
- `DELETE /api/maintenance-orders/<id>/materials/<material_id>` - Remove material

#### Vouchers
- `GET /api/vouchers` - List all vouchers
- `GET /api/vouchers/<id>` - Get voucher
- `POST /api/vouchers` - Create voucher
- `PUT /api/vouchers/<id>` - Update voucher
- `DELETE /api/vouchers/<id>` - Delete voucher
- `GET /api/vouchers/<id>/qr-code` - Get QR code image
- `POST /api/vouchers/<id>/use` - Mark voucher as used

#### Agreements
- `GET /api/agreements` - List all agreements
- `GET /api/agreements/<id>` - Get agreement
- `POST /api/agreements` - Create agreement
- `PUT /api/agreements/<id>` - Update agreement
- `DELETE /api/agreements/<id>` - Delete agreement
- `POST /api/agreements/<id>/materials` - Add material
- `POST /api/agreements/<id>/services` - Add service

### Transaction Endpoints

- `POST /api/transactions/purchase-orders/materials` - Create material PO
- `POST /api/transactions/purchase-orders/services` - Create service PO
- `GET /api/transactions/purchase-orders/user/<user_id>` - List POs by user
- `GET /api/transactions/purchase-orders/location/<location_id>` - List POs by location
- `GET /api/transactions/maintenance-orders/location/<location_id>` - List MOs by location
- `GET /api/transactions/maintenance-orders/user/<user_id>` - List MOs by user
- `GET /api/transactions/inventory/location/<location_id>` - Query inventory by location
- `POST /api/transactions/vouchers/create` - Create voucher with auto QR

### Example Requests

#### Create a Location
```bash
curl -X POST http://localhost:8080/api/locations \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Monterrey Plant",
    "location_type": "Plant",
    "address": "Av. Industrial 123, Monterrey, NL",
    "city": "Monterrey",
    "state": "Nuevo León",
    "country": "Mexico",
    "postal_code": "64000"
  }'
```

#### Create a Material Purchase Order
```bash
curl -X POST http://localhost:8080/api/transactions/purchase-orders/materials \
  -H "Content-Type: application/json" \
  -d '{
    "requestor_id": 1,
    "location_id": 1,
    "request_date": "2024-01-15",
    "materials": [
      {
        "material_id": 1,
        "quantity": 100,
        "unit_cost": 25.50
      }
    ]
  }'
```

## 🗄 Database Schema

The system uses 18 tables with the following relationships:

### Core Tables
- `location` - Offices and plants
- `user` - System users (includes `salt`/`upassword` for login — see "Authentication" below)
- `apikeys` - Service-level API keys for `/api/v2/*` access (`/api/apikeys`)
- `vendor` - Suppliers
- `materials` - Product catalog
- `services` - Service catalog
- `inventory` - Stock levels
- `maintenanceorders` - Maintenance work
- `purchaseorders` - Purchase requests
- `vouchers` - Inventory vouchers
- `agreements` - Contracts

### 🔐 Authentication

- `users.salt` / `users.upassword` — per-user salt + PBKDF2-HMAC-SHA256 password hash, both empty until first login (`POST /api/auth/login` bootstraps the password on that first call)
- `apikeys` table (`apikey_id`, `name`, `apikey`, `expiration_date`, `created_at`, `updated_at`) — bare service-level credentials, not tied to a user
- JWT (RS256, `app/secrets/{private,public}.pem`) and API keys both grant access to `/api/v2/*`, an authenticated mirror of the entire API. The original `/api/*` routes remain open and unauthenticated on purpose — existing consumers like `mcp_server` keep working unchanged while the SPA migrates over `/api/v2`.

### Junction Tables
- `servicevendor` - Service-Vendor relationships
- `maintenanceordermaterials` - MO-Material relationships
- `purchaseordermaterials` - PO-Material relationships
- `purchaseorderservices` - PO-Service relationships
- `agreementmaterials` - Agreement-Material relationships
- `agreementservices` - Agreement-Service relationships

See [`database/init_db2.sql`](database/init_db2.sql) for complete schema.

## 🚢 Deployment

### Local Podman

```bash
# Run image
./test-container.sh
```

### IBM Code Engine

See [`bob/CODE_ENGINE_DEPLOYMENT.md`](bob/CODE_ENGINE_DEPLOYMENT.md) for complete deployment instructions.
Quick deployment:
```bash
./deploy-code-engine.sh
```


### ⚠️ Apple Silicon (M1/M2/M3) Users

⚠️ Apple Silicon (M1/M2/M3) Users

**CRITICAL**: The deployment script automatically handles architecture compatibility:
- Make sure local podman leverages Rosetta 
- Builds for **AMD64** (Code Engine) even on **ARM64** (Apple Silicon)
- Uses `podman build --arch amd64` flag (lines 91 & 115 in [`deploy-code-engine.sh`](deploy-code-engine.sh:91))
- No manual intervention needed

If you encounter "Revision failed" errors, see [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) for solutions.
**Note**: The dashboard is automatically included in the container and will be accessible at the root URL (`/`) when deployed.

## 💻 Development

### Setup Development Environment

1. Follow Quick Start instructions
2. Set `FLASK_ENV=development` in `.env`
3. Enable debug mode in `run.py`

### Code Structure

- **Models** - SQLAlchemy ORM models in `app/models/`
- **Routes** - API endpoints in `app/routes/`
- **Utils** - Helper functions in `app/utils/`
- **Config** - Configuration in `app/config.py`

### Adding New Endpoints

1. Create route file in `app/routes/`
2. Define blueprint and endpoints
3. Register blueprint in `app/__init__.py`
4. Update documentation

## 🧪 Testing

### Automated endpoint tests

[`test_all_api_endpoints.py`](test_all_api_endpoints.py) exercises every entity's CRUD, filters, and the authentication flow (JWT login + bootstrap, API-key CRUD/validate, `/api/v2/*` with and without valid credentials) against a running instance:

```bash
# with the app running locally (python run.py, defaults to http://localhost:8080)
python test_all_api_endpoints.py
```

Prints a pass/fail line per endpoint and a summary (currently 86/86 passing). Exits non-zero if anything fails, so it's CI-friendly.

### Using Postman / Insomnia

Import the API endpoints and test interactively. For authenticated `/api/v2/*` routes, first call `POST /api/auth/login` to get a token, then set `Authorization: Bearer <token>` (or `X-API-Key: <key>` from `/api/apikeys`) on subsequent requests.

## 📊 Statistics

- **Total Lines of Code**: ~4,500+
- **API Endpoints**: 100+
- **Database Tables**: 18
- **Entities**: 10
- **Transaction Endpoints**: 7
- **Development Time**: Completed in single session

## 🤝 Contributing

This is a demo project for CEMEX. For production use:

1. ~~Add authentication/authorization~~ — done: JWT + API keys gating `/api/v2/*` (see "Authentication" above)
2. Implement comprehensive testing
3. Add API rate limiting (including per-API-key limits)
4. Enhance error handling
5. Add logging and monitoring
6. Implement caching
7. Add API documentation (Swagger/OpenAPI)

## 📝 License

This is a demonstration project created for CEMEX.

## 👥 Authors
Sabo - sabo@cemex.com assisted by IBM Bob 

## 🙏 Acknowledgments

- CEMEX for the project requirements
- IBM for Code Engine platform
- DB2 community for excellent database
- Flask community for excellent documentation

---

**For more information:**
- System Plan: [`docs/CEMEX_Procurement_System_Plan.md`](docs/CEMEX_Procurement_System_Plan.md)
- Database Schema: [`database/init_db2.sql`](database/init_db2.sql)
- API Reference: [`docs\API_Complete_Reference.md`](docs/API_Complete_Reference.md)
