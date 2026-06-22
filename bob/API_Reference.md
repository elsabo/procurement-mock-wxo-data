# CEMEX Procurement System - API Reference

## Base URL
```
http://localhost:8080/api
```

## Response Format
All responses follow this structure:
```json
{
  "success": true,
  "data": { ... },
  "message": "Operation successful"
}
```

Error responses:
```json
{
  "success": false,
  "error": "Error message",
  "code": "ERROR_CODE"
}
```

---

## CRUD Endpoints

### Users

#### List All Users
```http
GET /api/users
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "user_id": 1,
      "name": "Juan Pérez",
      "role": "Procurement Manager",
      "manager_id": null,
      "location_id": 1,
      "location_name": "Monterrey Plant",
      "created_at": "2026-01-15T10:30:00Z"
    }
  ]
}
```

#### Get User by ID
```http
GET /api/users/1
```

#### Create User
```http
POST /api/users
Content-Type: application/json

{
  "name": "María González",
  "role": "Maintenance Technician",
  "manager_id": 1,
  "location_id": 2
}
```

#### Update User
```http
PUT /api/users/1
Content-Type: application/json

{
  "name": "Juan Pérez Updated",
  "role": "Senior Procurement Manager"
}
```

#### Delete User
```http
DELETE /api/users/1
```

---

### Vendors

#### List All Vendors
```http
GET /api/vendors
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "vendor_id": 1,
      "vendor_name": "Aceros del Norte",
      "contact_name": "Roberto Sánchez",
      "contact_email": "roberto@acerosdelnorte.com",
      "contact_phone": "+52-81-1234-5678",
      "address": "Av. Industrial 123, Monterrey, NL",
      "locations": [1, 3]
    }
  ]
}
```

#### Create Vendor
```http
POST /api/vendors
Content-Type: application/json

{
  "vendor_name": "Cementos Especiales SA",
  "contact_name": "Ana López",
  "contact_email": "ana@cementosesp.com",
  "contact_phone": "+52-81-9876-5432",
  "address": "Carretera Nacional Km 45",
  "location_ids": [1, 2]
}
```

---

### Materials

#### List All Materials
```http
GET /api/materials
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "material_id": 1,
      "internal_code": "MAT-001-CEM",
      "short_description": "Cemento Portland Tipo I",
      "long_description": "Cemento Portland Tipo I, bolsa de 50kg",
      "unit_of_measure": "TON",
      "vendor_id": 1,
      "vendor_name": "Aceros del Norte"
    }
  ]
}
```

#### Create Material
```http
POST /api/materials
Content-Type: application/json

{
  "internal_code": "MAT-002-AGR",
  "short_description": "Agregado Grueso",
  "long_description": "Agregado grueso para concreto, tamaño 3/4 pulgada",
  "unit_of_measure": "M3",
  "vendor_id": 1
}
```

---

### Services

#### List All Services
```http
GET /api/services
```

#### Create Service
```http
POST /api/services
Content-Type: application/json

{
  "short_description": "Mantenimiento Preventivo Equipos",
  "long_description": "Servicio de mantenimiento preventivo para equipos de producción",
  "vendor_ids": [1, 2, 3]
}
```

---

### Inventory

#### List All Inventory
```http
GET /api/inventory
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "inventory_id": 1,
      "material_id": 1,
      "material_code": "MAT-001-CEM",
      "material_name": "Cemento Portland Tipo I",
      "location_id": 1,
      "location_name": "Monterrey Plant",
      "quantity": 150.50,
      "reorder_point": 100.00,
      "unit_of_measure": "TON",
      "status": "OK",
      "last_updated": "2026-06-15T14:30:00Z"
    }
  ]
}
```

#### Create Inventory Record
```http
POST /api/inventory
Content-Type: application/json

{
  "material_id": 1,
  "location_id": 1,
  "quantity": 200.00,
  "reorder_point": 100.00
}
```

#### Update Inventory
```http
PUT /api/inventory/1
Content-Type: application/json

{
  "quantity": 175.50,
  "reorder_point": 120.00
}
```

---

### Locations

#### List All Locations
```http
GET /api/locations
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "location_id": 1,
      "name": "Planta Monterrey",
      "address": "Carretera Nacional Km 234, Monterrey, NL",
      "location_type": "Plant"
    },
    {
      "location_id": 2,
      "name": "Oficina Ciudad de México",
      "address": "Av. Reforma 500, CDMX",
      "location_type": "Office"
    }
  ]
}
```

#### Create Location
```http
POST /api/locations
Content-Type: application/json

{
  "name": "Planta Guadalajara",
  "address": "Av. Industrial 789, Guadalajara, JAL",
  "location_type": "Plant"
}
```

