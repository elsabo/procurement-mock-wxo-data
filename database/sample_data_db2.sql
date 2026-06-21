-- CEMEX Procurement System - DB2 Sample Data
-- Comprehensive test data for all 21 tables
-- lowercase table names for DB2 compatibility

-- ============================================================================
-- SAMPLE DATA - CORE ENTITIES
-- ============================================================================

-- Insert sample locations (6 locations)
INSERT INTO location (name, address, city, state, country, postal_code, location_type) VALUES
('Planta Monterrey', 'Carretera Nacional Km 234', 'Monterrey', 'Nuevo León', 'Mexico', '64000', 'Plant'),
('Planta Guadalajara', 'Av. Industrial 789', 'Guadalajara', 'Jalisco', 'Mexico', '44100', 'Plant'),
('Oficina Ciudad de México', 'Av. Reforma 500', 'Ciudad de México', 'CDMX', 'Mexico', '06600', 'Office'),
('Planta Puebla', 'Blvd. Atlixco 1500', 'Puebla', 'Puebla', 'Mexico', '72000', 'Plant'),
('Planta Tijuana', 'Parque Industrial 2000', 'Tijuana', 'Baja California', 'Mexico', '22400', 'Plant'),
('Oficina Querétaro', 'Av. Constituyentes 300', 'Querétaro', 'Querétaro', 'Mexico', '76000', 'Office');

-- Insert sample users (8 users)
INSERT INTO users (name, email, role, manager_id, location_id) VALUES
('Juan Pérez', 'juan.perez@cemex.com', 'Procurement Manager', NULL, 1),
('María González', 'maria.gonzalez@cemex.com', 'Maintenance Technician', 1, 1),
('Carlos Ramírez', 'carlos.ramirez@cemex.com', 'Maintenance Supervisor', 1, 1),
('Ana López', 'ana.lopez@cemex.com', 'Procurement Specialist', 1, 2),
('Roberto Silva', 'roberto.silva@cemex.com', 'Plant Manager', NULL, 2),
('Laura Martínez', 'laura.martinez@cemex.com', 'Inventory Coordinator', 5, 3),
('Diego Torres', 'diego.torres@cemex.com', 'Maintenance Engineer', 3, 4),
('Sofia Hernández', 'sofia.hernandez@cemex.com', 'Procurement Analyst', 1, 5);

-- Insert sample vendors (6 vendors)
INSERT INTO vendor (VENDOR_name, contact_name, contact_email, contact_phone, address, city, state, COUNTRY) VALUES
('Aceros del Norte', 'Roberto Sánchez', 'roberto@acerosdelnorte.com', '+52-81-1234-5678', 'Av. Industrial 123', 'Monterrey', 'Nuevo León', 'Mexico'),
('Cementos Especiales SA', 'Ana López', 'ana@cementosesp.com', '+52-81-9876-5432', 'Carretera Nacional Km 45', 'Monterrey', 'Nuevo León', 'Mexico'),
('Servicios Industriales MX', 'Pedro Martínez', 'pedro@siemx.com', '+52-33-5555-1234', 'Av. Patria 890', 'Guadalajara', 'Jalisco', 'Mexico'),
('Materiales Construcción Pro', 'Luis García', 'luis@matconpro.com', '+52-55-8888-9999', 'Calzada Vallejo 456', 'Ciudad de México', 'CDMX', 'Mexico'),
('Agregados y Concretos SA', 'Carmen Ruiz', 'carmen@agregadosyconcretos.com', '+52-222-777-8888', 'Blvd. Norte 789', 'Puebla', 'Puebla', 'Mexico'),
('Equipos Industriales del Bajío', 'Fernando Morales', 'fernando@eibajio.com', '+52-442-333-4444', 'Parque Industrial 100', 'Querétaro', 'Querétaro', 'Mexico');

