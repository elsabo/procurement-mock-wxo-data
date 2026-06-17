-- CEMEX Procurement Management System - MySQL Database Initialization Script
-- This script creates all tables, indexes, and constraints for the system

-- Set MySQL specific settings
SET FOREIGN_KEY_CHECKS = 0;
SET SQL_MODE = 'NO_AUTO_VALUE_ON_ZERO';
SET time_zone = '+00:00';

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
DROP TABLE IF EXISTS `User`;
DROP TABLE IF EXISTS Location;

-- ============================================================================
-- CORE ENTITIES
-- ============================================================================

-- Location Table (Plants and Offices)
CREATE TABLE Location (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address VARCHAR(255) NOT NULL,
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'Mexico',
    postal_code VARCHAR(20),
    location_type ENUM('Office', 'Plant') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_location_type (location_type),
    INDEX idx_location_city (city)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- User Table (backticks because User is a reserved word in MySQL)
CREATE TABLE `User` (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    role VARCHAR(50) NOT NULL,
    manager_id INT,
    location_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (manager_id) REFERENCES `User`(user_id) ON DELETE SET NULL,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT,
    INDEX idx_user_location (location_id),
    INDEX idx_user_manager (manager_id),
    INDEX idx_user_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Vendor Table
CREATE TABLE Vendor (
    vendor_id INT AUTO_INCREMENT PRIMARY KEY,
    vendor_name VARCHAR(200) NOT NULL,
    contact_name VARCHAR(100),
    contact_email VARCHAR(100),
    contact_phone VARCHAR(20),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100) DEFAULT 'Mexico',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_vendor_name (vendor_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- VendorLocation Junction Table (Many-to-Many: Vendor <-> Location)
CREATE TABLE VendorLocation (
    vendor_location_id INT AUTO_INCREMENT PRIMARY KEY,
    vendor_id INT NOT NULL,
    location_id INT NOT NULL,
    FOREIGN KEY (vendor_id) REFERENCES Vendor(vendor_id) ON DELETE CASCADE,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE CASCADE,
    UNIQUE KEY unique_vendor_location (vendor_id, location_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Materials Table
CREATE TABLE Materials (
    material_id INT AUTO_INCREMENT PRIMARY KEY,
    internal_code VARCHAR(50) NOT NULL UNIQUE,
    short_description VARCHAR(100) NOT NULL,
    long_description TEXT,
    unit_of_measure VARCHAR(20) NOT NULL,
    vendor_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (vendor_id) REFERENCES Vendor(vendor_id) ON DELETE RESTRICT,
    INDEX idx_materials_code (internal_code),
    INDEX idx_materials_vendor (vendor_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Services Table
CREATE TABLE Services (
    service_id INT AUTO_INCREMENT PRIMARY KEY,
    short_description VARCHAR(100) NOT NULL,
    long_description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ServiceVendor Junction Table (Many-to-Many: Service <-> Vendor)
CREATE TABLE ServiceVendor (
    service_vendor_id INT AUTO_INCREMENT PRIMARY KEY,
    service_id INT NOT NULL,
    vendor_id INT NOT NULL,
    FOREIGN KEY (service_id) REFERENCES Services(service_id) ON DELETE CASCADE,
    FOREIGN KEY (vendor_id) REFERENCES Vendor(vendor_id) ON DELETE CASCADE,
    UNIQUE KEY unique_service_vendor (service_id, vendor_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Inventory Table
CREATE TABLE Inventory (
    inventory_id INT AUTO_INCREMENT PRIMARY KEY,
    material_id INT NOT NULL,
    location_id INT NOT NULL,
    quantity DECIMAL(10,2) NOT NULL DEFAULT 0,
    reorder_point DECIMAL(10,2) NOT NULL,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (material_id) REFERENCES Materials(material_id) ON DELETE RESTRICT,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT,
    UNIQUE KEY unique_material_location (material_id, location_id),
    INDEX idx_inventory_material (material_id),
    INDEX idx_inventory_location (location_id),
    INDEX idx_inventory_low_stock (quantity, reorder_point)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- OPERATIONAL ENTITIES
-- ============================================================================

-- MaintenanceOrders Table
CREATE TABLE MaintenanceOrders (
    maintenance_order_id INT AUTO_INCREMENT PRIMARY KEY,
    order_name VARCHAR(100) NOT NULL,
    short_description VARCHAR(200) NOT NULL,
    long_description TEXT,
    equipment_name VARCHAR(100) NOT NULL,
    requestor_id INT NOT NULL,
    assigned_to_id INT,
    location_id INT NOT NULL,
    request_date DATE NOT NULL,
    execution_date DATE,
    status ENUM('Pending', 'In Progress', 'Completed', 'Cancelled') DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (requestor_id) REFERENCES `User`(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (assigned_to_id) REFERENCES `User`(user_id) ON DELETE SET NULL,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT,
    INDEX idx_mo_requestor (requestor_id),
    INDEX idx_mo_assigned (assigned_to_id),
    INDEX idx_mo_location (location_id),
    INDEX idx_mo_status (status),
    INDEX idx_mo_request_date (request_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- MaintenanceOrderMaterials Junction Table
CREATE TABLE MaintenanceOrderMaterials (
    mo_material_id INT AUTO_INCREMENT PRIMARY KEY,
    maintenance_order_id INT NOT NULL,
    material_id INT NOT NULL,
    quantity_used DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (maintenance_order_id) REFERENCES MaintenanceOrders(maintenance_order_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES Materials(material_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- PurchaseOrders Table
CREATE TABLE PurchaseOrders (
    purchase_order_id INT AUTO_INCREMENT PRIMARY KEY,
    requestor_id INT NOT NULL,
    location_id INT NOT NULL,
    order_type ENUM('Material', 'Service') NOT NULL,
    request_date DATE NOT NULL,
    fulfillment_date DATE,
    total_cost DECIMAL(12,2) NOT NULL,
    status ENUM('Pending', 'Approved', 'Fulfilled', 'Cancelled') DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (requestor_id) REFERENCES `User`(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT,
    INDEX idx_po_requestor (requestor_id),
    INDEX idx_po_location (location_id),
    INDEX idx_po_status (status),
    INDEX idx_po_request_date (request_date),
    INDEX idx_po_type (order_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- PurchaseOrderMaterials Junction Table
CREATE TABLE PurchaseOrderMaterials (
    po_material_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_order_id INT NOT NULL,
    material_id INT NOT NULL,
    quantity DECIMAL(10,2) NOT NULL,
    unit_cost DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (purchase_order_id) REFERENCES PurchaseOrders(purchase_order_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES Materials(material_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- PurchaseOrderServices Junction Table
CREATE TABLE PurchaseOrderServices (
    po_service_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_order_id INT NOT NULL,
    service_id INT NOT NULL,
    cost DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (purchase_order_id) REFERENCES PurchaseOrders(purchase_order_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES Services(service_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Vouchers Table
CREATE TABLE Vouchers (
    voucher_id INT AUTO_INCREMENT PRIMARY KEY,
    inventory_id INT NOT NULL,
    user_id INT NOT NULL,
    qr_code VARCHAR(255) NOT NULL UNIQUE,
    issue_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    status ENUM('Active', 'Used', 'Expired', 'Cancelled') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (inventory_id) REFERENCES Inventory(inventory_id) ON DELETE RESTRICT,
    FOREIGN KEY (user_id) REFERENCES `User`(user_id) ON DELETE RESTRICT,
    INDEX idx_voucher_user (user_id),
    INDEX idx_voucher_inventory (inventory_id),
    INDEX idx_voucher_status (status),
    INDEX idx_voucher_qr (qr_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Agreements Table
CREATE TABLE Agreements (
    agreement_id INT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    agreement_name VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status ENUM('Active', 'Expired', 'Cancelled') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (location_id) REFERENCES Location(location_id) ON DELETE RESTRICT,
    INDEX idx_agreement_location (location_id),
    INDEX idx_agreement_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- AgreementMaterials Junction Table
CREATE TABLE AgreementMaterials (
    agreement_material_id INT AUTO_INCREMENT PRIMARY KEY,
    agreement_id INT NOT NULL,
    material_id INT NOT NULL,
    FOREIGN KEY (agreement_id) REFERENCES Agreements(agreement_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES Materials(material_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- AgreementServices Junction Table
CREATE TABLE AgreementServices (
    agreement_service_id INT AUTO_INCREMENT PRIMARY KEY,
    agreement_id INT NOT NULL,
    service_id INT NOT NULL,
    FOREIGN KEY (agreement_id) REFERENCES Agreements(agreement_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES Services(service_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- SAMPLE DATA (DOUBLED - for testing)
-- ============================================================================

-- Insert sample locations (6 locations - doubled from 3)
INSERT INTO Location (name, address, city, state, country, postal_code, location_type) VALUES
('Planta Monterrey', 'Carretera Nacional Km 234', 'Monterrey', 'Nuevo León', 'Mexico', '64000', 'Plant'),
('Planta Guadalajara', 'Av. Industrial 789', 'Guadalajara', 'Jalisco', 'Mexico', '44100', 'Plant'),
('Oficina Ciudad de México', 'Av. Reforma 500', 'Ciudad de México', 'CDMX', 'Mexico', '06600', 'Office'),
('Planta Puebla', 'Blvd. Atlixco 1500', 'Puebla', 'Puebla', 'Mexico', '72000', 'Plant'),
('Planta Tijuana', 'Parque Industrial 2000', 'Tijuana', 'Baja California', 'Mexico', '22400', 'Plant'),
('Oficina Querétaro', 'Av. Constituyentes 300', 'Querétaro', 'Querétaro', 'Mexico', '76000', 'Office');

-- Insert sample users (8 users - doubled from 4)
INSERT INTO `User` (name, email, role, manager_id, location_id) VALUES
('Juan Pérez', 'juan.perez@cemex.com', 'Procurement Manager', NULL, 1),
('María González', 'maria.gonzalez@cemex.com', 'Maintenance Technician', 1, 1),
('Carlos Ramírez', 'carlos.ramirez@cemex.com', 'Maintenance Supervisor', 1, 1),
('Ana López', 'ana.lopez@cemex.com', 'Procurement Specialist', 1, 2),
('Roberto Silva', 'roberto.silva@cemex.com', 'Plant Manager', NULL, 2),
('Laura Martínez', 'laura.martinez@cemex.com', 'Inventory Coordinator', 5, 3),
('Diego Torres', 'diego.torres@cemex.com', 'Maintenance Engineer', 3, 4),
('Sofia Hernández', 'sofia.hernandez@cemex.com', 'Procurement Analyst', 1, 5);

-- Insert sample vendors (6 vendors - doubled from 3)
INSERT INTO Vendor (vendor_name, contact_name, contact_email, contact_phone, address, city, state, country) VALUES
('Aceros del Norte', 'Roberto Sánchez', 'roberto@acerosdelnorte.com', '+52-81-1234-5678', 'Av. Industrial 123', 'Monterrey', 'Nuevo León', 'Mexico'),
('Cementos Especiales SA', 'Ana López', 'ana@cementosesp.com', '+52-81-9876-5432', 'Carretera Nacional Km 45', 'Monterrey', 'Nuevo León', 'Mexico'),
('Servicios Industriales MX', 'Pedro Martínez', 'pedro@siemx.com', '+52-33-5555-1234', 'Av. Patria 890', 'Guadalajara', 'Jalisco', 'Mexico'),
('Materiales Construcción Pro', 'Luis García', 'luis@matconpro.com', '+52-55-8888-9999', 'Calzada Vallejo 456', 'Ciudad de México', 'CDMX', 'Mexico'),
('Agregados y Concretos SA', 'Carmen Ruiz', 'carmen@agregadosyconcretos.com', '+52-222-777-8888', 'Blvd. Norte 789', 'Puebla', 'Puebla', 'Mexico'),
('Equipos Industriales del Bajío', 'Fernando Morales', 'fernando@eibajio.com', '+52-442-333-4444', 'Parque Industrial 100', 'Querétaro', 'Querétaro', 'Mexico');

-- Link vendors to locations (14 relationships - doubled from 7)
INSERT INTO VendorLocation (vendor_id, location_id) VALUES
(1, 1), (1, 2), (1, 4),
(2, 1), (2, 2), (2, 3), (2, 5),
(3, 1), (3, 2), (3, 6),
(4, 3), (4, 6),
(5, 4), (5, 5);

-- Insert sample materials (6 materials - doubled from 3)
INSERT INTO Materials (internal_code, short_description, long_description, unit_of_measure, vendor_id) VALUES
('MAT-001-CEM', 'Cemento Portland Tipo I', 'Cemento Portland Tipo I, bolsa de 50kg, alta resistencia', 'TON', 2),
('MAT-002-AGR', 'Agregado Grueso', 'Agregado grueso para concreto, tamaño 3/4 pulgada', 'M3', 1),
('MAT-003-ACE', 'Acero Refuerzo #4', 'Varilla de acero corrugado #4 para refuerzo estructural', 'TON', 1),
('MAT-004-ARE', 'Arena Fina', 'Arena fina para mortero y acabados', 'M3', 5),
('MAT-005-GRA', 'Grava Triturada', 'Grava triturada tamaño 1/2 pulgada', 'M3', 5),
('MAT-006-CAL', 'Cal Hidratada', 'Cal hidratada para construcción, bolsa 20kg', 'TON', 4);

-- Insert sample services (4 services - doubled from 2)
INSERT INTO Services (short_description, long_description) VALUES
('Mantenimiento Preventivo Equipos', 'Servicio de mantenimiento preventivo para equipos de producción y maquinaria pesada'),
('Reparación Sistemas Hidráulicos', 'Servicio especializado en reparación de sistemas hidráulicos industriales'),
('Calibración Instrumentos', 'Servicio de calibración y certificación de instrumentos de medición'),
('Limpieza Industrial', 'Servicio de limpieza profunda de instalaciones industriales');

-- Link services to vendors (6 relationships - doubled from 2)
INSERT INTO ServiceVendor (service_id, vendor_id) VALUES
(1, 3), (1, 6),
(2, 3),
(3, 6),
(4, 3), (4, 6);

-- Insert sample inventory (8 items - doubled from 4)
INSERT INTO Inventory (material_id, location_id, quantity, reorder_point) VALUES
(1, 1, 150.50, 100.00),
(2, 1, 75.00, 50.00),
(3, 1, 25.00, 20.00),
(1, 2, 200.00, 100.00),
(4, 2, 120.00, 80.00),
(5, 4, 90.00, 60.00),
(6, 3, 45.00, 30.00),
(2, 5, 110.00, 70.00);

-- Insert sample maintenance orders (4 orders - doubled from 2)
INSERT INTO MaintenanceOrders (order_name, short_description, long_description, equipment_name, requestor_id, assigned_to_id, location_id, request_date, execution_date, status) VALUES
('MO-2024-001', 'Mantenimiento Preventivo Mezcladora', 'Mantenimiento preventivo trimestral de mezcladora principal', 'Mezcladora Industrial M-100', 2, 3, 1, '2024-01-15', '2024-01-20', 'Completed'),
('MO-2024-002', 'Reparación Sistema Hidráulico', 'Reparación de fuga en sistema hidráulico de prensa', 'Prensa Hidráulica PH-50', 2, 3, 1, '2024-01-18', NULL, 'In Progress'),
('MO-2024-003', 'Mantenimiento Banda Transportadora', 'Revisión y ajuste de banda transportadora principal', 'Banda Transportadora BT-200', 4, 7, 2, '2024-01-22', NULL, 'Pending'),
('MO-2024-004', 'Calibración Báscula Industrial', 'Calibración anual de báscula de pesaje', 'Báscula Industrial BI-500', 7, 7, 4, '2024-01-25', '2024-01-28', 'Completed');

-- Link materials to maintenance orders (6 relationships - doubled from 3)
INSERT INTO MaintenanceOrderMaterials (maintenance_order_id, material_id, quantity_used) VALUES
(1, 2, 5.00),
(1, 3, 2.50),
(2, 3, 1.00),
(3, 2, 3.50),
(4, 1, 0.50),
(4, 4, 2.00);

-- Insert sample purchase orders (4 orders - doubled from 2)
INSERT INTO PurchaseOrders (requestor_id, location_id, order_type, request_date, fulfillment_date, total_cost, status) VALUES
(1, 1, 'Material', '2024-01-10', '2024-01-15', 125000.00, 'Fulfilled'),
(1, 2, 'Service', '2024-01-12', NULL, 35000.00, 'Approved'),
(4, 2, 'Material', '2024-01-20', NULL, 85000.00, 'Pending'),
(8, 5, 'Service', '2024-01-22', '2024-01-25', 42000.00, 'Fulfilled');

-- Link materials to purchase orders (4 relationships - doubled from 2)
INSERT INTO PurchaseOrderMaterials (purchase_order_id, material_id, quantity, unit_cost) VALUES
(1, 1, 100.00, 1000.00),
(1, 2, 50.00, 500.00),
(3, 4, 80.00, 450.00),
(3, 5, 60.00, 550.00);

-- Link services to purchase orders (4 relationships - doubled from 2)
INSERT INTO PurchaseOrderServices (purchase_order_id, service_id, cost) VALUES
(2, 1, 25000.00),
(2, 2, 10000.00),
(4, 3, 22000.00),
(4, 4, 20000.00);

-- Insert sample vouchers (4 vouchers - doubled from 2)
INSERT INTO Vouchers (inventory_id, user_id, qr_code, issue_date, expiry_date, status) VALUES
(1, 2, 'QR-2024-001-ABC123', '2024-01-15', '2024-02-15', 'Active'),
(2, 3, 'QR-2024-002-DEF456', '2024-01-16', '2024-02-16', 'Active'),
(5, 4, 'QR-2024-003-GHI789', '2024-01-20', '2024-02-20', 'Used'),
(7, 6, 'QR-2024-004-JKL012', '2024-01-22', '2024-02-22', 'Active');

-- Insert sample agreements (4 agreements - doubled from 2)
INSERT INTO Agreements (location_id, agreement_name, start_date, end_date, status) VALUES
(1, 'Contrato Anual Cemento 2024', '2024-01-01', '2024-12-31', 'Active'),
(2, 'Acuerdo Servicios Mantenimiento', '2024-01-01', '2024-06-30', 'Active'),
(4, 'Contrato Agregados Q1-2024', '2024-01-01', '2024-03-31', 'Active'),
(5, 'Acuerdo Servicios Limpieza', '2024-01-15', '2024-12-31', 'Active');

-- Link materials to agreements (4 relationships - doubled from 2)
INSERT INTO AgreementMaterials (agreement_id, material_id) VALUES
(1, 1),
(1, 2),
(3, 4),
(3, 5);

-- Link services to agreements (4 relationships - doubled from 2)
INSERT INTO AgreementServices (agreement_id, service_id) VALUES
(2, 1),
(2, 2),
(4, 3),
(4, 4);

-- Re-enable foreign key checks
SET FOREIGN_KEY_CHECKS = 1;

-- Made with Bob - MySQL Version