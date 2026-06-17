-- CEMEX Procurement Management System - DB2 Database Initialization Script
-- This script creates all tables, indexes, and constraints for the system

-- Drop tables if they exist (in reverse order of dependencies)
DROP TABLE IF EXISTS AgreementServices;
DROP TABLE IF EXISTS AgreementMaterials;
DROP TABLE IF EXISTS Agreements;
DROP TABLE IF EXISTS Vouchers;
DROP TABLE IF EXISTS PurchaseOrderServices;
DROP TABLE IF EXISTS PurchaseOrderMaterials;
DROP TABLE IF EXISTS PurchaseOrders;
DROP TABLE IF EXISTS MaintenanceOrderMaterials;
DROP TABLE IF EXISTS MaintenanceOrders;
DROP TABLE IF EXISTS Inventory;
DROP TABLE IF EXISTS ServiceVendor;
DROP TABLE IF EXISTS Services;
DROP TABLE IF EXISTS Materials;
DROP TABLE IF EXISTS VendorLocation;
DROP TABLE IF EXISTS Vendor;
DROP TABLE IF EXISTS Location;
DROP TABLE IF EXISTS User;

-- ============================================================================
-- CORE ENTITIES
-- ============================================================================

-- Location Table (Plants and Offices)
CREATE TABLE Location (
    location_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    name VARCHAR(100) NOT NULL,
    address VARCHAR(255) NOT NULL,
    location_type VARCHAR(20) NOT NULL CHECK (location_type IN ('Office', 'Plant')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (location_id)
);

-- User Table
CREATE TABLE User (
    user_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    name VARCHAR(100) NOT NULL,
    role VARCHAR(50) NOT NULL,
    manager_id INTEGER,
    location_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id),
    FOREIGN KEY (manager_id) REFERENCES User(user_id) ON DELETE SET NULL,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT
);

-- Vendor Table
CREATE TABLE Vendor (
    vendor_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    vendor_name VARCHAR(200) NOT NULL,
    contact_name VARCHAR(100),
    contact_email VARCHAR(100),
    contact_phone VARCHAR(20),
    address VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (vendor_id)
);

-- VendorLocation Junction Table (Many-to-Many: Vendor <-> Location)
CREATE TABLE VendorLocation (
    vendor_location_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    vendor_id INTEGER NOT NULL,
    location_id INTEGER NOT NULL,
    PRIMARY KEY (vendor_location_id),
    FOREIGN KEY (vendor_id) REFERENCES Vendor(vendor_id) ON DELETE CASCADE,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE CASCADE,
    UNIQUE (vendor_id, location_id)
);

-- Materials Table
CREATE TABLE Materials (
    material_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    internal_code VARCHAR(50) NOT NULL UNIQUE,
    short_description VARCHAR(100) NOT NULL,
    long_description CLOB,
    unit_of_measure VARCHAR(20) NOT NULL,
    vendor_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (material_id),
    FOREIGN KEY (vendor_id) REFERENCES Vendor(vendor_id) ON DELETE RESTRICT
);

-- Services Table
CREATE TABLE Services (
    service_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    short_description VARCHAR(100) NOT NULL,
    long_description CLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (service_id)
);

-- ServiceVendor Junction Table (Many-to-Many: Service <-> Vendor)
CREATE TABLE ServiceVendor (
    service_vendor_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    service_id INTEGER NOT NULL,
    vendor_id INTEGER NOT NULL,
    PRIMARY KEY (service_vendor_id),
    FOREIGN KEY (service_id) REFERENCES Services(service_id) ON DELETE CASCADE,
    FOREIGN KEY (vendor_id) REFERENCES Vendor(vendor_id) ON DELETE CASCADE,
    UNIQUE (service_id, vendor_id)
);

-- Inventory Table
CREATE TABLE Inventory (
    inventory_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    material_id INTEGER NOT NULL,
    location_id INTEGER NOT NULL,
    quantity DECIMAL(10,2) NOT NULL DEFAULT 0,
    reorder_point DECIMAL(10,2) NOT NULL,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (inventory_id),
    FOREIGN KEY (material_id) REFERENCES Materials(material_id) ON DELETE RESTRICT,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT,
    UNIQUE (material_id, location_id)
);

-- ============================================================================
-- OPERATIONAL ENTITIES
-- ============================================================================

