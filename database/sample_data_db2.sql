-- CEMEX Procurement Management System - DB2 Database Initialization Script
-- lowercase table names for DB2 compatibility
-- Supports both local DB2 container and IBM Cloud DB2 SaaS

-- ============================================================================
-- Drop Tables (in reverse order of dependencies)
-- ============================================================================


-- ============================================================================
-- *** NOTES: 
--            This script is intended for DB2 databases. It may not be 
--            compatible with other database systems. 
--
--            If the execution of this script stops with the following code:
--                  DB2 SQL Warning: SQLCODE=605, SQLSTATE=01550
--            at the command line for a DB2 prompt type
--                  FLUSH PACKAGE CACHE DYNAMIC;
--            this might happen in local dev instances
--
-- ===========================================================================

SET SCHEMA DB2INST1;



-- Drop junction tables first
DROP TABLE IF EXISTS agreementservices;
DROP TABLE IF EXISTS agreementmaterials;
DROP TABLE IF EXISTS purchaserequestservices;
DROP TABLE IF EXISTS purchaserequestmaterials;
DROP TABLE IF EXISTS purchaserequestvendors;
DROP TABLE IF EXISTS purchaseorderservices;
DROP TABLE IF EXISTS purchaseordermaterials;
DROP TABLE IF EXISTS maintenanceordermaterials;
DROP TABLE IF EXISTS servicevendor;
DROP TABLE IF EXISTS vendorlocation;

-- Drop main tables
DROP TABLE IF EXISTS vouchers;
DROP TABLE IF EXISTS agreements;
DROP TABLE IF EXISTS purchaserequests;
DROP TABLE IF EXISTS purchaseorders;
DROP TABLE IF EXISTS maintenanceorders;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS services;
DROP TABLE IF EXISTS materials;
DROP TABLE IF EXISTS vendor;
DROP TABLE IF EXISTS user;
DROP TABLE IF EXISTS users;

DROP TABLE IF EXISTS location;



-- ============================================================================
-- Core Entities
-- ============================================================================

-- Location Table (Plants and Offices)
CREATE TABLE location (
    location_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    name VARCHAR(100) NOT NULL,
    address VARCHAR(255) NOT NULL,
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'Mexico',
    postal_code VARCHAR(20),
    location_type VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (location_id),
    CONSTRAINT CHK_location_type CHECK (location_type IN ('Office', 'Plant'))
);

CREATE INDEX IDX_location_type ON location(location_type);
CREATE INDEX IDX_location_city ON location(city);

