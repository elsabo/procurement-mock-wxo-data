# CEMEX Procurement Management System - Project Context

**Last Updated**: 2026-06-19
**Status**: Production Ready with Enhanced Features
**Version**: 1.1.0

---

## 📋 Project Overview

### Purpose
A complete procurement management system for CEMEX (Mexican building materials company) that manages vendors, materials, services, inventory, maintenance orders, purchase orders, purchase requests, vouchers, and agreements across multiple locations.

### Key Features
- **Web Dashboard**: HTMX-powered UI with CEMEX brand styling
- **REST API**: Complete CRUD operations for 11 core entities (60+ endpoints)
- **Purchase Request System**: Multi-vendor quote comparison and approval workflow
- **Material Pictures**: Image URL support for materials catalog
- **User-Specific Endpoints**: Personalized data retrieval with filtering and pagination
- **QR Code System**: Voucher generation and validation
- **Real-time Inventory**: Low-stock alerts and tracking
- **Workflow Management**: Maintenance and purchase order tracking

---

## 🏗️ Technology Stack

### Backend
- **Python 3.12**
- **Flask 3.0.0** - Web framework with app factory pattern
- **SQLAlchemy 2.0.23** - ORM with type hints
- **PyMySQL** - MySQL database connector
- **Flask-CORS** - Cross-origin resource sharing
- **Gunicorn 21.2.0** - Production WSGI server with custom configuration

### Frontend
- **HTMX 1.9.10** - Dynamic content loading
- **Montserrat Font** - CEMEX brand typography
- **Custom CSS** - CEMEX design system implementation

### Database
- **MySQL** - Hosted on IBM Cloud TechZone
- **Host**: `na4.services.cloud.techzone.ibm.com:24398`
- **Database**: `cx_procurement`
- **Schema**: 21 tables (11 main + 10 junction tables)
- **Character Set**: utf8mb4 with utf8mb4_unicode_ci collation
- **Migrations**: Incremental SQL scripts in `database/migrations/`

### Deployment
- **WSGI Server**: Gunicorn with multi-worker configuration
- **Containerization**: Podman/Docker
- **Cloud Platform**: IBM Code Engine
- **Container Registry**: IBM Container Registry (ICR)

### Additional Libraries
- **qrcode** - QR code generation for vouchers
- **Pillow** - Image processing
- **python-dotenv** - Environment management

---

## 🗄️ Database Entities

### Core Entities (11 Total)

### 1. Location
**Purpose**: Track physical locations (plants, warehouses, offices, distribution centers)

**Fields**:
- `location_id` (PK)
- `name`, `location_type`, `address`, `city`, `state`, `country`
- `created_at`, `updated_at`

**Relationships**: Users, Inventory, Maintenance Orders, Purchase Orders, Agreements

### 2. User
**Purpose**: System users with role-based access and manager hierarchies

**Fields**:
- `user_id` (PK)
- `name`, `role`
- `manager_id` (FK → User), `location_id` (FK → Location)
- `created_at`, `updated_at`

**Relationships**: Manager (self-referential), Location, Maintenance Orders, Purchase Orders, Purchase Requests, Vouchers

**New User-Specific Endpoints** (v1.1.0):
- GET /api/users/{id}/maintenance-orders/requested
- GET /api/users/{id}/maintenance-orders/assigned
- GET /api/users/{id}/purchase-orders
- GET /api/users/{id}/vouchers
- GET /api/users/{id}/purchase-requests

### 3. Vendor
**Purpose**: Supplier information and location associations

**Fields**:
- `vendor_id` (PK)
- `vendor_name`, `contact_name`, `contact_email`, `contact_phone`, `address`
- `created_at`, `updated_at`

**Relationships**: Materials, Services, Locations (many-to-many)

### 4. Material
**Purpose**: Material catalog with specifications, vendor tracking, and image support

**Fields**:
- `material_id` (PK)
- `internal_code` (unique), `picture_url` (NEW in v1.1.0), `short_description`, `long_description`, `unit_of_measure`
- `vendor_id` (FK → Vendor)
- `created_at`, `updated_at`

**Relationships**: Vendor, Inventory, Purchase Orders, Purchase Requests, Maintenance Orders, Agreements

**Enhancement** (v1.1.0): Added `picture_url` field for material images

### 5. Service
**Purpose**: Service offerings catalog

**Fields**:
- `service_id` (PK)
- `short_description`, `long_description`
- `created_at`, `updated_at`

