# CEMEX Procurement System - Complete API Reference

**Version**: 1.1.0  
**Last Updated**: 2026-06-19  
**Base URL**: `http://localhost:8080` (local) or `https://your-app.us-south.codeengine.appdomain.cloud` (production)

---

## Table of Contents

1. [Overview](#overview)
2. [Response Format](#response-format)
3. [System Endpoints](#system-endpoints)
4. [Core Entity Endpoints](#core-entity-endpoints)
5. [Purchase Request Endpoints (NEW)](#purchase-request-endpoints)
6. [User-Specific Endpoints (NEW)](#user-specific-endpoints)
7. [Query Parameters](#query-parameters)
8. [Error Codes](#error-codes)
9. [Examples](#examples)

---

## Overview

The CEMEX Procurement System API provides comprehensive REST endpoints for managing procurement operations across 11 core entities:

1. **Locations** - Physical sites (plants, offices, warehouses)
2. **Users** - System users with role-based access
3. **Vendors** - Suppliers and service providers
4. **Materials** - Material catalog with images
5. **Services** - Service offerings catalog
6. **Inventory** - Real-time material inventory tracking
7. **Maintenance Orders** - Equipment maintenance workflow
8. **Purchase Orders** - Material and service procurement
9. **Purchase Requests** - Pre-procurement with multi-vendor quotes (NEW)
10. **Vouchers** - QR code-based voucher system
11. **Agreements** - Contract lifecycle management

**Total Endpoints**: 60+

---

## Response Format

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
- `200 OK` - Successful GET, PUT, DELETE
- `201 Created` - Successful POST
- `400 Bad Request` - Invalid input or validation error
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## System Endpoints

### Health Check
```http
GET /health
```

**Purpose**: Container health monitoring for Code Engine

**Response**:
```json
{
  "status": "healthy",
  "service": "CEMEX Procurement System",
  "version": "1.1.0"
}
```

### Dashboard Statistics
```http
GET /api/stats
```

**Purpose**: Real-time system metrics for dashboard

**Response**:
```json
{
  "success": true,
  "data": {
    "total_locations": 6,
    "total_users": 8,
    "total_vendors": 6,
    "total_materials": 10,
    "total_services": 4,
    "total_inventory_items": 8,
    "low_stock_items": 2,
    "total_maintenance_orders": 4,
    "pending_maintenance_orders": 1,
    "total_purchase_orders": 4,
    "pending_purchase_orders": 2,
    "total_purchase_requests": 18,
    "pending_purchase_requests": 5,
    "total_vouchers": 4,
    "active_vouchers": 3,
    "total_agreements": 4,
    "active_agreements": 3
  }
}
```

---

## Core Entity Endpoints

### 1. Locations (`/api/locations`)

#### List All Locations
```http
GET /api/locations
```

**Query Parameters**:
- `location_type` (string) - Filter by type: "Plant", "Office", "Warehouse", "Distribution Center"
- `city` (string) - Filter by city
- `state` (string) - Filter by state

**Example**:
```bash
curl "http://localhost:8080/api/locations?location_type=Plant&city=Monterrey"
```

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "location_id": 1,
      "name": "Planta Monterrey",
      "location_type": "Plant",
      "address": "Carretera Nacional Km 234",
      "city": "Monterrey",
      "state": "Nuevo León",
      "country": "Mexico",
      "postal_code": "64000",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

#### Get Single Location
```http
GET /api/locations/{id}
```

#### Create Location
```http
POST /api/locations
Content-Type: application/json

{
  "name": "Planta Guadalajara",
  "location_type": "Plant",
  "address": "Av. Industrial 789",
  "city": "Guadalajara",
  "state": "Jalisco",
  "country": "Mexico",
  "postal_code": "44100"
}
```

#### Update Location
```http
PUT /api/locations/{id}
Content-Type: application/json

{
  "name": "Planta Monterrey - Actualizada",
  "address": "Nueva Dirección"
}
```

#### Delete Location
```http
DELETE /api/locations/{id}
```

---

### 2. Users (`/api/users`)

#### List All Users
```http
GET /api/users
```

**Query Parameters**:
- `role` (string) - Filter by role
- `location_id` (int) - Filter by location
- `manager_id` (int) - Filter by manager
- `email` (string) - Filter by email


**Response**:
```json
{
  "success": true,
  "data": [
    {
      "user_id": 1,
      "name": "Juan Pérez",
      "role": "Procurement Manager",
      "email": "user.lastname@cemex.com",
      "manager_id": null,
      "manager_name": null,
      "location_id": 1,
      "location_name": "Planta Monterrey",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

#### Get Single User
```http
GET /api/users/{id}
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
PUT /api/users/{id}
Content-Type: application/json

{
  "name": "Juan Pérez Updated",
  "role": "Senior Procurement Manager"
}
```

#### Delete User
```http
DELETE /api/users/{id}
```

#### Get User's Subordinates
```http
GET /api/users/{id}/subordinates
```

---

### 3. Vendors (`/api/vendors`)

#### List All Vendors
```http
GET /api/vendors
```

**Response**:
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
      "locations": [1, 3],
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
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

#### Associate Vendor with Location
```http
POST /api/vendors/{id}/locations
Content-Type: application/json

{
  "location_id": 3
}
```

#### Remove Vendor-Location Association
```http
DELETE /api/vendors/{vendor_id}/locations/{location_id}
```

---

### 4. Materials (`/api/materials`)

#### List All Materials
```http
GET /api/materials
```

**Query Parameters**:
- `vendor_id` (int) - Filter by vendor

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "material_id": 1,
      "internal_code": "MAT-001-CEM",
      "picture_url": "https://example.com/images/cement-type1.jpg",
      "short_description": "Cemento Portland Tipo I",
      "long_description": "Cemento Portland Tipo I, bolsa de 50kg",
      "unit_of_measure": "TON",
      "vendor_id": 1,
      "vendor_name": "Aceros del Norte",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

#### Get Material by Internal Code
```http
GET /api/materials/code/{code}
```

**Example**:
```bash
curl "http://localhost:8080/api/materials/code/MAT-001-CEM"
```

#### Create Material
```http
POST /api/materials
Content-Type: application/json

{
  "internal_code": "MAT-002-AGR",
  "picture_url": "https://example.com/images/aggregate.jpg",
  "short_description": "Agregado Grueso",
  "long_description": "Agregado grueso para concreto, tamaño 3/4 pulgada",
  "unit_of_measure": "M3",
  "vendor_id": 1
}
```

#### Update Material
```http
PUT /api/materials/{id}
Content-Type: application/json

{
  "picture_url": "https://example.com/images/new-cement.jpg",
  "short_description": "Cemento Portland Tipo I - Actualizado"
}
```

---

### 5. Services (`/api/services`)

#### List All Services
```http
GET /api/services
```

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "service_id": 1,
      "short_description": "Mantenimiento Preventivo Equipos",
      "long_description": "Servicio de mantenimiento preventivo para equipos de producción",
      "vendors": [1, 2, 3],
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

#### Create Service
```http
POST /api/services
Content-Type: application/json

{
  "short_description": "Calibración de Equipos",
  "long_description": "Servicio de calibración de equipos de medición",
  "vendor_ids": [1, 2]
}
```

#### Associate Service with Vendor
```http
POST /api/services/{id}/vendors
Content-Type: application/json

{
  "vendor_id": 3
}
```

---

### 6. Inventory (`/api/inventory`)

#### List All Inventory
```http
GET /api/inventory
```

**Query Parameters**:
- `location_id` (int) - Filter by location
- `material_id` (int) - Filter by material

**Response**:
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
      "location_name": "Planta Monterrey",
      "quantity": 150.50,
      "reorder_point": 100.00,
      "unit_of_measure": "TON",
      "status": "OK",
      "last_updated": "2024-06-15T14:30:00Z"
    }
  ]
}
```

#### Get Low Stock Items
```http
GET /api/inventory/low-stock
```

**Purpose**: Returns items where `quantity <= reorder_point`

**Query Parameters**:
- `location_id` (int) - Optional location filter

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
PUT /api/inventory/{id}
Content-Type: application/json

{
  "quantity": 175.50,
  "reorder_point": 120.00
}
```

---

### 7. Maintenance Orders (`/api/maintenance-orders`)

#### List All Maintenance Orders
```http
GET /api/maintenance-orders
```

**Query Parameters**:
- `status` (string) - Filter by status: "Pending", "In Progress", "Completed", "Cancelled"
- `location_id` (int) - Filter by location
- `requestor_id` (int) - Filter by requestor
- `assigned_to_id` (int) - Filter by assigned user

**Response**:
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
          "material_name": "Cemento Portland Tipo I",
          "quantity_used": 5.0
        }
      ],
      "created_at": "2024-06-10T10:00:00Z",
      "updated_at": "2024-06-15T16:00:00Z"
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
    }
  ]
}
```

#### Add Material to Maintenance Order
```http
POST /api/maintenance-orders/{id}/materials
Content-Type: application/json

{
  "material_id": 8,
  "quantity_used": 2.0
}
```

#### Remove Material from Maintenance Order
```http
DELETE /api/maintenance-orders/{order_id}/materials/{material_id}
```

---

### 8. Purchase Orders (`/api/purchase-orders`)

#### List All Purchase Orders
```http
GET /api/purchase-orders
```

**Query Parameters**:
- `status` (string) - Filter by status: "Pending", "Approved", "Fulfilled", "Cancelled"
- `order_type` (string) - Filter by type: "Material", "Service"
- `location_id` (int) - Filter by location
- `requestor_id` (int) - Filter by requestor

**Response**:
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
      "materials": [
        {
          "material_id": 1,
          "material_code": "MAT-001-CEM",
          "material_name": "Cemento Portland Tipo I",
          "quantity": 50.0,
          "unit_cost": 2500.00
        }
      ],
      "services": [],
      "created_at": "2024-06-10T10:00:00Z",
      "updated_at": "2024-06-10T10:00:00Z"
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

#### Add Material to Purchase Order
```http
POST /api/purchase-orders/{id}/materials
Content-Type: application/json

{
  "material_id": 2,
  "quantity": 25.0,
  "unit_cost": 1800.00
}
```

#### Add Service to Purchase Order
```http
POST /api/purchase-orders/{id}/services
Content-Type: application/json

{
  "service_id": 2,
  "cost": 30000.00
}
```

---

### 9. Vouchers (`/api/vouchers`)

#### List All Vouchers
```http
GET /api/vouchers
```

**Query Parameters**:
- `status` (string) - Filter by status: "Active", "Used", "Expired", "Cancelled"
- `recipient_id` (int) - Filter by recipient user

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "voucher_id": 1,
      "qr_code": "VCH-2026-001-ABC123",
      "recipient_id": 2,
      "recipient_name": "María González",
      "inventory_id": 1,
      "material_code": "MAT-001-CEM",
      "material_name": "Cemento Portland Tipo I",
      "location_name": "Planta Monterrey",
      "issue_date": "2026-06-15",
      "expiry_date": "2026-07-15",
      "status": "Active",
      "created_at": "2024-06-15T10:00:00Z",
      "updated_at": "2024-06-15T10:00:00Z"
    }
  ]
}
```

#### Create Voucher
```http
POST /api/vouchers
Content-Type: application/json

{
  "recipient_id": 2,
  "inventory_id": 1,
  "issue_date": "2026-06-16",
  "expiry_date": "2026-07-16"
}
```

**Response includes auto-generated QR code**:
```json
{
  "success": true,
  "data": {
    "voucher_id": 5,
    "qr_code": "VCH-2026-005-XYZ789",
    "recipient_id": 2,
    "inventory_id": 1,
    "issue_date": "2026-06-16",
    "expiry_date": "2026-07-16",
    "status": "Active"
  }
}
```

#### Get Voucher by QR Code
```http
GET /api/vouchers/qr/{qr_code}
```

**Example**:
```bash
curl "http://localhost:8080/api/vouchers/qr/VCH-2026-001-ABC123"
```

---

### 10. Agreements (`/api/agreements`)

#### List All Agreements
```http
GET /api/agreements
```

**Query Parameters**:
- `status` (string) - Filter by status: "Active", "Expired", "Terminated"
- `location_id` (int) - Filter by location

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "agreement_id": 1,
      "agreement_name": "Contrato Anual Materiales 2026",
      "location_id": 1,
      "location_name": "Planta Monterrey",
      "start_date": "2026-01-01",
      "end_date": "2026-12-31",
      "status": "Active",
      "materials": [1, 2, 3],
      "services": [1, 2],
      "created_at": "2024-01-01T10:00:00Z",
      "updated_at": "2024-01-01T10:00:00Z"
    }
  ]
}
```

#### Create Agreement
```http
POST /api/agreements
Content-Type: application/json

{
  "agreement_name": "Contrato Servicios Mantenimiento 2026",
  "location_id": 1,
  "start_date": "2026-01-01",
  "end_date": "2026-12-31",
  "material_ids": [1, 2, 3],
  "service_ids": [1, 2]
}
```

#### Add Material to Agreement
```http
POST /api/agreements/{id}/materials
Content-Type: application/json

{
  "material_id": 4
}
```

#### Add Service to Agreement
```http
POST /api/agreements/{id}/services
Content-Type: application/json

{
  "service_id": 3
}
```

---

## Purchase Request Endpoints

**NEW in v1.1.0** - Complete pre-procurement workflow with multi-vendor quote comparison

### Overview

Purchase Requests represent the pre-procurement phase where:
1. Users create requests for materials or services
2. Multiple vendors are invited to quote
3. Quotes are received and compared
4. Best quote is selected and approved
5. Request is converted to a Purchase Order

**Workflow States**:
- **Draft** - Initial creation
- **Pending Quotes** - Vendors invited, awaiting quotes
- **Quotes Received** - At least one quote received
- **Approved** - Request approved for procurement
- **Rejected** - Request rejected
- **Converted** - Converted to Purchase Order

### List All Purchase Requests
```http
GET /api/purchase-requests
```

**Query Parameters**:
- `status` (string) - Filter by status
- `request_type` (string) - Filter by type: "Material", "Service"
- `requestor_id` (int) - Filter by requestor

**Example**:
```bash
curl "http://localhost:8080/api/purchase-requests?status=Pending%20Quotes&request_type=Material"
```

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "purchase_request_id": 1,
      "requestor_id": 1,
      "requestor_name": "Juan Pérez",
      "request_type": "Material",
      "status": "Quotes Received",
      "title": "Cemento para Proyecto Q3",
      "description": "Requerimiento de cemento para proyecto de expansión Q3",
      "justification": "Proyecto aprobado en presupuesto 2026",
      "estimated_budget": 150000.00,
      "required_by_date": "2026-07-15",
      "materials": [
        {
          "material_id": 1,
          "material_code": "MAT-001-CEM",
          "material_name": "Cemento Portland Tipo I",
          "quantity": 60.0
        }
      ],
      "services": [],
      "vendors": [
        {
          "vendor_id": 1,
          "vendor_name": "Aceros del Norte",
          "quote_status": "Selected",
          "quoted_price": 145000.00,
          "quote_date": "2026-06-12",
          "notes": "Mejor precio y tiempo de entrega"
        },
        {
          "vendor_id": 2,
          "vendor_name": "Cementos Especiales SA",
          "quote_status": "Received",
          "quoted_price": 152000.00,
          "quote_date": "2026-06-13",
          "notes": "Incluye transporte"
        }
      ],
      "created_at": "2024-06-10T10:00:00Z",
      "updated_at": "2024-06-13T15:00:00Z"
    }
  ]
}
```

### Get Single Purchase Request
```http
GET /api/purchase-requests/{id}
```

**Returns complete request details including all vendor quotes**

### Create Purchase Request
```http
POST /api/purchase-requests
Content-Type: application/json

{
  "requestor_id": 1,
  "request_type": "Material",
  "title": "Agregados para Proyecto Norte",
  "description": "Requerimiento de agregados para proyecto de construcción",
  "justification": "Proyecto crítico con fecha límite",
  "estimated_budget": 80000.00,
  "required_by_date": "2026-08-01",
  "materials": [
    {
      "material_id": 2,
      "quantity": 100.0
    },
    {
      "material_id": 3,
      "quantity": 50.0
    }
  ]
}
```

### Update Purchase Request
```http
PUT /api/purchase-requests/{id}
Content-Type: application/json

{
  "title": "Agregados para Proyecto Norte - Actualizado",
  "estimated_budget": 85000.00,
  "required_by_date": "2026-08-15"
}
```

### Delete Purchase Request
```http
DELETE /api/purchase-requests/{id}
```

**Note**: Can only delete requests in "Draft" status

### Add Vendor to Purchase Request
```http
POST /api/purchase-requests/{id}/vendors
Content-Type: application/json

{
  "vendor_id": 3,
  "notes": "Vendor recomendado por gerencia"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "purchase_request_id": 1,
    "vendor_id": 3,
    "quote_status": "Pending",
    "quoted_price": null,
    "quote_date": null,
    "notes": "Vendor recomendado por gerencia"
  }
}
```

### Update Vendor Quote
```http
PUT /api/purchase-requests/{id}/vendors/{vendor_id}
Content-Type: application/json

{
  "quote_status": "Received",
  "quoted_price": 78000.00,
  "quote_date": "2026-06-20",
  "notes": "Precio competitivo con entrega rápida"
}
```

**Quote Status Options**:
- `Pending` - Quote requested, not yet received
- `Received` - Quote received and under review
- `Selected` - Quote selected for procurement
- `Declined` - Quote declined or vendor withdrew

### Remove Vendor from Purchase Request
```http
DELETE /api/purchase-requests/{id}/vendors/{vendor_id}
```

### Get Vendors for Purchase Request
```http
GET /api/purchase-requests/{id}/vendors
```

**Returns all vendors associated with the request and their quote status**

### Approve Purchase Request
```http
POST /api/purchase-requests/{id}/approve
```

**Changes status to "Approved"**

**Response**:
```json
{
  "success": true,
  "data": {
    "purchase_request_id": 1,
    "status": "Approved",
    "updated_at": "2024-06-20T10:00:00Z"
  }
}
```

### Convert Purchase Request to Purchase Order
```http
POST /api/purchase-requests/{id}/convert-to-po
Content-Type: application/json

{
  "selected_vendor_id": 1
}
```

**Purpose**: Creates a Purchase Order from the approved request using the selected vendor's quote

**Requirements**:
- Request must be in "Approved" status
- Selected vendor must have a quote with "Selected" status
- Request must have materials or services

**Response**:
```json
{
  "success": true,
  "data": {
    "purchase_order_id": 15,
    "purchase_request_id": 1,
    "requestor_id": 1,
    "location_id": 1,
    "order_type": "Material",
    "total_cost": 145000.00,
    "status": "Pending",
    "created_at": "2024-06-20T10:30:00Z"
  },
  "message": "Purchase request converted to purchase order successfully"
}
```

**After conversion**:
- Purchase Request status changes to "Converted"
- New Purchase Order is created with materials/services from the request
- Purchase Order is linked to the original request

---

## User-Specific Endpoints

**NEW in v1.1.0** - Personalized data retrieval with filtering and pagination

### Overview

These endpoints provide user-centric views of data, allowing users to retrieve only their own records with advanced filtering and pagination support.

**Common Features**:
- Status filtering
- Date range filtering
- Pagination (limit/offset)
- Total count for pagination UI

### Get User's Requested Maintenance Orders
```http
GET /api/users/{id}/maintenance-orders/requested
```

**Query Parameters**:
- `status` (string) - Filter by status: "Pending", "In Progress", "Completed", "Cancelled"
- `start_date` (string) - Filter by request date >= (ISO 8601 format)
- `end_date` (string) - Filter by request date <= (ISO 8601 format)
- `limit` (int) - Number of results (default: 100)
- `offset` (int) - Pagination offset (default: 0)

**Example**:
```bash
curl "http://localhost:8080/api/users/2/maintenance-orders/requested?status=Pending&start_date=2024-01-01&limit=20&offset=0"
```

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "maintenance_order_id": 1,
      "order_name": "MO-2026-001",
      "short_description": "Mantenimiento Horno 1",
      "status": "Pending",
      "request_date": "2026-06-10",
      "execution_date": null
    }
  ],
  "pagination": {
    "total": 5,
    "limit": 20,
    "offset": 0
  }
}
```

### Get User's Assigned Maintenance Orders
```http
GET /api/users/{id}/maintenance-orders/assigned
```

**Query Parameters**: Same as requested maintenance orders

**Purpose**: Returns maintenance orders where the user is the assigned technician

### Get User's Purchase Orders
```http
GET /api/users/{id}/purchase-orders
```

**Query Parameters**:
- `status` (string) - Filter by status
- `order_type` (string) - Filter by type: "Material", "Service"
- `start_date` (string) - Filter by request date >=
- `end_date` (string) - Filter by request date <=
- `limit` (int) - Number of results (default: 100)
- `offset` (int) - Pagination offset (default: 0)

**Example**:
```bash
curl "http://localhost:8080/api/users/1/purchase-orders?status=Approved&order_type=Material&start_date=2024-01-01&end_date=2024-12-31"
```

### Get User's Vouchers
```http
GET /api/users/{id}/vouchers
```

**Query Parameters**:
- `status` (string) - Filter by status: "Active", "Used", "Expired", "Cancelled"
- `start_date` (string) - Filter by issue date >=
- `end_date` (string) - Filter by issue date <=
- `limit` (int) - Number of results (default: 100)
- `offset` (int) - Pagination offset (default: 0)

**Example**:
```bash
curl "http://localhost:8080/api/users/2/vouchers?status=Active&limit=10"
```

### Get User's Purchase Requests
```http
GET /api/users/{id}/purchase-requests
```

**Query Parameters**:
- `status` (string) - Filter by status
- `request_type` (string) - Filter by type: "Material", "Service"
- `start_date` (string) - Filter by created date >=
- `end_date` (string) - Filter by created date <=
- `limit` (int) - Number of results (default: 100)
- `offset` (int) - Pagination offset (default: 0)

**Example**:
```bash
curl "http://localhost:8080/api/users/1/purchase-requests?status=Pending%20Quotes&request_type=Material"
```

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "purchase_request_id": 3,
      "request_type": "Material",
      "status": "Pending Quotes",
      "title": "Cemento para Proyecto Q3",
      "estimated_budget": 150000.00,
      "required_by_date": "2026-07-15",
      "created_at": "2024-06-10T10:00:00Z"
    }
  ],
  "pagination": {
    "total": 12,
    "limit": 100,
    "offset": 0
  }
}
```

---

## Query Parameters

### Common Query Parameters

Most list endpoints support these standard query parameters:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `status` | string | Filter by status | `?status=Pending` |
| `location_id` | int | Filter by location | `?location_id=1` |
| `start_date` | string | Filter by date >= (ISO 8601) | `?start_date=2024-01-01` |
| `end_date` | string | Filter by date <= (ISO 8601) | `?end_date=2024-12-31` |
| `limit` | int | Number of results (pagination) | `?limit=20` |
| `offset` | int | Pagination offset | `?offset=40` |
| `search` | string | Search term | `?search=cement` |

### Combining Parameters

Parameters can be combined using `&`:

```bash
curl "http://localhost:8080/api/purchase-orders?status=Pending&location_id=1&start_date=2024-01-01&limit=50"
```

---

## Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Input validation failed |
| `NOT_FOUND` | 404 | Resource not found |
| `DUPLICATE_ENTRY` | 400 | Duplicate record (e.g., unique constraint violation) |
| `DATABASE_ERROR` | 500 | Database operation failed |
| `INSUFFICIENT_INVENTORY` | 400 | Not enough inventory for operation |
| `INVALID_REFERENCE` | 400 | Referenced entity doesn't exist (foreign key violation) |
| `BUSINESS_RULE_VIOLATION` | 400 | Business logic constraint violated |
| `INVALID_STATUS_TRANSITION` | 400 | Invalid status change (e.g., can't approve rejected request) |

### Error Response Example

```json
{
  "success": false,
  "error": "Material with internal_code 'MAT-001-CEM' already exists",
  "code": "DUPLICATE_ENTRY"
}
```

---

## Examples

### Complete Purchase Request Workflow

#### 1. Create Purchase Request
```bash
curl -X POST http://localhost:8080/api/purchase-requests \
  -H "Content-Type: application/json" \
  -d '{
    "requestor_id": 1,
    "request_type": "Material",
    "title": "Cemento para Proyecto Norte",
    "description": "Requerimiento urgente de cemento",
    "estimated_budget": 100000.00,
    "required_by_date": "2026-07-30",
    "materials": [
      {"material_id": 1, "quantity": 40.0}
    ]
  }'