-- User Table
CREATE TABLE users (
    user_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    role VARCHAR(50) NOT NULL,
    manager_id INTEGER,
    location_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (user_id),
    FOREIGN KEY (manager_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE RESTRICT
);

CREATE INDEX IDX_user_loc ON users(location_id);
CREATE INDEX IDX_user_mang ON users(manager_id);
CREATE INDEX IDX_user_role ON users(role);

-- Vendor Table
CREATE TABLE vendor (
    vendor_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    VENDOR_name VARCHAR(200) NOT NULL,
    CONTACT_name VARCHAR(100),
    CONTACT_email VARCHAR(100),
    contact_phone VARCHAR(20),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'Mexico',
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (vendor_id)
);

CREATE INDEX IDX_vendor_name ON vendor(vendor_name);

-- VendorLocation Junction Table (Many-to-Many: Vendor <-> Location)
CREATE TABLE vendorlocation (
    vendor_location_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    vendor_id INTEGER NOT NULL,
    location_id INTEGER NOT NULL,
    PRIMARY KEY (vendor_location_id),
    FOREIGN KEY (vendor_id) REFERENCES vendor(vendor_id) ON DELETE CASCADE,
    FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE CASCADE,
    UNIQUE (vendor_id, location_id)
);

-- Materials Table
CREATE TABLE materials (
    material_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    internal_code VARCHAR(50) NOT NULL UNIQUE,
    short_description VARCHAR(100) NOT NULL,
    long_description CLOB,
    picture_url VARCHAR(500),
    unit_of_measure VARCHAR(20) NOT NULL,
    vendor_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (material_id),
    FOREIGN KEY (vendor_id) REFERENCES vendor(vendor_id) ON DELETE RESTRICT
);

CREATE INDEX IDX_m_code ON materials(internal_code);


-- Services Table

CREATE TABLE services (
    service_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    short_description VARCHAR(100) NOT NULL,
    long_description CLOB,
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (service_id)
);


-- ServiceVendor Junction Table (Many-to-Many: Service <-> Vendor)
CREATE TABLE servicevendor (
    SERVICE_vendor_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    service_id INTEGER NOT NULL,
    vendor_id INTEGER NOT NULL,
    PRIMARY KEY (SERVICE_vendor_id),
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE CASCADE,
    FOREIGN KEY (vendor_id) REFERENCES vendor(vendor_id) ON DELETE CASCADE,
    UNIQUE (service_id, vendor_id)
);

-- Inventory Table
CREATE TABLE inventory (
    inventory_ID INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    material_id INTEGER NOT NULL,
    location_id INTEGER NOT NULL,
    quantity DECIMAL(10,2) NOT NULL DEFAULT 0, 
    reorder_point DECIMAL(10,2) NOT NULL,
    last_updated TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (inventory_ID),
    FOREIGN KEY (material_id) REFERENCES materials(material_id) ON DELETE RESTRICT,
    FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE RESTRICT,
    UNIQUE (material_id, location_id)
);

CREATE INDEX IDX_invtry_mat ON inventory(material_id);
CREATE INDEX IDX_invtry_loc ON inventory(location_id);
CREATE INDEX IDX_invtry_stok_low ON inventory(quantity, reorder_point);

-- ============================================================================
-- OPERATIONAL ENTITIES
-- ============================================================================

-- MaintenanceOrders Table
CREATE TABLE maintenanceorders (
    maintenance_order_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    ORDER_name VARCHAR(100) NOT NULL,
    short_description VARCHAR(200) NOT NULL,
    long_description CLOB,
    equipment_name VARCHAR(100) NOT NULL,
    requestor_id INTEGER NOT NULL,
    assigned_to_id INTEGER,
    location_id INTEGER NOT NULL,
    request_date DATE NOT NULL,
    execution_date DATE,
    status VARCHAR(20) DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (maintenance_order_id),
    FOREIGN KEY (requestor_id) REFERENCES users(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (assigned_to_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE RESTRICT,
    CONSTRAINT CHK_MO_status CHECK (status IN ('Pending', 'In Progress', 'Completed', 'Cancelled'))
);

CREATE INDEX IDX_mo_requestor ON maintenanceorders(requestor_id);
CREATE INDEX IDX_mo_assign ON maintenanceorders(assigned_to_id);
CREATE INDEX IDX_mo_loc ON maintenanceorders(location_id);
CREATE INDEX IDX_mo_status ON maintenanceorders(status);
CREATE INDEX IDX_mo_req_date ON maintenanceorders(request_date);

-- MaintenanceOrderMaterials Junction Table
CREATE TABLE maintenanceordermaterials (
    mo_material_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    maintenance_order_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    quantity_used DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (mo_material_id),
    FOREIGN KEY (maintenance_order_id) REFERENCES maintenanceorders(maintenance_order_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES materials(material_id) ON DELETE RESTRICT
);

-- PurchaseOrders Table
CREATE TABLE purchaseorders (
    purchase_order_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    requestor_id INTEGER NOT NULL,
    location_id INTEGER NOT NULL,
    order_type VARCHAR(20) NOT NULL,
    request_date DATE NOT NULL,
    fulfillment_date DATE,
    total_cost DECIMAL(12,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (purchase_order_id),
    FOREIGN KEY (requestor_id) REFERENCES users(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE RESTRICT,
    CONSTRAINT CHK_PO_TYPE CHECK (ORDER_TYPE IN ('Material', 'Service')),
    CONSTRAINT CHK_PO_status CHECK (status IN ('Pending', 'Approved', 'Fulfilled', 'Cancelled'))
);

CREATE INDEX IDX_po_requestor ON purchaseorders(requestor_id);
CREATE INDEX IDX_po_loc ON purchaseorders(location_id);
CREATE INDEX IDX_po_status ON purchaseorders(status);
CREATE INDEX IDX_po_request_date ON purchaseorders(request_date);
CREATE INDEX IDX_po_type ON purchaseorders(ORDER_TYPE);


-- PurchaseOrderMaterials Junction Table
CREATE TABLE purchaseordermaterials (
    PO_material_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    purchase_order_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    quantity DECIMAL(10,2) NOT NULL,
    unit_cost DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (PO_material_id),
    FOREIGN KEY (purchase_order_id) REFERENCES purchaseorders(purchase_order_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES materials(material_id) ON DELETE RESTRICT
);

-- PurchaseOrderServices Junction Table
CREATE TABLE purchaseorderservices (
    po_service_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    purchase_order_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    cost DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (po_service_id),
    FOREIGN KEY (purchase_order_id) REFERENCES purchaseorders(purchase_order_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE RESTRICT
);

-- PurchaseRequests Table (New in v1.1.0)
CREATE TABLE purchaserequests (
    purchase_request_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    requestor_id INTEGER NOT NULL,
    location_id INTEGER NOT NULL,
    request_type VARCHAR(20) NOT NULL,
    request_date DATE NOT NULL,
    required_by_date DATE,
    justification CLOB,
    status VARCHAR(20) DEFAULT 'Draft',
    approved_by_id INTEGER,
    approval_date DATE,
    converted_to_po_id INTEGER,
    total_estimated_cost DECIMAL(12,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (purchase_request_id),
    FOREIGN KEY (requestor_id) REFERENCES users(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE RESTRICT,
    FOREIGN KEY (approved_by_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (converted_to_po_id) REFERENCES purchaseorders(purchase_order_id) ON DELETE SET NULL,
    CONSTRAINT CHK_PR_TYPE CHECK (request_type IN ('Material', 'Service')),
    CONSTRAINT CHK_PR_status CHECK (status IN ('Draft', 'Pending Quotes', 'Quotes Received', 'Approved', 'Rejected', 'Converted'))
);

CREATE INDEX IDX_PR_REQUESTOR ON purchaserequests(requestor_id);
CREATE INDEX IDX_PR_LOCATION ON purchaserequests(location_id);
CREATE INDEX IDX_PR_status ON purchaserequests(status);
CREATE INDEX IDX_PR_request_date ON purchaserequests(request_date);

-- PurchaseRequestVendors Junction Table (Multi-Vendor Support)
CREATE TABLE purchaserequestvendors (
    pr_vendor_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    purchase_request_id INTEGER NOT NULL,
    vendor_id INTEGER NOT NULL,
    quote_status VARCHAR(20) DEFAULT 'Pending',
    quoted_amount DECIMAL(12,2),
    quote_date DATE,
    quote_notes CLOB,
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (pr_vendor_id),
    FOREIGN KEY (purchase_request_id) REFERENCES purchaserequests(purchase_request_id) ON DELETE CASCADE,
    FOREIGN KEY (vendor_id) REFERENCES vendor(vendor_id) ON DELETE RESTRICT,
    UNIQUE (purchase_request_id, vendor_id),
    CONSTRAINT CHK_PRV_status CHECK (QUOTE_status IN ('Pending', 'Received', 'Declined', 'Selected'))
);

CREATE INDEX IDX_PRV_status ON purchaserequestvendors(quote_status);

-- PurchaseRequestMaterials Junction Table
CREATE TABLE purchaserequestmaterials (
    pr_material_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    purchase_request_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    quantity DECIMAL(10,2) NOT NULL,
    ESTIMATED_unit_cost DECIMAL(10,2),
    PRIMARY KEY (pr_material_id),
    FOREIGN KEY (purchase_request_id) REFERENCES purchaserequests(purchase_request_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES materials(material_id) ON DELETE RESTRICT
);

CREATE INDEX IDX_PRM_REQUEST ON purchaserequestmaterials(purchase_request_id);
CREATE INDEX IDX_PRM_MATERIAL ON purchaserequestmaterials(material_id);

-- PurchaseRequestServices Junction Table
CREATE TABLE purchaserequestservices (
    pr_service_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    purchase_request_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    ESTIMATED_cost DECIMAL(10,2),
    PRIMARY KEY (pr_service_id),
    FOREIGN KEY (purchase_request_id) REFERENCES purchaserequests(purchase_request_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE RESTRICT
);

CREATE INDEX IDX_prs_request ON purchaserequestservices(purchase_request_id);
CREATE INDEX IDX_prs_service ON purchaserequestservices(service_id);

-- Vouchers Table
CREATE TABLE vouchers (
    voucher_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    inventory_ID INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    qr_code VARCHAR(255) NOT NULL UNIQUE,
    issue_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (voucher_id),
    FOREIGN KEY (inventory_ID) REFERENCES inventory(inventory_ID) ON DELETE RESTRICT,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE RESTRICT,
    CONSTRAINT CHK_VOUCHER_status CHECK (status IN ('Active', 'Used', 'Expired', 'Cancelled'))
);

CREATE INDEX IDX_vou_user ON vouchers(user_id);
CREATE INDEX IDX_vou_inventory ON vouchers(inventory_ID);
CREATE INDEX IDX_vou_status ON vouchers(status);
CREATE INDEX IDX_vou_qr ON vouchers(qr_code);

-- Agreements Table
CREATE TABLE agreements (
    agreement_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    location_id INTEGER NOT NULL,
    AGREEMENT_name VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status VARCHAR(20) DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT TIMESTAMP,
    PRIMARY KEY (agreement_id),
    FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE RESTRICT,
    CONSTRAINT CHK_AGREEMENT_status CHECK (status IN ('Active', 'Expired', 'Cancelled'))
);


CREATE INDEX IDX_agree_loc ON agreements(location_id);
CREATE INDEX IDX_agree_status ON agreements(status);

-- AgreementMaterials Junction Table
CREATE TABLE agreementmaterials (
    agreement_material_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    agreement_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    PRIMARY KEY (agreement_material_id),
    FOREIGN KEY (agreement_id) REFERENCES agreements(agreement_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES materials(material_id) ON DELETE CASCADE
);

-- AgreementServices Junction Table
CREATE TABLE agreementservices (
    agreement_service_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    agreement_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    PRIMARY KEY (agreement_service_id),
    FOREIGN KEY (agreement_id) REFERENCES agreements(agreement_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE CASCADE
);


CREATE INDEX IDX_materials_VENDOR ON materials(vendor_id);
CREATE INDEX IDX_VOUCHER_status ON vouchers(status);



-- ---


-- ============================================================================
-- SCHEMA COMPLETE
-- ============================================================================
-- Total Tables: 21 (11 main entities + 10 junction tables)
-- - LOCATION, USER, VENDOR, materials, services, inventory
-- - maintenanceorders, purchaseorders, purchaserequests, vouchers, agreements
-- - vendorlocation, servicevendor, maintenanceordermaterials
-- - purchaseordermaterials, purchaseorderservices
-- - purchaserequestvendors, purchaserequestmaterials, purchaserequestservices
-- - agreementmaterials, agreementservices
--
-- Key DB2 Conversions Applied:
-- 1. All table names in UPPERCASE
-- 2. INT AUTO_INCREMENT → INTEGER GENERATED ALWAYS AS IDENTITY
-- 3. ENUM('a','b') → VARCHAR(n) with CHECK constraint
-- 4. TIMESTAMP DEFAULT CURRENT_TIMESTAMP → TIMESTAMP DEFAULT CURRENT TIMESTAMP
-- 5. TEXT → CLOB for large text fields
-- 6. ENGINE=InnoDB → (removed, not needed in DB2)
-- 7. ON UPDATE CURRENT_TIMESTAMP → (handled by application layer)
--
-- Built by Sabo with the help of Bob  - DB2 Version