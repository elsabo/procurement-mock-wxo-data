# CEMEX Procurement Management System - Project Context

**Last Updated**: 2026-07-06
**Status**: Production Ready with Enhanced Features
**Version**: 1.4.0

---

## 📋 Project Overview

### Purpose
A procurement management system for CEMEX (Mexican building materials company) that manages vendors, materials, services, inventory, maintenance orders, purchase orders, purchase requests, vouchers, and agreements across multiple locations.

### Key Features
- **Web Dashboard**: Carbon Design System React SPA (migrated from the original HTMX/Jinja2 dashboard), full create/edit/delete on every entity, Carbon UI Shell (Header with Navigation + Actions + SideNav, CEMEX-branded)
- **Authentication**: JWT (RS256) login + API keys, gating an authenticated `/api/v2/*` mirror of the entire API
- **Embedded AI Chat**: watsonx Orchestrate web chat widget, authenticated with the logged-in user's JWT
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
- **PyJWT 2.13.0 + cryptography 49.0.0** - JWT (RS256) issuance/verification for `/api/auth/login` and the `/api/v2/*` auth gate

### Frontend
- **React 19 + TypeScript** - `frontend/`, built with Vite
- **@carbon/react** - IBM Carbon Design System component library (UI Shell with Header/Navigation/Actions/SideNav, DataTable, Modal, etc.)
- **React Router** - Client-side routing (SPA; Flask serves it as static files + a catch-all route)
- **@tanstack/react-query** - Server-state fetching, caching, and mutation invalidation
- **watsonx Orchestrate web chat** - Embedded assistant widget (`frontend/src/components/WxoChat.tsx`), mounted into its own DOM node separate from the React root, configured with the logged-in user's JWT
- **AuthContext** (`frontend/src/auth/AuthContext.tsx`) - holds the JWT + user profile in `localStorage`, gates the whole app behind a Login page, and auto-logs-out on a `401`
- Per-component SCSS files colocated next to their `.tsx` (e.g. `App.scss`), scoped with a dedicated class per component rather than fighting Carbon's global classes directly
- Flask is now a pure JSON API (`/api/*` + authenticated `/api/v2/*`) — the old Jinja2/HTMX dashboard (`app/templates/`, HTMX 1.9.10) was retired

### Database
- **DB2** - Hosted on IBM Cloud TechZone
- **Host**: `b0aebb68-94fa-46ec-a1fc-1c999edb6187.c3n41cmd0nqnrk39u98g.databases.appdomain.cloud:31249`
- **Database**: `bludb`
- **Schema**: yfd48029
- **Character Set**: utf8mb4 with utf8mb4_unicode_ci collation
- **DB**:  `database/init_db2.sql`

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
- `name`, `email`, `role`
- `manager_id` (FK → User), `location_id` (FK → Location)
- `salt`, `upassword` (password hash) — see the "Authentication" section below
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

## 🔐 Authentication

**Status**: Fully implemented. See `app/auth/` (security, JWT, API-key validation, the `/api/v2` gate), `app/routes/auth.py`, `app/routes/apikeys.py`, `app/models/apikey.py`.

### JWT login — `POST /api/auth/login`
- Body: `{"email": "...", "password": "..."}`
- If the matched user has no password set yet (`salt`/`upassword` both empty), the submitted password is adopted as theirs — hashed with PBKDF2-HMAC-SHA256 (200k iterations, `app/auth/security.py`) using a fresh random salt, no separate signup step. Otherwise the password is verified against the stored hash.
- Wrong email/password → `401` with a generic "Invalid credentials" message (no user enumeration).
- On success, returns a JWT signed with `app/secrets/private.pem` (RS256, 4096-bit key; verified with `app/secrets/public.pem`) embedding `user_id`, `name`, `email`, `role`, `location_id`, `manager_id`. Default expiry 8h (`JWT_EXPIRES_SECONDS` env override).
- This endpoint is intentionally **not** behind `/api/v2` — it has to be reachable without a token already.

### watsonx Orchestrate chat identity — `POST /api/auth/chat-token`
- Requires the caller's own `/api/auth/login` JWT (`Authorization: Bearer <token>`); issues a **separate** token matching IBM's own Orchestrate web-chat-security sample structure (`sub`, `context: {user_id}`, `user_payload`, `exp`) rather than `encode_token()`'s shape — `app/auth/jwt_utils.py::encode_chat_token`.
- `user_payload` (name/email/role) is RSA-OAEP(SHA-256) encrypted with `app/secrets/public.pem` before being hex-encoded into the JWT, which is then itself RS256-signed with `app/secrets/private.pem` — the same key pair already registered in the Orchestrate agent's Settings/Embed tab.
- `frontend/src/components/WxoChat.tsx` fetches this once per session and sets it as `wxOConfiguration.identityToken` (not `.token` — that property name doesn't exist in the widget's config and is silently ignored) before injecting the chat loader script. Falls back to anonymous chat if the fetch fails.

