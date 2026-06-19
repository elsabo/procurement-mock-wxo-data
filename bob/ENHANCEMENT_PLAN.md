# CEMEX Procurement System - Enhancement Plan

**Date**: 2026-06-19  
**Status**: Planning Phase  
**Estimated Effort**: 3-4 hours

---

## Overview

Three major enhancements to the CEMEX Procurement Management System:

1. **Purchase Request Entity** - New entity similar to Purchase Order but with multi-vendor quote support
2. **Material Pictures** - Add image URL support to Materials entity
3. **User-Specific Endpoints** - New API endpoints to get user-related data

---

## Enhancement 1: Purchase Request Entity

### Description
Create a new `PurchaseRequest` entity that allows users to request quotes from multiple vendors before creating a Purchase Order. This represents the pre-procurement phase where vendors are evaluated.

### Key Differences from Purchase Order
- **Multiple Vendors**: Can associate multiple vendors for quote comparison
- **Quote Status**: Tracks quote responses from each vendor
- **Pre-Approval**: Requires approval before converting to Purchase Order
- **No Fulfillment**: Doesn't track fulfillment, only quote gathering

### Database Schema

#### Main Table: `purchaserequests`
```sql
CREATE TABLE purchaserequests (
    purchase_request_id INT AUTO_INCREMENT PRIMARY KEY,
    requestor_id INT NOT NULL,
    location_id INT NOT NULL,
    request_type ENUM('Material', 'Service') NOT NULL,
    request_date DATE NOT NULL,
    required_by_date DATE,
    justification TEXT,
    status ENUM('Draft', 'Pending Quotes', 'Quotes Received', 'Approved', 'Rejected', 'Converted') DEFAULT 'Draft',
    approved_by_id INT,
    approval_date DATE,
    converted_to_po_id INT,
    total_estimated_cost DECIMAL(12,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (requestor_id) REFERENCES user(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE RESTRICT,
    FOREIGN KEY (approved_by_id) REFERENCES user(user_id) ON DELETE SET NULL,
    FOREIGN KEY (converted_to_po_id) REFERENCES purchaseorders(purchase_order_id) ON DELETE SET NULL,
    INDEX idx_pr_requestor (requestor_id),
    INDEX idx_pr_location (location_id),
    INDEX idx_pr_status (status)
);
```

#### Junction Table: `purchaserequestvendors`
```sql
CREATE TABLE purchaserequestvendors (
    pr_vendor_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_request_id INT NOT NULL,
    vendor_id INT NOT NULL,
    quote_status ENUM('Pending', 'Received', 'Declined', 'Selected') DEFAULT 'Pending',
    quoted_amount DECIMAL(12,2),
    quote_date DATE,
    quote_notes TEXT,
    FOREIGN KEY (purchase_request_id) REFERENCES purchaserequests(purchase_request_id) ON DELETE CASCADE,
    FOREIGN KEY (vendor_id) REFERENCES vendor(vendor_id) ON DELETE RESTRICT,
    UNIQUE KEY unique_pr_vendor (purchase_request_id, vendor_id)
);
```

#### Junction Table: `purchaserequestmaterials`
```sql
CREATE TABLE purchaserequestmaterials (
    pr_material_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_request_id INT NOT NULL,
    material_id INT NOT NULL,
    quantity DECIMAL(10,2) NOT NULL,
    estimated_unit_cost DECIMAL(10,2),
    FOREIGN KEY (purchase_request_id) REFERENCES purchaserequests(purchase_request_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES materials(material_id) ON DELETE RESTRICT
);
```

#### Junction Table: `purchaserequestservices`
```sql
CREATE TABLE purchaserequestservices (
    pr_service_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_request_id INT NOT NULL,
    service_id INT NOT NULL,
    estimated_cost DECIMAL(10,2),
    FOREIGN KEY (purchase_request_id) REFERENCES purchaserequests(purchase_request_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE RESTRICT
);
```

### SQLAlchemy Models

**File**: `app/models/purchase_request.py`

Classes to create:
1. `PurchaseRequest` - Main model
2. `PurchaseRequestVendor` - Vendor quotes junction
3. `PurchaseRequestMaterial` - Materials junction
4. `PurchaseRequestService` - Services junction