```

#### 2. Add Vendors for Quotes
```bash
# Add Vendor 1
curl -X POST http://localhost:8080/api/purchase-requests/1/vendors \
  -H "Content-Type: application/json" \
  -d '{"vendor_id": 1}'

# Add Vendor 2
curl -X POST http://localhost:8080/api/purchase-requests/1/vendors \
  -H "Content-Type: application/json" \
  -d '{"vendor_id": 2}'
```

#### 3. Update Vendor Quotes
```bash
# Vendor 1 quote
curl -X PUT http://localhost:8080/api/purchase-requests/1/vendors/1 \
  -H "Content-Type: application/json" \
  -d '{
    "quote_status": "Received",
    "quoted_price": 95000.00,
    "quote_date": "2026-06-20",
    "notes": "Mejor precio"
  }'

# Vendor 2 quote
curl -X PUT http://localhost:8080/api/purchase-requests/1/vendors/2 \
  -H "Content-Type: application/json" \
  -d '{
    "quote_status": "Received",
    "quoted_price": 98000.00,
    "quote_date": "2026-06-21",
    "notes": "Incluye transporte"
  }'
```

#### 4. Select Best Quote
```bash
curl -X PUT http://localhost:8080/api/purchase-requests/1/vendors/1 \
  -H "Content-Type: application/json" \
  -d '{
    "quote_status": "Selected",
    "notes": "Seleccionado por mejor precio y tiempo de entrega"
  }'