### API keys — `/api/apikeys`
- Full CRUD (`GET`, `GET /<id>`, `POST`, `PUT /<id>`, `DELETE /<id>`) plus `POST /api/apikeys/validate` (accepts `{"apikey": "..."}` or an `X-API-Key` header, always returns `200` with `{"valid": true|false}` — validity, not access control, is its job).
- `POST` generates the actual secret server-side (`secrets.token_urlsafe(48)`) and returns it in full exactly once, in the create response; every later `GET` masks it to `...last4`.
- A null/empty `expiration_date` means the key never expires.
- Not tied to a specific user — a bare service-level credential (e.g. for `mcp_server` or scripts). Requests authenticated this way have no `g.current_user`.

### `/api/v2/*` — the authenticated mirror
- Every entity blueprint (all 11 + `/stats`) is registered a **second time** under `/api/v2/...`, reusing the exact same view functions — `app.register_blueprint(bp, url_prefix='/api/v2/...', name='<name>_v2')` in `app/__init__.py`. No route logic is duplicated.
- A single global `before_request` hook (`app/auth/guard.py::authenticate_request`) gates only paths starting with `/api/v2/`, requiring `Authorization: Bearer <jwt>` or `X-API-Key: <key>`; anything invalid/missing gets a `401` in the standard `{success: false, error: ...}` envelope.
- The original `/api/*` routes are **completely untouched and still unauthenticated** — deliberate: `mcp_server` and any other existing consumer keep working against `/api/*` unchanged while the Carbon SPA (the first real `/api/v2` consumer) migrates over. `/api/*` is expected to be deprecated once every consumer has moved to `/api/v2`, not before.
- The Carbon SPA (`frontend/src/api/client.ts`) calls `/api/v2/*` exclusively, attaching the JWT from `localStorage`; a `401` triggers an automatic client-side logout (`frontend/src/auth/AuthContext.tsx`).

### Schema
- `users.salt VARCHAR(128)`, `users.upassword VARCHAR(512)` — both nullable, empty until first login.
- `apikeys` table: `apikey_id` (PK), `name`, `apikey`, `expiration_date`, `created_at`, `updated_at`.

---

## 🔌 API Endpoints (70+ Total, including the authenticated `/api/v2` mirror)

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

### Authentication Endpoints

```
POST   /api/auth/login             # {email, password} -> JWT + user profile (bootstraps password on first use)

GET    /api/apikeys                # List API keys (values masked)
GET    /api/apikeys/<id>           # Get one (masked)
POST   /api/apikeys                # Create -> {name, expiration_date?}; raw key returned once
PUT    /api/apikeys/<id>           # Update name/expiration_date
DELETE /api/apikeys/<id>
POST   /api/apikeys/validate       # {apikey} or X-API-Key header -> {valid: bool}
```

Every entity route below also exists under `/api/v2/...` (identical paths/behavior, same handlers), requiring `Authorization: Bearer <jwt>` or `X-API-Key: <key>` — see the "Authentication" section above.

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
DELETE /api/purchase-orders/<id>/materials/<material_id> # Remove material
POST   /api/purchase-orders/<id>/services  # Add service to order
DELETE /api/purchase-orders/<id>/services/<service_id> # Remove service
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
DELETE /api/agreements/<id>/materials/<material_id> # Remove material
POST   /api/agreements/<id>/services  # Add service to agreement
DELETE /api/agreements/<id>/services/<service_id> # Remove service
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
POST   /api/purchase-requests/<id>/materials # Add material to request
DELETE /api/purchase-requests/<id>/materials/<material_id> # Remove material
POST   /api/purchase-requests/<id>/services  # Add service to request
DELETE /api/purchase-requests/<id>/services/<service_id> # Remove service
POST   /api/purchase-requests/<id>/approve # Approve request
POST   /api/purchase-requests/<id>/convert-to-po # Convert to purchase order (copies line items onto the new PO)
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

### Dashboard (Carbon React SPA)

The Jinja2/HTMX dashboard and its `/htmx/*-table` partial endpoints were retired. Flask now only serves `/api/*` JSON plus the built SPA:

