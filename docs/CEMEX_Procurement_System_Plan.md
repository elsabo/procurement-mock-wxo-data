# CEMEX Procurement Management System - Technical Plan

## Project Overview
A procurement management system for CEMEX to manage vendors, materials, services, inventory, maintenance orders, purchase orders, and vouchers across multiple locations.

## Technology Stack
- **Backend**: Python Flask (REST API)
- **Database**: MySQL (hosted on IBM Cloud)
- **Frontend**: HTML/CSS/JavaScript with HTMX
- **Deployment**: IBM Code Engine with Podman
- **Key Libraries**:
  - Flask (web framework)
  - PyMySQL (MySQL connectivity)
  - SQLAlchemy (ORM)
  - qrcode (QR code generation)
  - Flask-CORS (cross-origin requests)

## Database Schema Design

### Entity Relationships

```mermaid
erDiagram
    User ||--o{ MaintenanceOrders : requests
    User ||--o{ PurchaseOrders : requests
    User ||--o{ Vouchers : receives
    User }o--|| Location : "works at"
    User }o--o| User : "reports to manager"
    
    Vendor ||--o{ Materials : supplies
    Vendor ||--o{ Services : provides
    Vendor }o--o{ Location : "associated with"
    
    Location ||--o{ Inventory : stores
    Location ||--o{ Agreements : has
    Location ||--o{ MaintenanceOrders : "executed at"
    Location ||--o{ PurchaseOrders : "delivered to"
    
    Materials ||--o{ Inventory : tracked
    Materials }o--|| Vendor : "supplied by"
    Materials ||--o{ PurchaseOrders : "ordered in"
    Materials ||--o{ MaintenanceOrders : "used in"
    Materials }o--o{ Agreements : "covered by"
    
    Services }o--o{ Vendor : "provided by"
    Services ||--o{ PurchaseOrders : "ordered in"
    Services }o--o{ Agreements : "covered by"
    
    Inventory ||--o{ Vouchers : "generates"
    
    Agreements }o--|| Location : "applies to"
```

### Table Definitions

#### 1. User
```sql
- user_id (PK, INT, AUTO_INCREMENT)
- name (VARCHAR 100, NOT NULL)
- role (VARCHAR 50, NOT NULL)
- manager_id (FK -> User.user_id, NULL)
- location_id (FK -> Location.location_id, NOT NULL)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 2. Vendor
```sql
- vendor_id (PK, INT, AUTO_INCREMENT)
- vendor_name (VARCHAR 200, NOT NULL)
- contact_name (VARCHAR 100)
- contact_email (VARCHAR 100)
- contact_phone (VARCHAR 20)
- address (VARCHAR 255)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 3. VendorLocation (Junction Table)
```sql
- vendor_location_id (PK, INT, AUTO_INCREMENT)
- vendor_id (FK -> Vendor.vendor_id, NOT NULL)
- location_id (FK -> Location.location_id, NOT NULL)
- UNIQUE(vendor_id, location_id)
```

#### 4. Materials
```sql
- material_id (PK, INT, AUTO_INCREMENT)
- internal_code (VARCHAR 50, UNIQUE, NOT NULL)
- short_description (VARCHAR 100, NOT NULL)
- long_description (TEXT)
- unit_of_measure (VARCHAR 20, NOT NULL)
- vendor_id (FK -> Vendor.vendor_id, NOT NULL)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 5. Services
```sql
- service_id (PK, INT, AUTO_INCREMENT)
- short_description (VARCHAR 100, NOT NULL)
- long_description (TEXT)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 6. ServiceVendor (Junction Table)
```sql
- service_vendor_id (PK, INT, AUTO_INCREMENT)
- service_id (FK -> Services.service_id, NOT NULL)
- vendor_id (FK -> Vendor.vendor_id, NOT NULL)
- UNIQUE(service_id, vendor_id)
```

#### 7. Inventory
```sql
- inventory_id (PK, INT, AUTO_INCREMENT)
- material_id (FK -> Materials.material_id, NOT NULL)
- location_id (FK -> Location.location_id, NOT NULL)
- quantity (DECIMAL 10,2, NOT NULL, DEFAULT 0)
- reorder_point (DECIMAL 10,2, NOT NULL)
- last_updated (TIMESTAMP)
- UNIQUE(material_id, location_id)
```