**Relationships**: Vendors (many-to-many), Purchase Orders, Agreements

### 6. Inventory
**Purpose**: Real-time material inventory tracking with reorder alerts

**Fields**:
- `inventory_id` (PK)
- `material_id` (FK → Material), `location_id` (FK → Location)
- `quantity`, `reorder_point`
- `last_updated`

**Relationships**: Material, Location, Vouchers

**Business Logic**: Alert when `quantity < reorder_point`

### 7. Maintenance Order
**Purpose**: Equipment maintenance workflow management

**Fields**:
- `maintenance_order_id` (PK)
- `order_name`, `short_description`, `long_description`, `equipment_name`
- `requestor_id` (FK → User), `assigned_to_id` (FK → User), `location_id` (FK → Location)
- `request_date`, `execution_date`, `status`
- `created_at`, `updated_at`

**Statuses**: Pending, In Progress, Completed, Cancelled

**Relationships**: Requestor, Assigned User, Location, Materials (many-to-many)

### 8. Purchase Order
**Purpose**: Material and service procurement tracking

**Fields**:
- `purchase_order_id` (PK)
- `requestor_id` (FK → User), `location_id` (FK → Location)
- `order_type` (Material/Service), `request_date`, `fulfillment_date`
- `total_cost`, `status`
- `created_at`, `updated_at`

**Statuses**: Pending, Approved, Fulfilled, Cancelled

**Relationships**: Requestor, Location, Materials (many-to-many), Services (many-to-many)

### 9. Voucher
**Purpose**: QR code-based voucher generation and validation

**Fields**:
- `voucher_id` (PK)
- `qr_code` (unique), `recipient_id` (FK → User), `inventory_id` (FK → Inventory)
- `issue_date`, `expiry_date`, `status`
- `created_at`, `updated_at`

**Statuses**: Active, Used, Expired

**Relationships**: Recipient, Inventory

**Business Logic**: Auto-generate QR code on creation

### 10. Agreement
**Purpose**: Contract and agreement lifecycle tracking

**Fields**:
- `agreement_id` (PK)
- `agreement_name`, `location_id` (FK → Location)
- `start_date`, `end_date`, `status`
- `created_at`, `updated_at`

**Statuses**: Active, Expired, Terminated

**Relationships**: Location, Materials (many-to-many), Services (many-to-many)

### 11. Purchase Request (NEW in v1.1.0)
**Purpose**: Pre-procurement phase with multi-vendor quote comparison and approval workflow

**Fields**:
- `purchase_request_id` (PK)
- `requestor_id` (FK → User), `request_type` (Material/Service)
- `title`, `description`, `justification`
- `estimated_budget`, `required_by_date`
- `status` (Draft, Pending Quotes, Quotes Received, Approved, Rejected, Converted)
- `created_at`, `updated_at`

**Statuses**: Draft → Pending Quotes → Quotes Received → Approved/Rejected → Converted (to PO)

**Relationships**:
- Requestor (User)
- Materials (many-to-many via purchaserequestmaterials)
- Services (many-to-many via purchaserequestservices)
- Vendors (many-to-many via purchaserequestvendors with quote tracking)

**Junction Tables**:
- `purchaserequestmaterials`: Links requests to materials with quantities
- `purchaserequestservices`: Links requests to services with descriptions
- `purchaserequestvendors`: Tracks vendor quotes with status, price, date, and notes

**Business Logic**:
- Multi-vendor quote comparison
- Quote status tracking (Pending, Received, Selected, Declined)
- Approval workflow
- Automatic conversion to Purchase Order with selected vendor

---

## 🔌 API Endpoints (60+ Total)

### Base URL
- **Local**: `http://localhost:8080`
- **Production**: `https://your-app.us-south.codeengine.appdomain.cloud`

### System Endpoints

#### Health Check
```
GET /health
```
**Purpose**: Container health monitoring  
**Response**: `{"status": "healthy", "service": "CEMEX Procurement System", "version": "1.0.0"}`

#### Dashboard Statistics
```
GET /api/stats
```
**Purpose**: Real-time system metrics for dashboard  
**Response**: Counts for all entities, active items, low stock alerts

### Location Endpoints (`/api/locations`)

```
GET    /api/locations              # List all locations (filter: ?location_type=Plant&city=Monterrey)
GET    /api/locations/<id>         # Get single location
POST   /api/locations              # Create location
PUT    /api/locations/<id>         # Update location
DELETE /api/locations/<id>         # Delete location
```