### API Endpoints

**File**: `app/routes/purchase_requests.py`

#### CRUD Endpoints
- `GET /api/purchase-requests` - List all purchase requests (with filters)
- `GET /api/purchase-requests/<id>` - Get specific purchase request with all details
- `POST /api/purchase-requests` - Create new purchase request
- `PUT /api/purchase-requests/<id>` - Update purchase request
- `DELETE /api/purchase-requests/<id>` - Delete purchase request

#### Specialized Endpoints
- `POST /api/purchase-requests/<id>/vendors` - Add vendor to request
- `PUT /api/purchase-requests/<id>/vendors/<vendor_id>` - Update vendor quote
- `POST /api/purchase-requests/<id>/approve` - Approve request
- `POST /api/purchase-requests/<id>/convert-to-po` - Convert to Purchase Order
- `GET /api/purchase-requests/by-user/<user_id>` - Get user's purchase requests
- `GET /api/purchase-requests/by-location/<location_id>` - Get location's requests

### Sample Data
Generate 15-20 purchase requests with:
- Mix of Material and Service types
- Various statuses (Draft, Pending Quotes, Quotes Received, Approved)
- 2-4 vendors per request
- Realistic quote amounts and dates

---

## Enhancement 2: Material Pictures

### Description
Add support for material images/pictures via URL reference. This allows the system to display product images in the dashboard and API responses.

### Database Changes

#### Alter Materials Table
```sql
ALTER TABLE materials 
ADD COLUMN picture_url VARCHAR(500) AFTER long_description;
```

### Model Changes

**File**: `app/models/material.py`

Add field:
```python
picture_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
```

Update `to_dict()` method to include `picture_url` in response.

### API Changes

**File**: `app/routes/materials.py`

- Update POST endpoint to accept `picture_url`
- Update PUT endpoint to allow updating `picture_url`
- Ensure GET endpoints return `picture_url` in responses

### Sample Data
Update existing materials with sample image URLs:
- Use placeholder image service (e.g., `https://via.placeholder.com/300x300?text=Material+Name`)
- Or use realistic construction material images from public CDNs

### Dashboard Changes

**File**: `app/templates/dashboard/materials.html`

Add image column to materials table showing thumbnail if `picture_url` exists.

---

## Enhancement 3: User-Specific Endpoints

### Description
Add new API endpoints to retrieve user-related data across multiple entities. This simplifies client applications by providing user-centric views.

### New Endpoints

**File**: `app/routes/users.py`

#### 1. Requested Maintenance Orders
```
GET /api/users/<user_id>/maintenance-orders/requested
```
Returns all maintenance orders where user is the requestor.

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "maintenance_order_id": 1,
      "equipment_name": "Mixer A1",
      "status": "In Progress",
      "request_date": "2024-01-15",
      ...
    }
  ],
  "count": 5
}
```

#### 2. Assigned Maintenance Orders
```
GET /api/users/<user_id>/maintenance-orders/assigned
```
Returns all maintenance orders assigned to the user.

**Response**: Same structure as requested orders.

#### 3. Purchase Orders
```
GET /api/users/<user_id>/purchase-orders
```
Returns all purchase orders created by the user.

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "purchase_order_id": 1,
      "order_type": "Material",
      "status": "Approved",
      "total_cost": 15000.00,
      ...
    }
  ],
  "count": 8
}
```