#### 8. Location
```sql
- location_id (PK, INT, AUTO_INCREMENT)
- name (VARCHAR 100, NOT NULL)
- address (VARCHAR 255, NOT NULL)
- location_type (VARCHAR 20, NOT NULL) -- 'Office' or 'Plant'
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 9. MaintenanceOrders
```sql
- maintenance_order_id (PK, INT, AUTO_INCREMENT)
- order_name (VARCHAR 100, NOT NULL)
- short_description (VARCHAR 200, NOT NULL)
- long_description (TEXT)
- equipment_name (VARCHAR 100, NOT NULL)
- requestor_id (FK -> User.user_id, NOT NULL)
- assigned_to_id (FK -> User.user_id, NULL)
- location_id (FK -> Location.location_id, NOT NULL)
- request_date (DATE, NOT NULL)
- execution_date (DATE, NULL)
- status (VARCHAR 20, DEFAULT 'Pending')
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 10. MaintenanceOrderMaterials (Junction Table)
```sql
- mo_material_id (PK, INT, AUTO_INCREMENT)
- maintenance_order_id (FK -> MaintenanceOrders.maintenance_order_id, NOT NULL)
- material_id (FK -> Materials.material_id, NOT NULL)
- quantity_used (DECIMAL 10,2, NOT NULL)
```

#### 11. PurchaseOrders
```sql
- purchase_order_id (PK, INT, AUTO_INCREMENT)
- requestor_id (FK -> User.user_id, NOT NULL)
- location_id (FK -> Location.location_id, NOT NULL)
- order_type (VARCHAR 20, NOT NULL) -- 'Material' or 'Service'
- request_date (DATE, NOT NULL)
- fulfillment_date (DATE, NULL)
- total_cost (DECIMAL 12,2, NOT NULL)
- status (VARCHAR 20, DEFAULT 'Pending')
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 12. PurchaseOrderMaterials (Junction Table)
```sql
- po_material_id (PK, INT, AUTO_INCREMENT)
- purchase_order_id (FK -> PurchaseOrders.purchase_order_id, NOT NULL)
- material_id (FK -> Materials.material_id, NOT NULL)
- quantity (DECIMAL 10,2, NOT NULL)
- unit_cost (DECIMAL 10,2, NOT NULL)
```

#### 13. PurchaseOrderServices (Junction Table)
```sql
- po_service_id (PK, INT, AUTO_INCREMENT)
- purchase_order_id (FK -> PurchaseOrders.purchase_order_id, NOT NULL)
- service_id (FK -> Services.service_id, NOT NULL)
- cost (DECIMAL 10,2, NOT NULL)
```

#### 14. Vouchers
```sql
- voucher_id (PK, INT, AUTO_INCREMENT)
- inventory_id (FK -> Inventory.inventory_id, NOT NULL)
- user_id (FK -> User.user_id, NOT NULL)
- qr_code (VARCHAR 255, UNIQUE, NOT NULL)
- issue_date (DATE, NOT NULL)
- expiry_date (DATE, NOT NULL)
- status (VARCHAR 20, DEFAULT 'Active')
- created_at (TIMESTAMP)
```

#### 15. Agreements
```sql
- agreement_id (PK, INT, AUTO_INCREMENT)
- location_id (FK -> Location.location_id, NOT NULL)
- agreement_name (VARCHAR 100, NOT NULL)
- start_date (DATE, NOT NULL)
- end_date (DATE, NULL)
- status (VARCHAR 20, DEFAULT 'Active')
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

#### 16. AgreementMaterials (Junction Table)
```sql
- agreement_material_id (PK, INT, AUTO_INCREMENT)
- agreement_id (FK -> Agreements.agreement_id, NOT NULL)
- material_id (FK -> Materials.material_id, NOT NULL)
```

#### 17. AgreementServices (Junction Table)
```sql
- agreement_service_id (PK, INT, AUTO_INCREMENT)
- agreement_id (FK -> Agreements.agreement_id, NOT NULL)
- service_id (FK -> Services.service_id, NOT NULL)
```

## Project Structure