### User Endpoints (`/api/users`)

```
GET    /api/users                  # List all users (filter: ?role=Manager)
GET    /api/users/<id>             # Get single user
POST   /api/users                  # Create user
PUT    /api/users/<id>             # Update user
DELETE /api/users/<id>             # Delete user
GET    /api/users/<id>/subordinates # Get user's subordinates
```

### Vendor Endpoints (`/api/vendors`)

```
GET    /api/vendors                # List all vendors
GET    /api/vendors/<id>           # Get single vendor
POST   /api/vendors                # Create vendor
PUT    /api/vendors/<id>           # Update vendor
DELETE /api/vendors/<id>           # Delete vendor
POST   /api/vendors/<id>/locations # Associate vendor with location
DELETE /api/vendors/<id>/locations/<location_id> # Remove association
```

### Material Endpoints (`/api/materials`)

```
GET    /api/materials              # List all materials (filter: ?vendor_id=1)
GET    /api/materials/<id>         # Get single material
POST   /api/materials              # Create material
PUT    /api/materials/<id>         # Update material
DELETE /api/materials/<id>         # Delete material
GET    /api/materials/code/<code>  # Get material by internal code
```

### Service Endpoints (`/api/services`)

```
GET    /api/services               # List all services
GET    /api/services/<id>          # Get single service
POST   /api/services               # Create service
PUT    /api/services/<id>          # Update service
DELETE /api/services/<id>          # Delete service
POST   /api/services/<id>/vendors  # Associate service with vendor
DELETE /api/services/<id>/vendors/<vendor_id> # Remove association
```

### Inventory Endpoints (`/api/inventory`)

```
GET    /api/inventory              # List all inventory items
GET    /api/inventory/<id>         # Get single inventory item
POST   /api/inventory              # Create inventory item
PUT    /api/inventory/<id>         # Update inventory item
DELETE /api/inventory/<id>         # Delete inventory item
GET    /api/inventory/low-stock    # Get items below reorder point
```

### Maintenance Order Endpoints (`/api/maintenance-orders`)

```
GET    /api/maintenance-orders     # List all orders (filter: ?status=Pending)
GET    /api/maintenance-orders/<id> # Get single order
POST   /api/maintenance-orders     # Create order
PUT    /api/maintenance-orders/<id> # Update order
DELETE /api/maintenance-orders/<id> # Delete order
POST   /api/maintenance-orders/<id>/materials # Add material to order
DELETE /api/maintenance-orders/<id>/materials/<material_id> # Remove material
```

### Purchase Order Endpoints (`/api/purchase-orders`)

```
GET    /api/purchase-orders        # List all orders (filter: ?status=Approved)
GET    /api/purchase-orders/<id>   # Get single order
POST   /api/purchase-orders        # Create order
PUT    /api/purchase-orders/<id>   # Update order
DELETE /api/purchase-orders/<id>   # Delete order
POST   /api/purchase-orders/<id>/materials # Add material to order
POST   /api/purchase-orders/<id>/services  # Add service to order
```

### Voucher Endpoints (`/api/vouchers`)

```
GET    /api/vouchers               # List all vouchers (filter: ?status=Active)
GET    /api/vouchers/<id>          # Get single voucher
POST   /api/vouchers               # Create voucher (auto-generates QR code)
PUT    /api/vouchers/<id>          # Update voucher
DELETE /api/vouchers/<id>          # Delete voucher
GET    /api/vouchers/qr/<qr_code>  # Lookup voucher by QR code
```

### Agreement Endpoints (`/api/agreements`)

```
GET    /api/agreements             # List all agreements (filter: ?status=Active)
GET    /api/agreements/<id>        # Get single agreement
POST   /api/agreements             # Create agreement
PUT    /api/agreements/<id>        # Update agreement
DELETE /api/agreements/<id>        # Delete agreement
POST   /api/agreements/<id>/materials # Add material to agreement
POST   /api/agreements/<id>/services  # Add service to agreement
```

### Purchase Request Endpoints (`/api/purchase-requests`) - NEW in v1.1.0