```

#### 5. Approve Request
```bash
curl -X POST http://localhost:8080/api/purchase-requests/1/approve
```

#### 6. Convert to Purchase Order
```bash
curl -X POST http://localhost:8080/api/purchase-requests/1/convert-to-po \
  -H "Content-Type: application/json" \
  -d '{"selected_vendor_id": 1}'
```

### Inventory Management Workflow

#### 1. Check Low Stock Items
```bash
curl http://localhost:8080/api/inventory/low-stock?location_id=1
```

#### 2. Create Purchase Order for Low Stock
```bash
curl -X POST http://localhost:8080/api/purchase-orders \
  -H "Content-Type: application/json" \
  -d '{
    "requestor_id": 1,
    "location_id": 1,
    "order_type": "Material",
    "request_date": "2026-06-20",
    "materials": [
      {"material_id": 3, "quantity": 100.0, "unit_cost": 1500.00}
    ]
  }'
```

#### 3. Update Inventory After Fulfillment
```bash
curl -X PUT http://localhost:8080/api/inventory/5 \
  -H "Content-Type: application/json" \
  -d '{
    "quantity": 150.0
  }'
```

### User Dashboard Data Retrieval

#### Get All User's Active Items
```bash
# Get pending maintenance orders
curl "http://localhost:8080/api/users/2/maintenance-orders/requested?status=Pending"

# Get active vouchers
curl "http://localhost:8080/api/users/2/vouchers?status=Active"

# Get pending purchase requests
curl "http://localhost:8080/api/users/1/purchase-requests?status=Pending%20Quotes"
```

---

## Rate Limiting

No rate limiting for demo version.

## Authentication

No authentication required for demo version. In production, implement JWT or OAuth2.

---

**End of API Reference**

For more information, see:
- [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md) - Complete project overview
- [CEMEX_Architecture_Diagram.md](CEMEX_Architecture_Diagram.md) - System architecture
- [Database Schema](../database/init_mysql_lowercase.sql) - Complete database schema