---

### Maintenance Orders

#### List All Maintenance Orders
```http
GET /api/maintenance-orders
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "maintenance_order_id": 1,
      "order_name": "MO-2026-001",
      "short_description": "Mantenimiento Horno 1",
      "long_description": "Mantenimiento preventivo programado para horno rotatorio 1",
      "equipment_name": "Horno Rotatorio 1",
      "requestor_id": 2,
      "requestor_name": "María González",
      "assigned_to_id": 3,
      "assigned_to_name": "Carlos Ramírez",
      "location_id": 1,
      "location_name": "Planta Monterrey",
      "request_date": "2026-06-10",
      "execution_date": "2026-06-15",
      "status": "Completed",
      "materials": [
        {
          "material_id": 1,
          "material_code": "MAT-001-CEM",
          "quantity_used": 5.0
        }
      ]
    }
  ]
}
```

#### Create Maintenance Order
```http
POST /api/maintenance-orders
Content-Type: application/json

{
  "order_name": "MO-2026-002",
  "short_description": "Reparación Banda Transportadora",
  "long_description": "Reparación de banda transportadora principal, sección 3",
  "equipment_name": "Banda Transportadora Principal",
  "requestor_id": 2,
  "assigned_to_id": 3,
  "location_id": 1,
  "request_date": "2026-06-16",
  "materials": [
    {
      "material_id": 5,
      "quantity_used": 10.0
    },
    {
      "material_id": 8,
      "quantity_used": 2.0
    }
  ]
}
```

---

### Purchase Orders

#### List All Purchase Orders
```http
GET /api/purchase-orders
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "purchase_order_id": 1,
      "requestor_id": 1,
      "requestor_name": "Juan Pérez",
      "location_id": 1,
      "location_name": "Planta Monterrey",
      "order_type": "Material",
      "request_date": "2026-06-10",
      "fulfillment_date": "2026-06-20",
      "total_cost": 125000.00,
      "status": "Pending",
      "items": [
        {
          "material_id": 1,
          "material_code": "MAT-001-CEM",
          "material_name": "Cemento Portland Tipo I",
          "quantity": 50.0,
          "unit_cost": 2500.00
        }
      ]
    }
  ]
}
```

#### Create Purchase Order (Materials)
```http
POST /api/purchase-orders
Content-Type: application/json

{
  "requestor_id": 1,
  "location_id": 1,
  "order_type": "Material",
  "request_date": "2026-06-16",
  "materials": [
    {
      "material_id": 1,
      "quantity": 100.0,
      "unit_cost": 2500.00
    },
    {
      "material_id": 2,
      "quantity": 50.0,
      "unit_cost": 1800.00
    }
  ]
}
```

#### Create Purchase Order (Services)
```http
POST /api/purchase-orders
Content-Type: application/json

{
  "requestor_id": 1,
  "location_id": 1,
  "order_type": "Service",
  "request_date": "2026-06-16",
  "services": [
    {
      "service_id": 1,
      "cost": 50000.00
    }
  ]
}
```

---

### Vouchers

#### List All Vouchers
```http
GET /api/vouchers
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "voucher_id": 1,
      "inventory_id": 1,
      "material_code": "MAT-001-CEM",
      "material_name": "Cemento Portland Tipo I",
      "user_id": 2,
      "user_name": "María González",
      "qr_code": "VCH-2026-001-ABC123",
      "issue_date": "2026-06-15",
      "expiry_date": "2026-07-15",
      "status": "Active"
    }
  ]
}
```

#### Create Voucher
```http
POST /api/vouchers
Content-Type: application/json

{
  "inventory_id": 1,
  "user_id": 2,
  "issue_date": "2026-06-16",
  "expiry_date": "2026-07-16"
}
```

---

### Agreements

#### List All Agreements
```http
GET /api/agreements
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "agreement_id": 1,
      "location_id": 1,
      "location_name": "Planta Monterrey",
      "agreement_name": "Contrato Anual Materiales 2026",
      "start_date": "2026-01-01",
      "end_date": "2026-12-31",
      "status": "Active",
      "materials": [1, 2, 3],
      "services": [1, 2]
    }
  ]
}
```

#### Create Agreement
```http
POST /api/agreements
Content-Type: application/json

{
  "location_id": 1,
  "agreement_name": "Contrato Servicios Mantenimiento 2026",
  "start_date": "2026-01-01",
  "end_date": "2026-12-31",
  "material_ids": [1, 2, 3, 4],
  "service_ids": [1, 2]
}
```

---

## Transaction Endpoints

### Purchase Order Transactions