```
GET    /api/purchase-requests      # List all requests (filter: ?status=Approved&request_type=Material)
GET    /api/purchase-requests/<id> # Get single request with vendor quotes
POST   /api/purchase-requests      # Create request
PUT    /api/purchase-requests/<id> # Update request
DELETE /api/purchase-requests/<id> # Delete request
POST   /api/purchase-requests/<id>/vendors # Add vendor to request
PUT    /api/purchase-requests/<id>/vendors/<vendor_id> # Update vendor quote
DELETE /api/purchase-requests/<id>/vendors/<vendor_id> # Remove vendor
GET    /api/purchase-requests/<id>/vendors # List vendors for request
POST   /api/purchase-requests/<id>/approve # Approve request
POST   /api/purchase-requests/<id>/convert-to-po # Convert to purchase order
```

**Key Features**:
- Multi-vendor quote tracking with status management
- Quote comparison (Pending, Received, Selected, Declined)
- Approval workflow
- Automatic PO conversion with selected vendor

### User-Specific Endpoints - NEW in v1.1.0

```
GET    /api/users/<id>/maintenance-orders/requested  # User's requested maintenance orders
GET    /api/users/<id>/maintenance-orders/assigned   # User's assigned maintenance orders
GET    /api/users/<id>/purchase-orders               # User's purchase orders
GET    /api/users/<id>/vouchers                      # User's vouchers
GET    /api/users/<id>/purchase-requests             # User's purchase requests
```

**All user-specific endpoints support**:
- Status filtering: `?status=Pending`
- Date range filtering: `?start_date=2024-01-01&end_date=2024-12-31`
- Pagination: `?limit=20&offset=0`
- Response includes total count for pagination UI

### Dashboard Pages (HTMX)

```
GET    /                           # Dashboard home with statistics
GET    /locations                  # Locations table view
GET    /users                      # Users table view
GET    /vendors                    # Vendors table view
GET    /materials                  # Materials table view
GET    /services                   # Services table view
GET    /inventory                  # Inventory table view
GET    /maintenance-orders         # Maintenance orders table view
GET    /purchase-orders            # Purchase orders table view
GET    /vouchers                   # Vouchers table view
GET    /agreements                 # Agreements table view

# HTMX partial endpoints (for dynamic loading)
GET    /htmx/locations-table       # Load locations table
GET    /htmx/users-table           # Load users table
GET    /htmx/vendors-table         # Load vendors table
GET    /htmx/materials-table       # Load materials table
GET    /htmx/services-table        # Load services table
GET    /htmx/inventory-table       # Load inventory table
GET    /htmx/maintenance-orders-table # Load maintenance orders table
GET    /htmx/purchase-orders-table # Load purchase orders table
GET    /htmx/vouchers-table        # Load vouchers table
GET    /htmx/agreements-table      # Load agreements table
```

---

## 🔐 Environment Variables

### Required Variables

```bash
# Database Configuration (supports both naming conventions)
DB_HOST=na4.services.cloud.techzone.ibm.com
DB_PORT=24398
DB_NAME=cx_procurement
DB_USER=your-username
DB_PASSWORD=your-password

# Alternative naming (also supported)
MYSQL_HOSTNAME=na4.services.cloud.techzone.ibm.com
MYSQL_PORT=24398
MYSQL_DATABASE=cx_procurement
MYSQL_USERNAME=your-username
MYSQL_PASSWORD=your-password

# Flask Configuration
FLASK_ENV=production              # or 'development'
SECRET_KEY=your-secret-key-here   # Change in production!

# CORS Configuration (optional)
CORS_ORIGINS=*                    # or specific origins like 'https://yourdomain.com'
```

### Environment Files

- **`.env`** - Local development (not committed to git)
- **`.env.container`** - Container environment template
- **`.env.example`** - Example template for new developers

### IBM Cloud Credentials

**IBM Cloud Account**: Required for Code Engine deployment  
**IBM Container Registry**: `us.icr.io/cemex-namespace`  
**Code Engine Project**: `cemex-procurement`

---

## 🐳 Container & Deployment

### Podman Commands

```bash
# Build image
podman build -t cemex-procurement:latest .

# Run locally
podman run -d \
  --name cemex-procurement \
  -p 8080:8080 \
  -e DB_HOST=na4.services.cloud.techzone.ibm.com \
  -e DB_PORT=24398 \
  -e DB_NAME=cx_procurement \
  -e DB_USER=your-username \
  -e DB_PASSWORD=your-password \
  cemex-procurement:latest

# Test container
./test-dashboard-container.sh

# View logs
podman logs -f cemex-procurement

# Stop container
podman stop cemex-procurement
```

### IBM Code Engine Deployment

