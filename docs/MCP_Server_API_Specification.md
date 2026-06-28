# CEMEX Procurement System - MCP Server API Specification

**Version**: 1.1.0  
**Last Updated**: 2026-06-19  
**Purpose**: Machine-readable API specification for MCP Server generation

---

## Server Metadata

```json
{
  "name": "cemex-procurement",
  "version": "1.1.0",
  "description": "CEMEX Procurement Management System API - Complete procurement workflow management with multi-vendor quote comparison",
  "baseUrl": "http://localhost:8080",
  "authentication": "none",
  "protocol": "http",
  "contentType": "application/json"
}
```

---

## Resource Definitions

### 1. Location Resource

**Endpoint**: `/api/locations`

**Schema**:
```json
{
  "location_id": "integer (primary key)",
  "name": "string (required)",
  "location_type": "enum ['Plant', 'Office', 'Warehouse', 'Distribution Center'] (required)",
  "address": "string (required)",
  "city": "string",
  "state": "string",
  "country": "string",
  "postal_code": "string",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Operations**:
- `list`: GET `/api/locations` - Query params: location_type, city, state
- `get`: GET `/api/locations/{id}`
- `create`: POST `/api/locations` - Required: name, location_type, address
- `update`: PUT `/api/locations/{id}`
- `delete`: DELETE `/api/locations/{id}`

---

### 2. User Resource

**Endpoint**: `/api/users`

**Schema**:
```json
{
  "user_id": "integer (primary key)",
  "name": "string (required)",
  "role": "string (required)",
  "manager_id": "integer (foreign key -> user_id, nullable)",
  "manager_name": "string (computed)",
  "location_id": "integer (foreign key -> location_id, required)",
  "location_name": "string (computed)",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Operations**:
- `list`: GET `/api/users` - Query params: role, location_id, manager_id
- `get`: GET `/api/users/{id}`
- `create`: POST `/api/users` - Required: name, role, location_id
- `update`: PUT `/api/users/{id}`
- `delete`: DELETE `/api/users/{id}`
- `get_subordinates`: GET `/api/users/{id}/subordinates`
- `get_requested_maintenance_orders`: GET `/api/users/{id}/maintenance-orders/requested` - Query params: status, start_date, end_date, limit, offset
- `get_assigned_maintenance_orders`: GET `/api/users/{id}/maintenance-orders/assigned` - Query params: status, start_date, end_date, limit, offset
- `get_purchase_orders`: GET `/api/users/{id}/purchase-orders` - Query params: status, order_type, start_date, end_date, limit, offset
- `get_vouchers`: GET `/api/users/{id}/vouchers` - Query params: status, start_date, end_date, limit, offset
- `get_purchase_requests`: GET `/api/users/{id}/purchase-requests` - Query params: status, request_type, start_date, end_date, limit, offset

---

### 3. Vendor Resource

**Endpoint**: `/api/vendors`

**Schema**:
```json
{
  "vendor_id": "integer (primary key)",
  "vendor_name": "string (required)",
  "contact_name": "string",
  "contact_email": "string",
  "contact_phone": "string",
  "address": "string",
  "locations": "array[integer] (location_ids)",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Operations**:
- `list`: GET `/api/vendors`
- `get`: GET `/api/vendors/{id}`
- `create`: POST `/api/vendors` - Required: vendor_name, Optional: location_ids[]
- `update`: PUT `/api/vendors/{id}`
- `delete`: DELETE `/api/vendors/{id}`
- `add_location`: POST `/api/vendors/{id}/locations` - Body: {location_id}
- `remove_location`: DELETE `/api/vendors/{vendor_id}/locations/{location_id}`

---

### 4. Material Resource

**Endpoint**: `/api/materials`

**Schema**:
```json
{
  "material_id": "integer (primary key)",
  "internal_code": "string (unique, required)",
  "picture_url": "string (nullable, max 500 chars)",
  "short_description": "string (required)",
  "long_description": "string",
  "unit_of_measure": "string (required)",
  "vendor_id": "integer (foreign key -> vendor_id, required)",
  "vendor_name": "string (computed)",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Operations**:
- `list`: GET `/api/materials` - Query params: vendor_id
- `get`: GET `/api/materials/{id}`
- `get_by_code`: GET `/api/materials/code/{code}`
- `create`: POST `/api/materials` - Required: internal_code, short_description, unit_of_measure, vendor_id
- `update`: PUT `/api/materials/{id}`
- `delete`: DELETE `/api/materials/{id}`

---

### 5. Service Resource

**Endpoint**: `/api/services`

**Schema**:
```json
{
  "service_id": "integer (primary key)",
  "short_description": "string (required)",
  "long_description": "string",
  "vendors": "array[integer] (vendor_ids)",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Operations**:
- `list`: GET `/api/services`
- `get`: GET `/api/services/{id}`
- `create`: POST `/api/services` - Required: short_description, Optional: vendor_ids[]
- `update`: PUT `/api/services/{id}`
- `delete`: DELETE `/api/services/{id}`
- `add_vendor`: POST `/api/services/{id}/vendors` - Body: {vendor_id}
- `remove_vendor`: DELETE `/api/services/{service_id}/vendors/{vendor_id}`

---

### 6. Inventory Resource

**Endpoint**: `/api/inventory`

**Schema**:
```json
{
  "inventory_id": "integer (primary key)",
  "material_id": "integer (foreign key -> material_id, required)",
  "material_code": "string (computed)",
  "material_name": "string (computed)",
  "location_id": "integer (foreign key -> location_id, required)",
  "location_name": "string (computed)",
  "quantity": "decimal (required)",
  "reorder_point": "decimal (required)",
  "unit_of_measure": "string (computed)",
  "status": "enum ['OK', 'Low Stock'] (computed)",
  "last_updated": "datetime"
}
```

**Operations**:
- `list`: GET `/api/inventory` - Query params: location_id, material_id
- `get`: GET `/api/inventory/{id}`
- `get_low_stock`: GET `/api/inventory/low-stock` - Query params: location_id
- `create`: POST `/api/inventory` - Required: material_id, location_id, quantity, reorder_point
- `update`: PUT `/api/inventory/{id}` - Updatable: quantity, reorder_point
- `delete`: DELETE `/api/inventory/{id}`

---

### 7. Maintenance Order Resource

**Endpoint**: `/api/maintenance-orders`

**Schema**:
```json
{
  "maintenance_order_id": "integer (primary key)",
  "order_name": "string (required)",
  "short_description": "string (required)",
  "long_description": "string",
  "equipment_name": "string (required)",
  "requestor_id": "integer (foreign key -> user_id, required)",
  "requestor_name": "string (computed)",
  "assigned_to_id": "integer (foreign key -> user_id, required)",
  "assigned_to_name": "string (computed)",
  "location_id": "integer (foreign key -> location_id, required)",
  "location_name": "string (computed)",
  "request_date": "date (required)",
  "execution_date": "date",
  "status": "enum ['Pending', 'In Progress', 'Completed', 'Cancelled'] (required)",
  "materials": "array[{material_id, material_code, short_description, quantity_used}]",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Operations**:
- `list`: GET `/api/maintenance-orders` - Query params: status, location_id, requestor_id, assigned_to_id
- `get`: GET `/api/maintenance-orders/{id}`
- `create`: POST `/api/maintenance-orders` - Required: order_name, short_description, equipment_name, requestor_id, assigned_to_id, location_id, request_date, Optional: materials[]
- `update`: PUT `/api/maintenance-orders/{id}`
- `delete`: DELETE `/api/maintenance-orders/{id}`
- `add_material`: POST `/api/maintenance-orders/{id}/materials` - Body: {material_id, quantity_used}
- `remove_material`: DELETE `/api/maintenance-orders/{order_id}/materials/{material_id}`

---

### 8. Purchase Order Resource

**Endpoint**: `/api/purchase-orders`

**Schema**:
```json
{
  "purchase_order_id": "integer (primary key)",
  "requestor_id": "integer (foreign key -> user_id, required)",
  "requestor_name": "string (computed)",
  "location_id": "integer (foreign key -> location_id, required)",
  "location_name": "string (computed)",
  "order_type": "enum ['Material', 'Service'] (required)",
  "request_date": "date (required)",
  "fulfillment_date": "date",
  "total_cost": "decimal (computed)",
  "status": "enum ['Pending', 'Approved', 'Fulfilled', 'Cancelled'] (required)",
  "materials": "array[{material_id, material_code, material_name, quantity, unit_cost}]",
  "services": "array[{service_id, short_description, cost}]",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Operations**:
- `list`: GET `/api/purchase-orders` - Query params: status, order_type, location_id, requestor_id
- `get`: GET `/api/purchase-orders/{id}`
- `create`: POST `/api/purchase-orders` - Required: requestor_id, location_id, order_type, request_date, Either: materials[] OR services[]
- `update`: PUT `/api/purchase-orders/{id}`
- `delete`: DELETE `/api/purchase-orders/{id}`
- `add_material`: POST `/api/purchase-orders/{id}/materials` - Body: {material_id, quantity, unit_cost}
- `add_service`: POST `/api/purchase-orders/{id}/services` - Body: {service_id, cost}

---

### 9. Purchase Request Resource (NEW v1.1.0)

**Endpoint**: `/api/purchase-requests`

**Schema**:
```json
{
  "purchase_request_id": "integer (primary key)",
  "requestor_id": "integer (foreign key -> user_id, required)",
  "requestor_name": "string (computed)",
  "request_type": "enum ['Material', 'Service'] (required)",
  "status": "enum ['Draft', 'Pending Quotes', 'Quotes Received', 'Approved', 'Rejected', 'Converted'] (required)",
  "title": "string (required, max 200 chars)",
  "description": "text",
  "justification": "text",
  "estimated_budget": "decimal",
  "required_by_date": "date",
  "materials": "array[{material_id, material_code, material_name, quantity}]",
  "services": "array[{service_id, short_description, description}]",
  "vendors": "array[{vendor_id, vendor_name, quote_status, quoted_price, quote_date, notes}]",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Vendor Quote Schema**:
```json
{
  "vendor_id": "integer (foreign key -> vendor_id)",
  "vendor_name": "string (computed)",
  "quote_status": "enum ['Pending', 'Received', 'Selected', 'Declined']",
  "quoted_price": "decimal (nullable)",
  "quote_date": "date (nullable)",
  "notes": "text"
}
```

**Operations**:
- `list`: GET `/api/purchase-requests` - Query params: status, request_type, requestor_id
- `get`: GET `/api/purchase-requests/{id}`
- `create`: POST `/api/purchase-requests` - Required: requestor_id, request_type, title, Either: materials[] OR services[]
- `update`: PUT `/api/purchase-requests/{id}`
- `delete`: DELETE `/api/purchase-requests/{id}` - Only allowed for "Draft" status
- `add_vendor`: POST `/api/purchase-requests/{id}/vendors` - Body: {vendor_id, notes?}
- `update_vendor_quote`: PUT `/api/purchase-requests/{id}/vendors/{vendor_id}` - Body: {quote_status, quoted_price?, quote_date?, notes?}
- `remove_vendor`: DELETE `/api/purchase-requests/{id}/vendors/{vendor_id}`
- `get_vendors`: GET `/api/purchase-requests/{id}/vendors`
- `approve`: POST `/api/purchase-requests/{id}/approve` - Changes status to "Approved"
- `convert_to_po`: POST `/api/purchase-requests/{id}/convert-to-po` - Body: {selected_vendor_id}, Creates Purchase Order

**Workflow**:
1. Create request (status: Draft)
2. Add vendors (status: Pending Quotes)
3. Update vendor quotes (status: Quotes Received)
4. Select best quote (vendor quote_status: Selected)
5. Approve request (status: Approved)
6. Convert to PO (status: Converted, creates new Purchase Order)

---

### 10. Voucher Resource

**Endpoint**: `/api/vouchers`

**Schema**:
```json
{
  "voucher_id": "integer (primary key)",
  "qr_code": "string (unique, auto-generated)",
  "recipient_id": "integer (foreign key -> user_id, required)",
  "recipient_name": "string (computed)",
  "inventory_id": "integer (foreign key -> inventory_id, required)",
  "material_code": "string (computed)",
  "material_name": "string (computed)",
  "location_name": "string (computed)",
  "issue_date": "date (required)",
  "expiry_date": "date (required)",
  "status": "enum ['Active', 'Used', 'Expired', 'Cancelled'] (required)",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Operations**:
- `list`: GET `/api/vouchers` - Query params: status, user_id
- `get`: GET `/api/vouchers/{id}`
- `get_by_qr`: GET `/api/vouchers/qr/{qr_code}`
- `create`: POST `/api/vouchers` - Required: user_id, qr_code, inventory_id, issue_date, expiry_date (auto-generates QR code)
- `update`: PUT `/api/vouchers/{id}`
- `delete`: DELETE `/api/vouchers/{id}`

---

### 11. Agreement Resource

**Endpoint**: `/api/agreements`

**Schema**:
```json
{
  "agreement_id": "integer (primary key)",
  "agreement_name": "string (required)",
  "location_id": "integer (foreign key -> location_id, required)",
  "location_name": "string (computed)",
  "start_date": "date (required)",
  "end_date": "date (required)",
  "status": "enum ['Active', 'Expired', 'Terminated'] (required)",
  "materials": "array[integer] (material_ids)",
  "services": "array[integer] (service_ids)",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

**Operations**:
- `list`: GET `/api/agreements` - Query params: status, location_id
- `get`: GET `/api/agreements/{id}`
- `create`: POST `/api/agreements` - Required: agreement_name, location_id, start_date, end_date, Optional: material_ids[], service_ids[]
- `update`: PUT `/api/agreements/{id}`
- `delete`: DELETE `/api/agreements/{id}`
- `add_material`: POST `/api/agreements/{id}/materials` - Body: {material_id}
- `add_service`: POST `/api/agreements/{id}/services` - Body: {service_id}

---

## System Endpoints

### Health Check
```json
{
  "endpoint": "/health",
  "method": "GET",
  "description": "Container health monitoring",
  "response": {
    "status": "string",
    "service": "string",
    "version": "string"
  }
}
```

### Dashboard Statistics
```json
{
  "endpoint": "/api/stats",
  "method": "GET",
  "description": "Real-time system metrics",
  "response": {
    "total_locations": "integer",
    "total_users": "integer",
    "total_vendors": "integer",
    "total_materials": "integer",
    "total_services": "integer",
    "total_inventory_items": "integer",
    "low_stock_items": "integer",
    "total_maintenance_orders": "integer",
    "pending_maintenance_orders": "integer",
    "total_purchase_orders": "integer",
    "pending_purchase_orders": "integer",
    "total_purchase_requests": "integer",
    "pending_purchase_requests": "integer",
    "total_vouchers": "integer",
    "active_vouchers": "integer",
    "total_agreements": "integer",
    "active_agreements": "integer"
  }
}
```

---

## Common Patterns

### Response Format

**Success**:
```json
{
  "success": true,
  "data": {},
  "message": "optional"
}
```

**Error**:
```json
{
  "success": false,
  "error": "string",
  "code": "ERROR_CODE"
}
```

### Pagination Response

```json
{
  "success": true,
  "data": [],
  "pagination": {
    "total": "integer",
    "limit": "integer",
    "offset": "integer"
  }
}
```

### Query Parameters

**Common across endpoints**:
- `status` - Filter by status
- `location_id` - Filter by location
- `start_date` - Filter by date >= (ISO 8601)
- `end_date` - Filter by date <= (ISO 8601)
- `limit` - Pagination limit (default: 100)
- `offset` - Pagination offset (default: 0)

---

## Error Codes

```json
{
  "VALIDATION_ERROR": {
    "http_status": 400,
    "description": "Input validation failed"
  },
  "NOT_FOUND": {
    "http_status": 404,
    "description": "Resource not found"
  },
  "DUPLICATE_ENTRY": {
    "http_status": 400,
    "description": "Duplicate record"
  },
  "DATABASE_ERROR": {
    "http_status": 500,
    "description": "Database operation failed"
  },
  "INSUFFICIENT_INVENTORY": {
    "http_status": 400,
    "description": "Not enough inventory"
  },
  "INVALID_REFERENCE": {
    "http_status": 400,
    "description": "Referenced entity doesn't exist"
  },
  "BUSINESS_RULE_VIOLATION": {
    "http_status": 400,
    "description": "Business logic constraint violated"
  },
  "INVALID_STATUS_TRANSITION": {
    "http_status": 400,
    "description": "Invalid status change"
  }
}
```

---

## Database Schema

### Tables (21 total)

**Main Tables (11)**:
1. `location` - Physical locations
2. `user` - System users
3. `vendor` - Suppliers
4. `materials` - Material catalog
5. `services` - Service catalog
6. `inventory` - Material inventory
7. `maintenanceorders` - Maintenance work orders
8. `purchaseorders` - Purchase orders
9. `purchaserequests` - Purchase requests (NEW v1.1.0)
10. `vouchers` - QR code vouchers
11. `agreements` - Contracts

**Junction Tables (10)**:
1. `vendorlocation` - Vendor-Location associations
2. `servicevendor` - Service-Vendor associations
3. `maintenanceordermaterials` - Materials in maintenance orders
4. `purchaseordermaterials` - Materials in purchase orders
5. `purchaseorderservices` - Services in purchase orders
6. `purchaserequestmaterials` - Materials in purchase requests (NEW v1.1.0)
7. `purchaserequestservices` - Services in purchase requests (NEW v1.1.0)
8. `purchaserequestvendors` - Vendor quotes for purchase requests (NEW v1.1.0)
9. `agreementmaterials` - Materials in agreements
10. `agreementservices` - Services in agreements

---

## MCP Server Implementation Notes

### Tool Definitions

Each resource operation should be exposed as an MCP tool with:
- **Name**: `{resource}_{operation}` (e.g., `purchase_request_create`, `material_list`)
- **Description**: Clear description of what the tool does
- **Input Schema**: JSON schema for required/optional parameters
- **Output Schema**: Expected response format

### Example Tool Definition

```json
{
  "name": "purchase_request_create",
  "description": "Create a new purchase request for materials or services with multi-vendor quote support",
  "inputSchema": {
    "type": "object",
    "properties": {
      "requestor_id": {"type": "integer", "description": "ID of requesting user"},
      "request_type": {"type": "string", "enum": ["Material", "Service"]},
      "title": {"type": "string", "maxLength": 200},
      "description": {"type": "string"},
      "justification": {"type": "string"},
      "estimated_budget": {"type": "number"},
      "required_by_date": {"type": "string", "format": "date"},
      "materials": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "material_id": {"type": "integer"},
            "quantity": {"type": "number"}
          }
        }
      },
      "services": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "service_id": {"type": "integer"},
            "description": {"type": "string"}
          }
        }
      }
    },
    "required": ["requestor_id", "request_type", "title"]
  }
}
```

### Resource Definitions

Each resource should be exposed as an MCP resource with:
- **URI**: `cemex:///{resource}/{id}` (e.g., `cemex:///purchase-requests/1`)
- **Name**: Human-readable name
- **Description**: What the resource represents
- **MIME Type**: `application/json`

### Prompts

Suggested prompts for common workflows:
1. **Create Purchase Request**: Guide user through creating a purchase request with materials/services
2. **Compare Vendor Quotes**: Retrieve and compare quotes for a purchase request
3. **Check Low Stock**: Identify and report low stock items
4. **User Dashboard**: Retrieve all pending items for a user
5. **Approve Purchase Request**: Workflow for approving and converting to PO

---

## Version History

### v1.1.0 (2026-06-19)
- Added Purchase Request resource with 11 endpoints
- Added 5 user-specific endpoints for personalized data retrieval
- Added `picture_url` field to Material resource
- Enhanced filtering and pagination support

### v1.0.0 (2026-06-18)
- Initial release with 10 core resources
- 50+ API endpoints
- Complete CRUD operations for all entities

---

**End of MCP Server API Specification**

For implementation details, see:
- [API_Complete_Reference.md](API_Complete_Reference.md) - Human-readable API documentation
- [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md) - Complete project context
- [Database Schema](../database/init_mysql_lowercase.sql) - Complete database schema