#### 4. Vouchers
```
GET /api/users/<user_id>/vouchers
```
Returns all vouchers created by the user.

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "voucher_id": 1,
      "voucher_type": "Entry",
      "status": "Approved",
      "qr_code": "base64_encoded_image",
      ...
    }
  ],
  "count": 12
}
```

#### 5. Purchase Requests (New Entity)
```
GET /api/users/<user_id>/purchase-requests
```
Returns all purchase requests created by the user.

**Response**:
```json
{
  "success": true,
  "data": [
    {
      "purchase_request_id": 1,
      "request_type": "Material",
      "status": "Pending Quotes",
      "vendors_count": 3,
      ...
    }
  ],
  "count": 6
}
```

### Query Parameters
All endpoints support:
- `status` - Filter by status
- `start_date` - Filter by date range (start)
- `end_date` - Filter by date range (end)
- `limit` - Limit results (default: 100)
- `offset` - Pagination offset

### Implementation Notes
- Use existing relationships in User model
- Add efficient database queries with proper joins
- Include related entity details (location names, material names, etc.)
- Return consistent JSON structure across all endpoints

---

## Implementation Order

### Phase 1: Database & Models (30 min)
1. Create SQL migration script for all changes
2. Create `PurchaseRequest` model and related junction models
3. Update `Material` model with `picture_url`
4. Update `User` model relationships for purchase requests

### Phase 2: API Routes (45 min)
1. Create `app/routes/purchase_requests.py` with all CRUD endpoints
2. Update `app/routes/materials.py` to handle `picture_url`
3. Add user-specific endpoints to `app/routes/users.py`
4. Register new blueprint in `app/__init__.py`

### Phase 3: Sample Data (30 min)
1. Create SQL script with purchase request sample data
2. Update materials with sample image URLs
3. Ensure data relationships are consistent

### Phase 4: Documentation (30 min)
1. Update `PROJECT_CONTEXT.md` with new entity
2. Update `API_Reference.md` with new endpoints
3. Update `README.md` with new features
4. Create API examples for new endpoints

### Phase 5: Dashboard Integration (45 min)
1. Create purchase requests dashboard page
2. Update materials page to show images
3. Add user profile page showing all related data
4. Update navigation and statistics

### Phase 6: Testing (30 min)
1. Test all new API endpoints
2. Verify database constraints
3. Test user-specific endpoints with various filters
4. Verify dashboard displays correctly

---

## Files to Create/Modify

### New Files
- `app/models/purchase_request.py` (250 lines)
- `app/routes/purchase_requests.py` (400 lines)
- `database/migrations/add_purchase_requests.sql` (150 lines)
- `database/migrations/add_material_pictures.sql` (20 lines)
- `database/sample_data/purchase_requests.sql` (200 lines)
- `app/templates/dashboard/purchase_requests.html` (150 lines)
- `app/templates/dashboard/partials/purchase_requests_table.html` (80 lines)

### Modified Files
- `app/models/material.py` - Add picture_url field
- `app/models/user.py` - Add purchase_requests relationship
- `app/routes/materials.py` - Handle picture_url in CRUD
- `app/routes/users.py` - Add 5 new user-specific endpoints
- `app/__init__.py` - Register purchase_requests blueprint
- `app/templates/dashboard/materials.html` - Show material images
- `PROJECT_CONTEXT.md` - Document new entity and endpoints
- `README.md` - Update features list
- `docs/API_Reference.md` - Document new endpoints

---

## Success Criteria

### Enhancement 1: Purchase Request
- ✅ Database tables created with proper relationships
- ✅ SQLAlchemy models with all relationships working
- ✅ All CRUD endpoints functional
- ✅ Multi-vendor quote tracking working
- ✅ Conversion to Purchase Order working
- ✅ Sample data populated
- ✅ Dashboard page created

### Enhancement 2: Material Pictures
- ✅ Database column added
- ✅ Model updated with picture_url
- ✅ API accepts and returns picture_url
- ✅ Sample images added to existing materials
- ✅ Dashboard displays material images

### Enhancement 3: User Endpoints
- ✅ All 5 user-specific endpoints working
- ✅ Proper filtering and pagination
- ✅ Efficient database queries
- ✅ Consistent JSON responses
- ✅ Documentation updated

---

## Risk Mitigation

### Database Migration
- **Risk**: Breaking existing data
- **Mitigation**: Test migrations on local database first, backup production data

### Performance
- **Risk**: User endpoints may be slow with large datasets
- **Mitigation**: Add database indexes, implement pagination, use efficient joins

### API Compatibility
- **Risk**: Breaking existing API consumers
- **Mitigation**: Only add new endpoints/fields, don't modify existing ones

---

## Next Steps

1. Review and approve this plan
2. Switch to Code mode for implementation
3. Implement Phase 1 (Database & Models)
4. Test and verify before proceeding to Phase 2
5. Continue through all phases sequentially