```bash
# Deploy using script
./deploy-code-engine.sh

# Manual deployment
ibmcloud ce application create \
  --name cemex-procurement \
  --image us.icr.io/cemex-namespace/cemex-procurement:latest \
  --registry-secret icr-secret \
  --env-from-secret db-credentials \
  --port 8080 \
  --min-scale 1 \
  --max-scale 5 \
  --cpu 0.5 \
  --memory 1G
```

---

## 📁 Project Structure

```
cemex-procurement-db/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration classes
│   ├── database.py              # Database initialization
│   ├── models/                  # SQLAlchemy models (10 entities)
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
│   ├── routes/                  # API blueprints
│   │   ├── dashboard.py         # Dashboard & HTMX routes
│   │   ├── locations.py
│   │   ├── users.py
│   │   ├── vendors.py
│   │   ├── materials.py
│   │   ├── services.py
│   │   ├── inventory.py
│   │   ├── maintenance_orders.py
│   │   ├── purchase_orders.py
│   │   ├── vouchers.py
│   │   └── agreements.py
│   ├── templates/               # Jinja2 templates
│   │   ├── base.html           # Base template with CEMEX styling
│   │   └── dashboard/          # Dashboard pages
│   │       ├── index.html      # Home page
│   │       ├── locations.html
│   │       ├── users.html
│   │       ├── vendors.html
│   │       ├── materials.html
│   │       ├── services.html
│   │       ├── inventory.html
│   │       ├── maintenance_orders.html
│   │       ├── purchase_orders.html
│   │       ├── vouchers.html
│   │       ├── agreements.html
│   │       └── partials/       # HTMX table partials
│   └── utils/
│       ├── qr_generator.py     # QR code generation
│       └── validators.py       # Input validation
├── database/
│   ├── init_mysql_lowercase.sql # MySQL schema with sample data
│   └── migrations/              # Database migration scripts
│       ├── 001_add_purchase_requests.sql  # Purchase request system
│       └── 002_add_material_pictures.sql  # Material image support
├── docs/
│   ├── CEMEX_Procurement_System_Plan.md
│   └── CEMEX_Architecture_Diagram.md
├── bob/                         # Documentation (excluded from container)
│   ├── API_ENDPOINTS.md        # Complete API reference
│   ├── CODE_ENGINE_DEPLOYMENT.md
│   ├── QUICK_START_CODE_ENGINE.md
│   └── PODMAN_IBM_CR_FIX.md
├── Dockerfile                   # Container definition
├── .dockerignore               # Container exclusions
├── requirements.txt            # Python dependencies
├── run.py                      # Application entry point
├── deploy-code-engine.sh       # Deployment script
├── test-dashboard-container.sh # Container test script
├── .env.example               # Environment template
└── PROJECT_CONTEXT.md         # This file
```

---

## 🎨 CEMEX Design System

### Brand Colors
- **Primary Blue**: `#003D7A` (headers, text, borders)
- **Accent Orange**: `#FF6900` (CTAs, active states, highlights)
- **Neutral Gray**: `#666666` (body text)
- **Light Gray**: `#E0E0E0` (borders)
- **Background**: `#F5F5F5`

### Typography
- **Font Family**: Montserrat (Google Fonts)
- **Weights**: 400 (regular), 500 (medium), 600 (semi-bold), 700 (bold)
- **Navigation**: Uppercase, 0.03em letter-spacing
- **Headers**: Bold, -0.01em letter-spacing

### Components
- **Stat Cards**: White background, orange left border, hover effects
- **Tables**: Blue headers, gray borders, hover states
- **Badges**: Bordered, uppercase, color-coded by status
- **Buttons**: Orange background, uppercase, hover lift effect
- **Forms**: 2px borders, focus states with blue outline

### Reference
CEMEX Style Guide: https://cemex.design/styleguide/summary

---

## 📚 Key Documentation Files

### Essential Reading
1. **[README.md](README.md)** - Quick start and overview
2. **[PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)** - This file (comprehensive reference)
3. **[bob/API_ENDPOINTS.md](bob/API_ENDPOINTS.md)** - Complete API documentation with examples
4. **[bob/CODE_ENGINE_DEPLOYMENT.md](bob/CODE_ENGINE_DEPLOYMENT.md)** - Deployment guide

### Technical Documentation
- **[docs/CEMEX_Procurement_System_Plan.md](docs/CEMEX_Procurement_System_Plan.md)** - Original system design
- **[docs/CEMEX_Architecture_Diagram.md](docs/CEMEX_Architecture_Diagram.md)** - System architecture
- **[database/init_mysql_lowercase.sql](database/init_mysql_lowercase.sql)** - Complete database schema