#### Create Purchase Order for Materials
```http
POST /api/transactions/purchase-orders/materials
Content-Type: application/json

{
  "requestor_id": 1,
  "location_id": 1,
  "request_date": "2026-06-16",
  "materials": [
    {
      "material_id": 1,
      "quantity": 100.0,
      "unit_cost": 2500.00
    }
  ]
}
```

#### Create Purchase Order for Services
```http
POST /api/transactions/purchase-orders/services
Content-Type: application/json

{
  "requestor_id": 1,
  "location_id": 1,
  "request_date": "2026-06-16",
  "services": [
    {
      "service_id": 1,
      "cost": 50000.00
    }
  ]
}
```

#### List Purchase Orders by User
```http
GET /api/transactions/purchase-orders/user/1
```

#### List Purchase Orders by Location
```http
GET /api/transactions/purchase-orders/location/1
```

---

### Maintenance Order Transactions

#### Create Maintenance Order
```http
POST /api/transactions/maintenance-orders
Content-Type: application/json

{
  "order_name": "MO-2026-003",
  "short_description": "Mantenimiento Correctivo",
  "long_description": "Reparación urgente de sistema hidráulico",
  "equipment_name": "Sistema Hidráulico Principal",
  "requestor_id": 2,
  "assigned_to_id": 3,
  "location_id": 1,
  "request_date": "2026-06-16",
  "materials": [
    {
      "material_id": 10,
      "quantity_used": 5.0
    }
  ]
}
```

#### List Maintenance Orders by Location
```http
GET /api/transactions/maintenance-orders/location/1
```

#### List Maintenance Orders by User
```http
GET /api/transactions/maintenance-orders/user/2
```

---

### Voucher Transactions

#### Create Voucher for User
```http
POST /api/transactions/vouchers
Content-Type: application/json

{
  "inventory_id": 1,
  "user_id": 2,
  "issue_date": "2026-06-16",
  "expiry_date": "2026-07-16"
}
```

Response includes QR code:
```json
{
  "success": true,
  "data": {
    "voucher_id": 5,
    "qr_code": "VCH-2026-005-XYZ789",
    "qr_code_image": "data:image/png;base64,iVBORw0KGgoAAAANS..."
  }
}
```

#### Query Vouchers by User
```http
GET /api/transactions/vouchers/user/2
```

---

### Inventory Transactions

#### Query Inventory for Location
```http
GET /api/transactions/inventory/location/1
```

Response:
```json
{
  "success": true,
  "data": {
    "location_id": 1,
    "location_name": "Planta Monterrey",
    "total_items": 25,
    "items": [
      {
        "material_code": "MAT-001-CEM",
        "material_name": "Cemento Portland Tipo I",
        "quantity": 150.50,
        "reorder_point": 100.00,
        "unit_of_measure": "TON",
        "status": "OK"
      }
    ]
  }
}
```

#### Get Low Stock Items
```http
GET /api/transactions/inventory/low-stock/1
```

Returns items below reorder point.

---

## Report Endpoints

### Inventory Status Report
```http
GET /api/reports/inventory-status
```

### Pending Orders Report
```http
GET /api/reports/pending-orders
```

### Vendor Performance Report
```http
GET /api/reports/vendor-performance
```

### Dashboard Summary
```http
GET /api/dashboard/summary
```

Response:
```json
{
  "success": true,
  "data": {
    "total_purchase_orders": 45,
    "pending_purchase_orders": 12,
    "total_maintenance_orders": 78,
    "pending_maintenance_orders": 8,
    "low_stock_items": 5,
    "active_vouchers": 23,
    "total_locations": 8,
    "total_vendors": 15
  }
}
```

---

## Query Parameters

Most list endpoints support these query parameters:

- `page` - Page number (default: 1)
- `limit` - Items per page (default: 50)
- `sort` - Sort field
- `order` - Sort order (asc/desc)
- `search` - Search term
- `status` - Filter by status

Example:
```http
GET /api/purchase-orders?page=1&limit=20&status=Pending&sort=request_date&order=desc
```

---

## Error Codes

| Code | Description |
|------|-------------|
| `VALIDATION_ERROR` | Input validation failed |
| `NOT_FOUND` | Resource not found |
| `DUPLICATE_ENTRY` | Duplicate record |
| `DATABASE_ERROR` | Database operation failed |
| `INSUFFICIENT_INVENTORY` | Not enough inventory |
| `INVALID_REFERENCE` | Referenced entity doesn't exist |
| `BUSINESS_RULE_VIOLATION` | Business logic constraint violated |

---

## Rate Limiting

No rate limiting for demo version.

## Authentication

No authentication required for demo version.