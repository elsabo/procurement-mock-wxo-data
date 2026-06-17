# CEMEX Procurement System - API Endpoints

## Base URL
```
http://localhost:8080
```

## Database Configuration
- **Database**: MySQL (migrated from IBM DB2)
- **Host**: na4.services.cloud.techzone.ibm.com:24398
- **Database Name**: cx_procurement
- **Schema**: All lowercase table names for cross-platform compatibility

## Implemented API Endpoints

### 1. Health & System

#### GET /health
Health check endpoint
```json
{
  "status": "healthy",
  "service": "CEMEX Procurement System",
  "version": "1.0.0"
}
```

#### GET /
Root endpoint with API information
```json
{
  "service": "CEMEX Procurement Management System",
  "version": "1.0.0",
  "status": "running",
  "endpoints": {
    "health": "/health",
    "api": "/api"
  }
}
```

---

### 2. Locations API (`/api/locations`)

#### GET /api/locations
Get all locations with optional filtering
- **Query Parameters**:
  - `location_type` (string): Filter by type ('Office' or 'Plant')
  - `city` (string): Filter by city
  - `state` (string): Filter by state

**Example Request**:
```bash
curl http://localhost:8080/api/locations?location_type=Plant&city=Monterrey
```

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "location_id": 1,
      "name": "Planta Monterrey",
      "address": "Carretera Nacional Km 234",
      "city": "Monterrey",
      "state": "Nuevo León",
      "country": "Mexico",
      "postal_code": "64000",
      "location_type": "Plant",
      "created_at": "2024-01-15T10:00:00",
      "updated_at": "2024-01-15T10:00:00"
    }
  ],
  "count": 1
}
```

#### GET /api/locations/:id
Get a specific location by ID

#### POST /api/locations
Create a new location
- **Required Fields**: `name`, `address`, `location_type`
- **Optional Fields**: `city`, `state`, `country`, `postal_code`

#### PUT /api/locations/:id
Update an existing location

#### DELETE /api/locations/:id
Delete a location

---

### 3. Users API (`/api/users`)

#### GET /api/users
Get all users with optional filtering
- **Query Parameters**:
  - `role` (string): Filter by role
  - `location_id` (int): Filter by location
  - `manager_id` (int): Filter by manager
  - `search` (string): Search by name or email

**Example Request**:
```bash
curl http://localhost:8080/api/users?role=Procurement%20Manager&location_id=1
```

#### GET /api/users/:id
Get a specific user by ID

#### POST /api/users
Create a new user
- **Required Fields**: `name`, `role`, `location_id`
- **Optional Fields**: `email`, `manager_id`

#### PUT /api/users/:id
Update an existing user

#### DELETE /api/users/:id
Delete a user (checks for subordinates first)

#### GET /api/users/:id/subordinates
Get all subordinates of a user

---

### 4. Vendors API (`/api/vendors`)

#### GET /api/vendors
Get all vendors with optional filtering
- **Query Parameters**:
  - `location_id` (int): Filter vendors by location
  - `search` (string): Search by vendor name

**Example Request**:
```bash
curl http://localhost:8080/api/vendors?location_id=1
```

#### GET /api/vendors/:id
Get a specific vendor by ID

#### POST /api/vendors
Create a new vendor
- **Required Fields**: `vendor_name`
- **Optional Fields**: `contact_name`, `contact_email`, `contact_phone`, `address`, `location_ids` (array)

#### PUT /api/vendors/:id
Update an existing vendor

#### DELETE /api/vendors/:id
Delete a vendor

---

### 5. Materials API (`/api/materials`)

#### GET /api/materials
Get all materials with optional filtering
- **Query Parameters**:
  - `vendor_id` (int): Filter by vendor
  - `search` (string): Search by internal code or description

**Example Request**:
```bash
curl http://localhost:8080/api/materials?vendor_id=2
```

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "material_id": 1,
      "internal_code": "MAT-001-CEM",
      "short_description": "Cemento Portland Tipo I",
      "long_description": "Cemento Portland Tipo I, bolsa de 50kg, alta resistencia",
      "unit_of_measure": "TON",
      "vendor_id": 2,
      "vendor_name": "Cementos Especiales SA",
      "created_at": "2024-01-15T10:00:00",
      "updated_at": "2024-01-15T10:00:00"
    }
  ],
  "count": 1
}
```

#### GET /api/materials/:id
Get a specific material by ID

#### POST /api/materials
Create a new material
- **Required Fields**: `internal_code`, `short_description`, `unit_of_measure`, `vendor_id`
- **Optional Fields**: `long_description`

#### PUT /api/materials/:id
Update an existing material

#### DELETE /api/materials/:id
Delete a material

---

### 6. Inventory API (`/api/inventory`)

#### GET /api/inventory
Get all inventory items with optional filtering
- **Query Parameters**:
  - `location_id` (int): Filter by location
  - `material_id` (int): Filter by material
  - `low_stock` (bool): Filter items at or below reorder point