-- Link vendors to locations (14 relationships)
INSERT INTO vendorLOCATION (vendor_id, location_id) VALUES
(1, 1), (1, 2), (1, 4),
(2, 1), (2, 2), (2, 3), (2, 5),
(3, 1), (3, 2), (3, 6),
(4, 3), (4, 6),
(5, 4), (5, 5);

-- Insert sample materials (6 materials)
INSERT INTO MATERIALS (INTERNAL_CODE, short_description, long_description, unit_of_measure, VENDOR_ID) VALUES
('MAT-001-CEM', 'Cemento Portland Tipo I', 'Cemento Portland Tipo I, bolsa de 50kg, alta resistencia', 'TON', 2),
('MAT-002-AGR', 'Agregado Grueso', 'Agregado grueso para concreto, tamaño 3/4 pulgada', 'M3', 1),
('MAT-003-ACE', 'Acero Refuerzo #4', 'Varilla de acero corrugado #4 para refuerzo estructural', 'TON', 1),
('MAT-004-ARE', 'Arena Fina', 'Arena fina para mortero y acabados', 'M3', 5),
('MAT-005-GRA', 'Grava Triturada', 'Grava triturada tamaño 1/2 pulgada', 'M3', 5),
('MAT-006-CAL', 'Cal Hidratada', 'Cal hidratada para construcción, bolsa 20kg', 'TON', 4);

-- Insert sample services (4 services)
INSERT INTO SERVICES (SHORT_DESCRIPTION, LONG_DESCRIPTION) VALUES
('Mantenimiento Preventivo Equipos', 'Servicio de mantenimiento preventivo para equipos de producción y maquinaria pesada'),
('Reparación Sistemas Hidráulicos', 'Servicio especializado en reparación de sistemas hidráulicos industriales'),
('Calibración Instrumentos', 'Servicio de calibración y certificación de instrumentos de medición'),
('Limpieza Industrial', 'Servicio de limpieza profunda de instalaciones industriales');

-- Link services to vendors (6 relationships)
INSERT INTO servicevendor (service_id, VENDOR_ID) VALUES
(1, 3), (1, 6),
(2, 3),
(3, 6),
(4, 3), (4, 6);

-- Insert sample inventory (8 items)
INSERT INTO INVENTORY (material_id, location_id, quantity, REORDER_POINT) VALUES
(1, 1, 150.50, 100.00),
(2, 1, 75.00, 50.00),
(3, 1, 25.00, 20.00),
(1, 2, 200.00, 100.00),
(4, 2, 120.00, 80.00),
(5, 4, 90.00, 60.00),
(6, 3, 45.00, 30.00),
(2, 5, 110.00, 70.00);

-- ============================================================================
-- SAMPLE DATA - OPERATIONAL ENTITIES
-- ============================================================================

-- Insert sample maintenance orders (4 orders)
INSERT INTO MAINTENANCEORDERS (ORDER_name, short_description, long_description, EQUIPMENT_name, requestor_id, assigned_to_id, location_id, request_date, EXECUTION_DATE, STATUS) VALUES
('MO-2024-001', 'Mantenimiento Preventivo Mezcladora', 'Mantenimiento preventivo trimestral de mezcladora principal', 'Mezcladora Industrial M-100', 2, 3, 1, '2024-01-15', '2024-01-20', 'Completed'),
('MO-2024-002', 'Reparación Sistema Hidráulico', 'Reparación de fuga en sistema hidráulico de prensa', 'Prensa Hidráulica PH-50', 2, 3, 1, '2024-01-18', NULL, 'In Progress'),
('MO-2024-003', 'Mantenimiento Banda Transportadora', 'Revisión y ajuste de banda transportadora principal', 'Banda Transportadora BT-200', 4, 7, 2, '2024-01-22', NULL, 'Pending'),
('MO-2024-004', 'Calibración Báscula Industrial', 'Calibración anual de báscula de pesaje', 'Báscula Industrial BI-500', 7, 7, 4, '2024-01-25', '2024-01-28', 'Completed');