-- MaintenanceOrders Table
CREATE TABLE MaintenanceOrders (
    maintenance_order_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    order_name VARCHAR(100) NOT NULL,
    short_description VARCHAR(200) NOT NULL,
    long_description CLOB,
    equipment_name VARCHAR(100) NOT NULL,
    requestor_id INTEGER NOT NULL,
    assigned_to_id INTEGER,
    location_id INTEGER NOT NULL,
    request_date DATE NOT NULL,
    execution_date DATE,
    status VARCHAR(20) DEFAULT 'Pending' CHECK (status IN ('Pending', 'In Progress', 'Completed', 'Cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (maintenance_order_id),
    FOREIGN KEY (requestor_id) REFERENCES User(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (assigned_to_id) REFERENCES User(user_id) ON DELETE SET NULL,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT
);

-- MaintenanceOrderMaterials Junction Table
CREATE TABLE MaintenanceOrderMaterials (
    mo_material_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    maintenance_order_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    quantity_used DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (mo_material_id),
    FOREIGN KEY (maintenance_order_id) REFERENCES MaintenanceOrders(maintenance_order_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES Materials(material_id) ON DELETE RESTRICT
);

-- PurchaseOrders Table
CREATE TABLE PurchaseOrders (
    purchase_order_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    requestor_id INTEGER NOT NULL,
    location_id INTEGER NOT NULL,
    order_type VARCHAR(20) NOT NULL CHECK (order_type IN ('Material', 'Service')),
    request_date DATE NOT NULL,
    fulfillment_date DATE,
    total_cost DECIMAL(12,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'Pending' CHECK (status IN ('Pending', 'Approved', 'Fulfilled', 'Cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (purchase_order_id),
    FOREIGN KEY (requestor_id) REFERENCES User(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT
);

-- PurchaseOrderMaterials Junction Table
CREATE TABLE PurchaseOrderMaterials (
    po_material_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    purchase_order_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    quantity DECIMAL(10,2) NOT NULL,
    unit_cost DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (po_material_id),
    FOREIGN KEY (purchase_order_id) REFERENCES PurchaseOrders(purchase_order_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES Materials(material_id) ON DELETE RESTRICT
);

-- PurchaseOrderServices Junction Table
CREATE TABLE PurchaseOrderServices (
    po_service_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    purchase_order_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    cost DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (po_service_id),
    FOREIGN KEY (purchase_order_id) REFERENCES PurchaseOrders(purchase_order_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES Services(service_id) ON DELETE RESTRICT
);

-- Vouchers Table
CREATE TABLE Vouchers (
    voucher_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    inventory_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    qr_code VARCHAR(255) NOT NULL UNIQUE,
    issue_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'Active' CHECK (status IN ('Active', 'Used', 'Expired', 'Cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (voucher_id),
    FOREIGN KEY (inventory_id) REFERENCES Inventory(inventory_id) ON DELETE RESTRICT,
    FOREIGN KEY (user_id) REFERENCES User(user_id) ON DELETE RESTRICT
);

-- Agreements Table
CREATE TABLE Agreements (
    agreement_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    location_id INTEGER NOT NULL,
    agreement_name VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status VARCHAR(20) DEFAULT 'Active' CHECK (status IN ('Active', 'Expired', 'Cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (agreement_id),
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT
);

-- AgreementMaterials Junction Table
CREATE TABLE AgreementMaterials (
    agreement_material_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    agreement_id INTEGER NOT NULL,
    material_id INTEGER NOT NULL,
    PRIMARY KEY (agreement_material_id),
    FOREIGN KEY (agreement_id) REFERENCES Agreements(agreement_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES Materials(material_id) ON DELETE CASCADE
);

-- AgreementServices Junction Table
CREATE TABLE AgreementServices (
    agreement_service_id INTEGER NOT NULL GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1),
    agreement_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    PRIMARY KEY (agreement_service_id),
    FOREIGN KEY (agreement_id) REFERENCES Agreements(agreement_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES Services(service_id) ON DELETE CASCADE
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- User indexes
CREATE INDEX idx_user_location ON User(location_id);
CREATE INDEX idx_user_manager ON User(manager_id);

-- Vendor indexes
CREATE INDEX idx_vendor_name ON Vendor(vendor_name);

-- Materials indexes
CREATE INDEX idx_materials_code ON Materials(internal_code);
CREATE INDEX idx_materials_vendor ON Materials(vendor_id);

-- Inventory indexes
CREATE INDEX idx_inventory_material ON Inventory(material_id);
CREATE INDEX idx_inventory_location ON Inventory(location_id);
CREATE INDEX idx_inventory_low_stock ON Inventory(quantity, reorder_point);

-- MaintenanceOrders indexes
CREATE INDEX idx_mo_requestor ON MaintenanceOrders(requestor_id);
CREATE INDEX idx_mo_assigned ON MaintenanceOrders(assigned_to_id);
CREATE INDEX idx_mo_location ON MaintenanceOrders(location_id);
CREATE INDEX idx_mo_status ON MaintenanceOrders(status);
CREATE INDEX idx_mo_request_date ON MaintenanceOrders(request_date);

-- PurchaseOrders indexes
CREATE INDEX idx_po_requestor ON PurchaseOrders(requestor_id);
CREATE INDEX idx_po_location ON PurchaseOrders(location_id);
CREATE INDEX idx_po_status ON PurchaseOrders(status);
CREATE INDEX idx_po_request_date ON PurchaseOrders(request_date);
CREATE INDEX idx_po_type ON PurchaseOrders(order_type);

-- Vouchers indexes
CREATE INDEX idx_voucher_user ON Vouchers(user_id);
CREATE INDEX idx_voucher_inventory ON Vouchers(inventory_id);
CREATE INDEX idx_voucher_status ON Vouchers(status);
CREATE INDEX idx_voucher_qr ON Vouchers(qr_code);

-- Agreements indexes
CREATE INDEX idx_agreement_location ON Agreements(location_id);
CREATE INDEX idx_agreement_status ON Agreements(status);

-- ============================================================================
-- SAMPLE DATA (Optional - for testing)
-- ============================================================================

-- Insert sample locations
INSERT INTO Location (name, address, location_type) VALUES
('Planta Monterrey', 'Carretera Nacional Km 234, Monterrey, NL', 'Plant'),
('Planta Guadalajara', 'Av. Industrial 789, Guadalajara, JAL', 'Plant'),
('Oficina Ciudad de México', 'Av. Reforma 500, CDMX', 'Office');

-- Insert sample users
INSERT INTO User (name, role, manager_id, location_id) VALUES
('Juan Pérez', 'Procurement Manager', NULL, 1),
('María González', 'Maintenance Technician', 1, 1),
('Carlos Ramírez', 'Maintenance Supervisor', 1, 1),
('Ana López', 'Procurement Specialist', 1, 2);

-- Insert sample vendors
INSERT INTO Vendor (vendor_name, contact_name, contact_email, contact_phone, address) VALUES
('Aceros del Norte', 'Roberto Sánchez', 'roberto@acerosdelnorte.com', '+52-81-1234-5678', 'Av. Industrial 123, Monterrey, NL'),
('Cementos Especiales SA', 'Ana López', 'ana@cementosesp.com', '+52-81-9876-5432', 'Carretera Nacional Km 45'),
('Servicios Industriales MX', 'Pedro Martínez', 'pedro@siemx.com', '+52-33-5555-1234', 'Av. Patria 890, Guadalajara, JAL');

-- Link vendors to locations
INSERT INTO VendorLocation (vendor_id, location_id) VALUES
(1, 1), (1, 2),
(2, 1), (2, 2), (2, 3),
(3, 1), (3, 2);

-- Insert sample materials
INSERT INTO Materials (internal_code, short_description, long_description, unit_of_measure, vendor_id) VALUES
('MAT-001-CEM', 'Cemento Portland Tipo I', 'Cemento Portland Tipo I, bolsa de 50kg', 'TON', 2),
('MAT-002-AGR', 'Agregado Grueso', 'Agregado grueso para concreto, tamaño 3/4 pulgada', 'M3', 1),
('MAT-003-ACE', 'Acero Refuerzo #4', 'Varilla de acero corrugado #4 para refuerzo', 'TON', 1);

-- Insert sample services
INSERT INTO Services (short_description, long_description) VALUES
('Mantenimiento Preventivo Equipos', 'Servicio de mantenimiento preventivo para equipos de producción'),
('Reparación Sistemas Hidráulicos', 'Servicio especializado en reparación de sistemas hidráulicos industriales');

-- Link services to vendors
INSERT INTO ServiceVendor (service_id, vendor_id) VALUES
(1, 3),
(2, 3);

-- Insert sample inventory
INSERT INTO Inventory (material_id, location_id, quantity, reorder_point) VALUES
(1, 1, 150.50, 100.00),
(2, 1, 75.00, 50.00),
(3, 1, 25.00, 20.00),
(1, 2, 200.00, 100.00);

COMMIT;

-- Made with Bob