```
GET    /*                          # Any non-API path serves the SPA's index.html
                                    # (React Router handles /, /locations, /users,
                                    # /vendors, /materials, /services, /inventory,
                                    # /maintenance-orders, /purchase-orders,
                                    # /purchase-requests, /vouchers, /agreements
                                    # entirely client-side — see app/__init__.py's
                                    # serve_spa catch-all route)
GET    /assets/*                   # Vite-built JS/CSS bundles (frontend/dist)
```

---

## 🔐 Environment Variables

### Required Variables

```bash
# Database Configuration (supports both naming conventions)
DB2_HOST=b0aebb68-94fa-46ec-a1fc-1c999edb6187.c3n41cmd0nqnrk39u98g.databases.appdomain.cloud
DB2_PORT=31249
DB2_DATABASE=bludb
DB2_USER=yfd48029
DB2_PASSWORD=SD8vF1A6i3ICcTMc
DB2_PROTOCOL=TCPIP
DB2_SECURITY=SSL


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

---

## 🐳 Container & Deployment

### Podman Commands

```bash
# Build local podman engine
test-containers.sh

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
│   ├── routes/                  # /api/* JSON blueprints (dashboard.py now only owns /api/stats)
│   │   ├── dashboard.py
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
│   └── utils/
│       ├── qr_generator.py     # QR code generation
│       └── validators.py       # Input validation
├── frontend/                    # Carbon React SPA (Vite + TypeScript)
│   ├── src/
│   │   ├── api/                 # Fetch client + per-entity react-query hooks
│   │   ├── components/          # DataTablePage, EntityModal, RelationManager, StatusTag
│   │   ├── pages/                # One page per entity + DashboardPage
│   │   ├── App.tsx              # Carbon UI shell (Header/SideNav) + routes
│   │   └── main.tsx
│   ├── dist/                     # Build output — copied into the Docker image, not committed
│   └── package.json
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
├── mcp # MCP Server for Watsonx Orchestrate                  
├── Dockerfile                  # Multi-stage: Node builds frontend/, then Python runtime image
├── .dockerignore               # Container exclusions
├── requirements.txt            # Python dependencies
├── run.py                      # Application entry point
├── deploy-code-engine.sh       # Deployment script
├── test-dashboard-container.sh # Container test script
├── .env.example               # Environment template
└── PROJECT_CONTEXT.md         # This file
```

---

## 🎨 CEMEX Design System (superseded by Carbon)

The dashboard's visual design is now IBM Carbon (`@carbon/react`, `g10` theme) rather than this hand-rolled CEMEX CSS. Kept below for historical reference — useful if a future custom Carbon theme should reintroduce CEMEX brand colors.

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

**Backend**:
1. Clone repository
2. Create virtual environment: `python -m venv .venv`
3. Activate: `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Configure `.env` with database credentials
6. Initialize database: `mysql < database/init_mysql_lowercase.sql`
7. Run: `python run.py` (serves `/api/*` on `http://localhost:8080`)

**Frontend** (separate terminal, for live-reload development):
1. `cd frontend && npm install`
2. `npm run dev` — Vite dev server on `http://localhost:5173`, proxying `/api` and `/health` to the Flask server above (see `frontend/vite.config.ts`)
3. For a production-equivalent single-server check: `npm run build`, then hit `http://localhost:8080/` (Flask serves `frontend/dist` directly — no separate frontend server needed)

### Container Testing
1. Build: `podman build -t cemex-procurement:latest .` (multi-stage: builds `frontend/` with Node, then the Python runtime)
2. Test: `./test-container.sh`
3. Verify `/health`, `/api/*`, and that `/` and deep routes (e.g. `/materials`) serve the SPA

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

### Recent Enhancements (v1.4.0 - 2026-07-06)

#### 0. Authentication — JWT + API keys, `/api/v2` (completes the v1.3.0 groundwork)
- Implemented the JWT login (`POST /api/auth/login`, RS256, first-login password bootstrap) and API-key CRUD + validation (`/api/apikeys`) described in the "Authentication" section above — the schema groundwork from v1.3.0 is now fully wired up
- Every entity blueprint (+ `/stats`) is mirrored under `/api/v2/...` behind a global auth gate, reusing the exact same view functions as the untouched, still-unauthenticated `/api/*` routes (so `mcp_server` needs zero changes)
- Fixed `dashboard_bp`'s route to be relative to a proper `/api` blueprint prefix (was an absolute `/api/stats` route with an empty prefix), so its `/api/v2` mirror resolves to a clean `/api/v2/stats` instead of a doubled-up path