-- Link materials to maintenance orders (6 relationships)
INSERT INTO MAINTENANCEORDERMATERIALS (maintenance_order_id, MATERIAL_ID, QUANTITY_USED) VALUES
(1, 2, 5.00),
(1, 3, 2.50),
(2, 3, 1.00),
(3, 2, 3.50),
(4, 1, 0.50),
(4, 4, 2.00);

-- Insert sample purchase orders (4 orders)
INSERT INTO PURCHASEORDERS (REQUESTOR_ID, location_id, ORDER_TYPE, request_date, FULFILLMENT_DATE, total_cost, STATUS) VALUES
(1, 1, 'Material', '2024-01-10', '2024-01-15', 125000.00, 'Fulfilled'),
(1, 2, 'Service', '2024-01-12', NULL, 35000.00, 'Approved'),
(4, 2, 'Material', '2024-01-20', NULL, 85000.00, 'Pending'),
(8, 5, 'Service', '2024-01-22', '2024-01-25', 42000.00, 'Fulfilled');

-- Link materials to purchase orders (4 relationships)
INSERT INTO PURCHASEORDERMATERIALS (purchase_order_id, MATERIAL_ID, quantity, UNIT_COST) VALUES
(1, 1, 100.00, 1000.00),
(1, 2, 50.00, 500.00),
(3, 4, 80.00, 450.00),
(3, 5, 60.00, 550.00);

-- Link services to purchase orders (4 relationships)
INSERT INTO PURCHASEORDERSERVICES (purchase_order_id, SERVICE_ID, COST) VALUES
(2, 1, 25000.00),
(2, 2, 10000.00),
(4, 3, 22000.00),
(4, 4, 20000.00);

-- ============================================================================
-- SAMPLE DATA - PURCHASE REQUESTS (New in v1.1.0)
-- ============================================================================

-- Sample Purchase Requests (18 requests)
INSERT INTO PURCHASEREQUESTS (REQUESTOR_ID, location_id, request_type, request_date, required_by_date, justification, status, TOTAL_ESTIMATED_COST) VALUES
(1, 1, 'Material', '2024-01-15', '2024-02-15', 'Cement needed for new construction project', 'Quotes Received', 45000.00),
(2, 2, 'Material', '2024-01-18', '2024-02-20', 'Aggregates for concrete production', 'Pending Quotes', 32000.00),
(3, 1, 'Service', '2024-01-20', '2024-03-01', 'Equipment maintenance contract renewal', 'Approved', 28000.00),
(4, 3, 'Material', '2024-01-22', '2024-02-28', 'Steel reinforcement bars for infrastructure', 'Quotes Received', 67000.00),
(5, 2, 'Service', '2024-01-25', '2024-03-15', 'Transportation services for materials', 'Pending Quotes', 15000.00),
(1, 1, 'Material', '2024-02-01', '2024-03-01', 'Additives for concrete mix optimization', 'Draft', 12000.00),
(3, 3, 'Material', '2024-02-05', '2024-03-10', 'Ready-mix concrete for plant expansion', 'Quotes Received', 89000.00),
(2, 2, 'Service', '2024-02-08', '2024-03-20', 'Quality control testing services', 'Approved', 22000.00),
(4, 1, 'Material', '2024-02-10', '2024-03-15', 'Gypsum for specialized products', 'Pending Quotes', 18000.00),
(5, 3, 'Material', '2024-02-12', '2024-03-25', 'Limestone for cement production', 'Quotes Received', 54000.00),
(1, 2, 'Service', '2024-02-15', '2024-04-01', 'Environmental compliance consulting', 'Draft', 35000.00),
(3, 1, 'Material', '2024-02-18', '2024-03-30', 'Fly ash for sustainable concrete', 'Pending Quotes', 26000.00),
(2, 3, 'Material', '2024-02-20', '2024-04-05', 'Admixtures for high-performance concrete', 'Quotes Received', 41000.00),
(4, 2, 'Service', '2024-02-22', '2024-04-10', 'Equipment calibration services', 'Approved', 19000.00),
(5, 1, 'Material', '2024-02-25', '2024-04-15', 'Sand for mortar production', 'Pending Quotes', 23000.00),
(1, 3, 'Material', '2024-02-28', '2024-04-20', 'Pigments for colored concrete', 'Draft', 14000.00),
(3, 2, 'Service', '2024-03-01', '2024-04-25', 'Safety training and certification', 'Quotes Received', 17000.00),
(2, 1, 'Material', '2024-03-05', '2024-04-30', 'Fibers for reinforced concrete', 'Pending Quotes', 31000.00);