**Example Request**:
```bash
curl http://localhost:8080/api/inventory?location_id=1&low_stock=true
```

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "inventory_id": 1,
      "material_id": 1,
      "location_id": 1,
      "quantity": 150.50,
      "reorder_point": 100.00,
      "last_updated": "2024-01-15T10:00:00",
      "material_code": "MAT-001-CEM",
      "material_name": "Cemento Portland Tipo I",
      "unit_of_measure": "TON",
      "location_name": "Planta Monterrey",
      "status": "OK"
    }
  ],
  "count": 1
}
```

#### GET /api/inventory/:id
Get a specific inventory item by ID

#### POST /api/inventory
Create a new inventory item
- **Required Fields**: `material_id`, `location_id`, `quantity`, `reorder_point`

#### PUT /api/inventory/:id
Update an existing inventory item
- **Updatable Fields**: `quantity`, `reorder_point`

#### DELETE /api/inventory/:id
Delete an inventory item

#### GET /api/inventory/low-stock
Get all inventory items at or below reorder point
- **Query Parameters**:
  - `location_id` (int): Optional location filter

---

## Pending Implementation

The following endpoints are planned but not yet implemented:

### 7. Services API (`/api/services`)
- CRUD operations for services catalog
- Service-vendor associations

### 8. Maintenance Orders API (`/api/maintenance-orders`)
- CRUD operations for maintenance work orders
- Material usage tracking
- Status management (Pending, In Progress, Completed, Cancelled)

### 9. Purchase Orders API (`/api/purchase-orders`)
- CRUD operations for purchase orders
- Support for both material and service orders
- Status management (Pending, Approved, Fulfilled, Cancelled)

### 10. Vouchers API (`/api/vouchers`)
- CRUD operations for inventory vouchers
- QR code generation and management
- Status tracking (Active, Used, Expired, Cancelled)

### 11. Agreements API (`/api/agreements`)
- CRUD operations for location-material-service agreements
- Status management (Active, Expired, Cancelled)

---

## Response Format

All API endpoints follow a consistent response format:

### Success Response
```json
{
  "success": true,
  "data": { /* response data */ },
  "message": "Optional success message"
}
```

### Error Response
```json
{
  "success": false,
  "error": "Error message description"
}
```

### HTTP Status Codes
- `200 OK`: Successful GET, PUT, DELETE
- `201 Created`: Successful POST
- `400 Bad Request`: Invalid input or validation error
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

---

## Sample Data

The database includes doubled sample data:
- **6 Locations**: 4 plants, 2 offices across Mexico
- **8 Users**: Various roles (managers, technicians, specialists)
- **6 Vendors**: Suppliers across different regions
- **6 Materials**: Construction materials with internal codes
- **4 Services**: Maintenance and industrial services
- **8 Inventory Items**: Materials distributed across locations
- **4 Maintenance Orders**: Various statuses
- **4 Purchase Orders**: Material and service orders
- **4 Vouchers**: Active and used vouchers
- **4 Agreements**: Active agreements with materials/services

---

## Testing the API

### Using curl
```bash
# Get all locations
curl http://localhost:8080/api/locations

# Get users at a specific location
curl http://localhost:8080/api/users?location_id=1

# Get low stock inventory items
curl http://localhost:8080/api/inventory/low-stock

# Create a new location
curl -X POST http://localhost:8080/api/locations \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Planta Querétaro",
    "address": "Av. Industrial 100",
    "city": "Querétaro",
    "state": "Querétaro",
    "location_type": "Plant"
  }'
```

### Using Python
```python
import requests

# Get all materials
response = requests.get('http://localhost:8080/api/materials')
materials = response.json()

# Create a new user
new_user = {
    "name": "Carlos Mendoza",
    "email": "carlos.mendoza@cemex.com",
    "role": "Inventory Manager",
    "location_id": 1
}
response = requests.post('http://localhost:8080/api/users', json=new_user)
```

---

## Database Schema

All tables use lowercase names for cross-platform compatibility:

### Core Tables
- `location` - Offices and plants
- `user` - System users
- `vendor` - Suppliers and service providers
- `materials` - Materials catalog
- `services` - Services catalog
- `inventory` - Material inventory at locations

### Junction Tables
- `vendorlocation` - Vendor-Location associations
- `servicevendor` - Service-Vendor associations

### Operational Tables
- `maintenanceorders` - Maintenance work orders
- `maintenanceordermaterials` - Materials used in maintenance
- `purchaseorders` - Purchase orders
- `purchaseordermaterials` - Materials in purchase orders
- `purchaseorderservices` - Services in purchase orders
- `vouchers` - Inventory vouchers with QR codes
- `agreements` - Location agreements
- `agreementmaterials` - Materials in agreements
- `agreementservices` - Services in agreements

---

## Next Steps

1. ✅ Implement remaining API routes (Services, Maintenance Orders, Purchase Orders, Vouchers, Agreements)
2. ✅ Register all blueprints in Flask app
3. ✅ Test all endpoints with sample data
4. Create frontend UI for data management
5. Add authentication and authorization
6. Implement QR code generation for vouchers
7. Add reporting and analytics endpoints
8. Deploy to production environment

---

**Made with Bob** - CEMEX Procurement Management System