### Troubleshooting
- **[bob/PODMAN_IBM_CR_FIX.md](bob/PODMAN_IBM_CR_FIX.md)** - Podman/IBM CR compatibility issues
- **[bob/QUICK_START_CODE_ENGINE.md](bob/QUICK_START_CODE_ENGINE.md)** - Quick deployment reference

---

## 🔄 Development Workflow

### Local Development
1. Clone repository
2. Create virtual environment: `python -m venv .venv`
3. Activate: `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Configure `.env` with database credentials
6. Initialize database: `mysql < database/init_mysql_lowercase.sql`
7. Run: `python run.py`
8. Access dashboard: `http://localhost:8080`

### Container Testing
1. Build: `podman build -t cemex-procurement:latest .`
2. Test: `./test-dashboard-container.sh`
3. Verify all endpoints and styling

### Deployment
1. Update version in code if needed
2. Build and push to IBM CR: `./deploy-code-engine.sh`
3. Deploy to Code Engine (script handles this)
4. Verify deployment: Check provided URL

---

## 🚨 Important Notes

### Database Migration History
- **Original**: IBM DB2 (incompatible with Apple Silicon M2)
- **Current**: MySQL (PyMySQL driver)
- **Migration Date**: 2026-06-17
- **All table names**: Lowercase for cross-platform compatibility

### Known Issues
- None currently

### Recent Enhancements (v1.1.0 - 2026-06-19)

#### 1. Purchase Request System
- **4 new database tables**: purchaserequests, purchaserequestmaterials, purchaserequestservices, purchaserequestvendors
- **11 new API endpoints** for complete purchase request lifecycle
- **Multi-vendor quote comparison** with status tracking
- **Approval workflow**: Draft → Pending Quotes → Quotes Received → Approved → Converted
- **Automatic PO conversion** with selected vendor
- **18 sample purchase requests** with 40+ vendor quotes

#### 2. Material Pictures
- Added `picture_url` field to materials table (VARCHAR(500), nullable)
- Updated Material model and API endpoints
- Sample data includes 10 materials with image URLs

#### 3. User-Specific Endpoints
- **5 new endpoints** for personalized data retrieval
- Support for filtering by status, date ranges
- Pagination support (limit/offset)
- Total count in responses for UI pagination

### Future Enhancements
- Task 2: Generate more sample data via API payloads (pending)
- Dashboard integration for purchase requests
- User authentication and authorization
- File upload for materials/services
- Advanced reporting and analytics
- Email notifications for low stock and approvals
- Audit logging for all changes
## 🚀 Production Server Configuration

### Gunicorn WSGI Server

The application uses **Gunicorn** as the production WSGI server instead of Flask's development server.

**Configuration File**: [`gunicorn.conf.py`](gunicorn.conf.py:1)

**Key Settings**:
- **Workers**: Auto-calculated as `(CPU cores * 2) + 1` or set via `GUNICORN_WORKERS` env var
- **Worker Class**: `sync` (synchronous workers)
- **Timeout**: 120 seconds for long-running requests
- **Keepalive**: 5 seconds for persistent connections
- **Max Requests**: 1000 requests per worker before restart (prevents memory leaks)
- **Logging**: Access and error logs to stdout/stderr for Code Engine

**Environment Variables**:
```bash
PORT=8080                    # Server port (default: 8080)
GUNICORN_WORKERS=4          # Number of worker processes (optional)
LOG_LEVEL=info              # Logging level (optional)
```

**Dockerfile Command**:
```dockerfile
CMD ["gunicorn", "--config", "gunicorn.conf.py", "run:app"]
```

**Benefits**:
- ✅ Production-grade performance and stability
- ✅ Multi-worker concurrency for handling multiple requests
- ✅ Automatic worker restart on memory leaks
- ✅ Graceful worker timeout handling
- ✅ Better resource utilization in cloud environments

**Development vs Production**:
- **Development**: Use `python run.py` (Flask dev server with debug mode)
- **Production**: Use `gunicorn --config gunicorn.conf.py run:app` (via Docker/Podman)

---


---

## 👥 Contact & Support

**Project**: CEMEX Procurement Management System  
**Client**: CEMEX (Mexican building materials company)  
**Platform**: IBM Code Engine  
**Database**: MySQL on IBM Cloud TechZone

For questions or issues, refer to the documentation files listed above or check the git commit history for implementation details.

---

**End of Context Document**