-- Sample Purchase Request Vendors (Multiple vendors per request - 44 relationships)
INSERT INTO PURCHASEREQUESTVENDORS (purchase_request_id, VENDOR_ID, quote_status, quoted_amount, quote_date, QUOTE_NOTES) VALUES
-- PR 1: Cement (3 vendors)
(1, 1, 'Received', 44500.00, '2024-01-20', 'Bulk discount available for orders over 100 tons'),
(1, 2, 'Received', 45200.00, '2024-01-21', 'Premium quality cement with fast delivery'),
(1, 3, 'Received', 43800.00, '2024-01-22', 'Best price, standard delivery time'),
-- PR 2: Aggregates (2 vendors)
(2, 1, 'Pending', NULL, NULL, NULL),
(2, 4, 'Pending', NULL, NULL, NULL),
-- PR 3: Maintenance Service (3 vendors)
(3, 3, 'Selected', 27500.00, '2024-01-25', 'Comprehensive maintenance package'),
(3, 5, 'Received', 28800.00, '2024-01-26', 'Includes emergency support'),
(3, 6, 'Declined', NULL, '2024-01-27', 'Unable to meet timeline requirements'),
-- PR 4: Steel (4 vendors)
(4, 1, 'Received', 66000.00, '2024-01-28', 'Grade 60 steel, certified quality'),
(4, 2, 'Received', 67500.00, '2024-01-29', 'Premium grade with extended warranty'),
(4, 3, 'Received', 65200.00, '2024-01-30', 'Competitive pricing, bulk available'),
(4, 4, 'Pending', NULL, NULL, NULL),
-- PR 5: Transportation (2 vendors)
(5, 5, 'Pending', NULL, NULL, NULL),
(5, 6, 'Pending', NULL, NULL, NULL),
-- PR 7: Ready-mix (3 vendors)
(7, 1, 'Received', 88000.00, '2024-02-10', 'High-strength concrete mix'),
(7, 2, 'Received', 89500.00, '2024-02-11', 'Includes pumping service'),
(7, 4, 'Received', 87200.00, '2024-02-12', 'Best value, proven track record'),
-- PR 8: Quality Control (2 vendors)
(8, 3, 'Selected', 21500.00, '2024-02-13', 'ISO certified testing lab'),
(8, 6, 'Received', 22800.00, '2024-02-14', 'Comprehensive testing suite'),
-- PR 10: Limestone (3 vendors)
(10, 1, 'Received', 53000.00, '2024-02-18', 'High calcium content'),
(10, 2, 'Received', 54500.00, '2024-02-19', 'Premium grade limestone'),
(10, 4, 'Received', 52800.00, '2024-02-20', 'Competitive pricing'),
-- PR 13: Admixtures (2 vendors)
(13, 2, 'Received', 40500.00, '2024-02-25', 'Latest generation admixtures'),
(13, 5, 'Received', 41200.00, '2024-02-26', 'Proven performance in similar projects'),
-- PR 14: Calibration (2 vendors)
(14, 3, 'Selected', 18500.00, '2024-02-28', 'NIST traceable calibration'),
(14, 6, 'Received', 19500.00, '2024-03-01', 'Includes on-site service'),
-- PR 17: Safety Training (3 vendors)
(17, 1, 'Received', 16500.00, '2024-03-06', 'OSHA certified trainers'),
(17, 3, 'Received', 17200.00, '2024-03-07', 'Bilingual training materials'),
(17, 5, 'Received', 16800.00, '2024-03-08', 'Flexible scheduling options');