```
cemex-procurement/
├── app/
│   ├── __init__.py              # Flask app initialization
│   ├── config.py                # Configuration settings
│   ├── database.py              # MySQL connection setup
│   ├── models/                  # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── vendor.py
│   │   ├── material.py
│   │   ├── service.py
│   │   ├── inventory.py
│   │   ├── location.py
│   │   ├── maintenance_order.py
│   │   ├── purchase_order.py
│   │   ├── voucher.py
│   │   └── agreement.py
│   ├── routes/                  # API endpoints
│   │   ├── __init__.py
│   │   ├── users.py
│   │   ├── vendors.py
│   │   ├── materials.py
│   │   ├── services.py
│   │   ├── inventory.py
│   │   ├── locations.py
│   │   ├── maintenance_orders.py
│   │   ├── purchase_orders.py
│   │   ├── vouchers.py
│   │   ├── agreements.py
│   │   └── transactions.py      # Special transaction endpoints
│   ├── utils/                   # Helper functions
│   │   ├── __init__.py
│   │   ├── qr_generator.py
│   │   └── validators.py
│   └── static/                  # Frontend files
│       ├── css/
│       │   └── styles.css
│       ├── js/
│       │   ├── app.js
│       │   ├── api.js
│       │   └── components.js
│       └── index.html
├── database/
│   └── init_mysql_lowercase.sql # MySQL initialization script
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── README.md
└── run.py                       # Application entry point
```

## REST API Endpoints

### CRUD Endpoints (for all entities)

Each entity will have standard CRUD operations:

#### Users
- `GET /api/users` - List all users
- `GET /api/users/<id>` - Get user by ID
- `POST /api/users` - Create new user
- `PUT /api/users/<id>` - Update user
- `DELETE /api/users/<id>` - Delete user

#### Vendors
- `GET /api/vendors`
- `GET /api/vendors/<id>`
- `POST /api/vendors`
- `PUT /api/vendors/<id>`
- `DELETE /api/vendors/<id>`

#### Materials
- `GET /api/materials`
- `GET /api/materials/<id>`
- `POST /api/materials`
- `PUT /api/materials/<id>`
- `DELETE /api/materials/<id>`

#### Services
- `GET /api/services`
- `GET /api/services/<id>`
- `POST /api/services`
- `PUT /api/services/<id>`
- `DELETE /api/services/<id>`

#### Inventory
- `GET /api/inventory`
- `GET /api/inventory/<id>`
- `POST /api/inventory`
- `PUT /api/inventory/<id>`
- `DELETE /api/inventory/<id>`

#### Locations
- `GET /api/locations`
- `GET /api/locations/<id>`
- `POST /api/locations`
- `PUT /api/locations/<id>`
- `DELETE /api/locations/<id>`

#### Maintenance Orders
- `GET /api/maintenance-orders`
- `GET /api/maintenance-orders/<id>`
- `POST /api/maintenance-orders`
- `PUT /api/maintenance-orders/<id>`
- `DELETE /api/maintenance-orders/<id>`

#### Purchase Orders
- `GET /api/purchase-orders`
- `GET /api/purchase-orders/<id>`
- `POST /api/purchase-orders`
- `PUT /api/purchase-orders/<id>`
- `DELETE /api/purchase-orders/<id>`

#### Vouchers
- `GET /api/vouchers`
- `GET /api/vouchers/<id>`
- `POST /api/vouchers`
- `PUT /api/vouchers/<id>`
- `DELETE /api/vouchers/<id>`

#### Agreements
- `GET /api/agreements`
- `GET /api/agreements/<id>`
- `POST /api/agreements`
- `PUT /api/agreements/<id>`
- `DELETE /api/agreements/<id>`

### Transaction Endpoints

#### Purchase Orders
- `POST /api/transactions/purchase-orders/materials` - Create PO for materials
- `POST /api/transactions/purchase-orders/services` - Create PO for services
- `GET /api/transactions/purchase-orders/user/<user_id>` - List POs by user
- `GET /api/transactions/purchase-orders/location/<location_id>` - List POs by plant

#### Maintenance Orders
- `GET /api/transactions/maintenance-orders/location/<location_id>` - List MOs by plant
- `GET /api/transactions/maintenance-orders/user/<user_id>` - List MOs by user
- `POST /api/transactions/maintenance-orders` - Create maintenance order

#### Vouchers
- `POST /api/transactions/vouchers` - Create voucher for user
- `GET /api/transactions/vouchers/user/<user_id>` - Query vouchers by user

#### Services
- `POST /api/transactions/services` - Create service

#### Inventory
- `GET /api/transactions/inventory/location/<location_id>` - Query inventory for plant
- `GET /api/transactions/inventory/low-stock/<location_id>` - Get items below reorder point

### Additional Useful Endpoints
- `GET /api/reports/inventory-status` - Overall inventory status
- `GET /api/reports/pending-orders` - All pending purchase orders
- `GET /api/reports/vendor-performance` - Vendor statistics
- `GET /api/dashboard/summary` - Dashboard summary data