#### 1. Carbon UI Shell — Navigation, Actions, Login
- Upgraded `App.tsx`'s Header from a bare `Header`/`HeaderMenuButton`/`HeaderName` to Carbon's full "Header with Navigation, Actions and Side Nav" composition: `HeaderNavigation` (Dashboard), `HeaderGlobalBar` → `HeaderGlobalAction` (user avatar) → `HeaderPanel` showing the logged-in user's name/role/email and a Log out button
- Added a real Login page (`frontend/src/pages/LoginPage.tsx`) and route-guarding: unauthenticated visitors see only the Login page, no Header/SideNav shell
- The SPA now calls `/api/v2/*` exclusively (see the "Authentication" section above) instead of the open `/api/*`, making it the first authenticated API consumer
- The watsonx Orchestrate chat widget now receives the logged-in user's JWT (`wxOConfiguration.token`), sourced from `AuthContext`
- SideNav is CEMEX-branded (`#003d7a` background, `frontend/src/App.scss`) — first use of the new per-component-SCSS convention; entity links also gained icons for rail/collapsed mode (`frontend/src/nav.ts`)

#### 2. Housekeeping
- `test_all_api_endpoints.py` extended with a new "Authentication & API Key Endpoints" section (16 tests: login bootstrap, wrong password, `/api/v2` with/without valid JWT and API key, full apikeys CRUD + validate) — 86/86 passing
- Every `# Made with Bob` footer comment across the codebase (35 Python/shell files + both `database/*.sql` files) now reads `# Built by Sabo with the help of Bob `

### Recent Enhancements (v1.3.0 - 2026-07-05)

#### 0. Authentication groundwork (schema only, `feature/jwt`)
- Added `apikeys` table (`database/init_db2.sql`) — not yet wired to any model/route
- Added `users.salt` column, ahead of password/JWT support
- No application-level auth existed yet at this point — completed in v1.4.0, see the "Authentication" section above

#### 1. Carbon SPA — Purchase Requests, layout, and full CRUD follow-ups
- Vendor quote fields (status/amount/date/notes) are now editable inline on the Purchase Request detail modal, per-row Save (previously add/remove-only)
- Every entity page gained an "Add new" action — full create support across all 11 entities, not just view/edit/delete
- Fixed several `undefined`-array crashes: `Agreement`, `MaintenanceOrder`, `PurchaseOrder`, and `PurchaseRequest` `to_dict()` now always return `[]` instead of omitting empty relation keys entirely
- Fixed a field-name mismatch on Purchase Request line items (`material_name`/`service_name`, not `short_description`)
- RelationManager's "select to add…" control is wider and opens upward (`direction="top"`) so it isn't clipped at the bottom of long modals; `EntityModal` scrolls properly (`hasScrollingContent`) for the same reason
- `Content`'s left margin now tracks the side nav's expanded/collapsed state directly, instead of relying on Carbon's `isPersistent`, which only pushes content above the 1056px breakpoint — below that the nav was floating over content without resizing it
- Added the embedded watsonx Orchestrate web chat widget (`frontend/src/components/WxoChat.tsx`), mounted in its own DOM node (`#wxo-chat-root`, separate from React's `#root`) so the widget doesn't clobber the SPA

### Recent Enhancements (v1.2.0 - 2026-07-04)

#### 0. Carbon React SPA Migration
- Replaced the Jinja2/HTMX dashboard with a Carbon Design System React SPA (`frontend/`, Vite + TypeScript + `@carbon/react` + React Router + `@tanstack/react-query`)
- Flask is now a pure JSON API; `app/__init__.py` serves the built SPA as static files with a catch-all route for client-side routing
- Closed several relation-management gaps that previously only existed as HTML-fragment HTMX routes: JSON add/remove endpoints for maintenance-order materials, purchase-order materials/services, agreement materials/services, and purchase-request vendors/materials/services
- Fixed `convert-to-po` to actually copy the purchase request's line items onto the new purchase order (previously a no-op, per a TODO comment in the old code)
- `Dockerfile` is now multi-stage (Node build → Python runtime); `deploy-code-engine.sh` required no changes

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
- Migrate remaining `/api/*` consumers (e.g. `mcp_server`) to `/api/v2/*`, then deprecate the unauthenticated `/api/*` surface
- API key scoping/rate-limiting (currently a bare shared secret with no per-key permissions)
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