-- Sample Purchase Request Materials (12 relationships)
INSERT INTO PURCHASEREQUESTMATERIALS (purchase_request_id, MATERIAL_ID, quantity, ESTIMATED_UNIT_COST) VALUES
(1, 1, 150.00, 300.00),
(2, 2, 200.00, 160.00),
(4, 3, 100.00, 670.00),
(6, 4, 80.00, 150.00),
(7, 5, 250.00, 356.00),
(9, 6, 120.00, 150.00),
(10, 1, 300.00, 180.00),
(12, 2, 180.00, 144.44),
(13, 3, 100.00, 410.00),
(15, 4, 150.00, 153.33),
(16, 1, 70.00, 200.00),
(18, 2, 90.00, 344.44);

-- Sample Purchase Request Services (6 relationships)
INSERT INTO PURCHASEREQUESTSERVICES (purchase_request_id, SERVICE_ID, ESTIMATED_COST) VALUES
(3, 1, 28000.00),
(5, 2, 15000.00),
(8, 3, 22000.00),
(11, 4, 35000.00),
(14, 1, 19000.00),
(17, 2, 17000.00);

-- ============================================================================
-- SAMPLE DATA - VOUCHERS AND AGREEMENTS
-- ============================================================================

-- Insert sample vouchers (4 vouchers)
INSERT INTO VOUCHERS (inventory_id, USER_ID, qr_code, issue_date, expiry_date, STATUS) VALUES
(1, 2, 'QR-2024-001-ABC123', '2024-01-15', '2024-02-15', 'Active'),
(2, 3, 'QR-2024-002-DEF456', '2024-01-16', '2024-02-16', 'Active'),
(5, 4, 'QR-2024-003-GHI789', '2024-01-20', '2024-02-20', 'Used'),
(7, 6, 'QR-2024-004-JKL012', '2024-01-22', '2024-02-22', 'Active');

-- Insert sample agreements (4 agreements)
INSERT INTO AGREEMENTS (location_id, agreement_name, start_date, end_date, STATUS) VALUES
(1, 'Contrato Anual Cemento 2024', '2024-01-01', '2024-12-31', 'Active'),
(2, 'Acuerdo Servicios Mantenimiento', '2024-01-01', '2024-06-30', 'Active'),
(4, 'Contrato Agregados Q1-2024', '2024-01-01', '2024-03-31', 'Active'),
(5, 'Acuerdo Servicios Limpieza', '2024-01-15', '2024-12-31', 'Active');

-- Link materials to agreements (4 relationships)
INSERT INTO AGREEMENTMATERIALS (agreement_id, MATERIAL_ID) VALUES
(1, 1),
(1, 2),
(3, 4),
(3, 5);

-- Link services to agreements (4 relationships)
INSERT INTO AGREEMENTSERVICES (agreement_id, SERVICE_ID) VALUES
(2, 1),
(2, 2),
(4, 3),
(4, 4);

-- ============================================================================
-- DATA SUMMARY
-- ============================================================================
-- Total Records: 150+
-- - 6 Locations
-- - 8 Users
-- - 6 Vendors (14 vendor-location links)
-- - 6 Materials
-- - 4 Services (6 service-vendor links)
-- - 8 Inventory items
-- - 4 Maintenance Orders (6 material links)
-- - 4 Purchase Orders (4 material links, 4 service links)
-- - 18 Purchase Requests (44 vendor quotes, 12 material links, 6 service links)
-- - 4 Vouchers
-- - 4 Agreements (4 material links, 4 service links)
--
-- Made with Bob - DB2 Sample Data buy fixed by Sabo... Bob messed up real bad the DB2 migration :-/ 