## Frontend Design

### Pages/Views

1. **Dashboard** (index.html)
   - Summary cards: Total POs, Pending MOs, Low Stock Items, Active Vouchers
   - Quick actions: Create PO, Create MO, Create Voucher
   - Recent activity feed

2. **Entity Management Pages**
   - Users Management
   - Vendors Management
   - Materials Catalog
   - Services Catalog
   - Inventory Management
   - Locations Management
   - Maintenance Orders
   - Purchase Orders
   - Vouchers
   - Agreements

3. **Transaction Pages**
   - Create Purchase Order (Materials/Services)
   - Create Maintenance Order
   - Create Voucher
   - Query Inventory by Location

### UI Components
- Data tables with sorting and filtering
- Modal forms for create/edit operations
- Toast notifications for success/error messages
- Simple navigation menu
- Responsive design for tablet/desktop

## Deployment Configuration

### IBM Code Engine Setup

1. **Container Configuration**
   - Base image: python:3.11-slim
   - Port: 8080
   - Memory: 512Mi
   - CPU: 0.5
   - Min instances: 1
   - Max instances: 3

2. **Environment Variables**
   - `DB_HOST` or `MYSQL_HOSTNAME`
   - `DB_PORT` or `MYSQL_PORT`
   - `DB_NAME` or `MYSQL_DATABASE`
   - `DB_USER` or `MYSQL_USERNAME`
   - `DB_PASSWORD` or `MYSQL_PASSWORD`
   - `FLASK_ENV=production`
   - `SECRET_KEY`

3. **Build Configuration**
   - Build from Dockerfile
   - Automatic builds on git push (optional)

## Implementation Phases

### Phase 1: Database & Backend Foundation
1. Create MySQL schema and initialization script
2. Set up Flask project structure
3. Implement database connection module
4. Create SQLAlchemy models for all entities

### Phase 2: CRUD API Implementation
1. Implement CRUD endpoints for all 10 entities
2. Add input validation and error handling
3. Test all CRUD operations

### Phase 3: Transaction APIs
1. Implement all required transaction endpoints
2. Add business logic for complex operations
3. Test transaction flows

### Phase 4: Frontend Development
1. Create HTML structure and CSS styling
2. Implement JavaScript API client
3. Build data tables and forms for all entities
4. Create transaction interfaces

### Phase 5: QR Code & Additional Features
1. Implement QR code generation for vouchers
2. Add additional reporting endpoints
3. Implement dashboard summary

### Phase 6: Deployment
1. Create Dockerfile and deployment configs
2. Test locally with Docker
3. Deploy to IBM Code Engine
4. Configure environment variables
5. Test production deployment

## Testing Strategy

1. **Unit Tests**
   - Model validation
   - Utility functions
   - QR code generation

2. **Integration Tests**
   - API endpoint testing
   - Database operations
   - Transaction flows

3. **Manual Testing**
   - Frontend functionality
   - End-to-end workflows
   - Cross-browser compatibility

## Security Considerations

Even though this is a demo without authentication:
- Input validation on all endpoints
- SQL injection prevention via SQLAlchemy ORM
- CORS configuration for frontend
- Environment variable management for credentials
- Error messages that don't expose sensitive information

## Performance Optimization

- Database indexes on foreign keys and frequently queried fields
- Connection pooling for MySQL
- Pagination for list endpoints
- Caching for static frontend assets
- Efficient SQL queries with proper joins

## Documentation Requirements

1. **README.md**
   - Project overview
   - Setup instructions
   - API documentation
   - Deployment guide

2. **API Documentation**
   - Endpoint descriptions
   - Request/response examples
   - Error codes

3. **Database Documentation**
   - Schema diagram
   - Table descriptions
   - Relationship explanations

## Success Criteria

- All 10 entities have working CRUD operations
- All 6 required transaction endpoints are functional
- Frontend allows easy data entry and viewing
- QR codes are generated for vouchers
- Application deploys successfully to Code Engine
- Demo can showcase complete procurement workflow
- Response times under 2 seconds for most operations

## Timeline Estimate

- Phase 1: 4-6 hours
- Phase 2: 8-10 hours
- Phase 3: 4-6 hours
- Phase 4: 8-10 hours
- Phase 5: 2-3 hours
- Phase 6: 2-3 hours

**Total: 28-38 hours of development time**

## Next Steps

1. Review and approve this plan
2. Confirm MySQL connection details
3. Begin Phase 1 implementation
4. Iterative development with regular testing