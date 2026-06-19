-- CEMEX Procurement System - Migration 001
-- Add Purchase Request Entity with Multi-Vendor Support
-- Date: 2026-06-19

-- ============================================================================
-- PURCHASE REQUEST TABLES
-- ============================================================================

-- Main Purchase Request Table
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
    total_estimated_cost DECIMAL(12,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (requestor_id) REFERENCES user(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE RESTRICT,
    FOREIGN KEY (approved_by_id) REFERENCES user(user_id) ON DELETE SET NULL,
    FOREIGN KEY (converted_to_po_id) REFERENCES purchaseorders(purchase_order_id) ON DELETE SET NULL,
    INDEX idx_pr_requestor (requestor_id),
    INDEX idx_pr_location (location_id),
    INDEX idx_pr_status (status),
    INDEX idx_pr_request_date (request_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Purchase Request Vendors Junction Table (Multi-Vendor Support)
CREATE TABLE purchaserequestvendors (
    pr_vendor_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_request_id INT NOT NULL,
    vendor_id INT NOT NULL,
    quote_status ENUM('Pending', 'Received', 'Declined', 'Selected') DEFAULT 'Pending',
    quoted_amount DECIMAL(12,2),
    quote_date DATE,
    quote_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (purchase_request_id) REFERENCES purchaserequests(purchase_request_id) ON DELETE CASCADE,
    FOREIGN KEY (vendor_id) REFERENCES vendor(vendor_id) ON DELETE RESTRICT,
    UNIQUE KEY unique_pr_vendor (purchase_request_id, vendor_id),
    INDEX idx_prv_status (quote_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Purchase Request Materials Junction Table
CREATE TABLE purchaserequestmaterials (
    pr_material_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_request_id INT NOT NULL,
    material_id INT NOT NULL,
    quantity DECIMAL(10,2) NOT NULL,
    estimated_unit_cost DECIMAL(10,2),
    FOREIGN KEY (purchase_request_id) REFERENCES purchaserequests(purchase_request_id) ON DELETE CASCADE,
    FOREIGN KEY (material_id) REFERENCES materials(material_id) ON DELETE RESTRICT,
    INDEX idx_prm_request (purchase_request_id),
    INDEX idx_prm_material (material_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Purchase Request Services Junction Table
CREATE TABLE purchaserequestservices (
    pr_service_id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_request_id INT NOT NULL,
    service_id INT NOT NULL,
    estimated_cost DECIMAL(10,2),
    FOREIGN KEY (purchase_request_id) REFERENCES purchaserequests(purchase_request_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE RESTRICT,
    INDEX idx_prs_request (purchase_request_id),
    INDEX idx_prs_service (service_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- SAMPLE DATA
-- ============================================================================

-- Sample Purchase Requests
INSERT INTO purchaserequests (requestor_id, location_id, request_type, request_date, required_by_date, justification, status, total_estimated_cost) VALUES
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

-- Sample Purchase Request Vendors (Multiple vendors per request)
-- Note: Only using vendor IDs 1-6 (existing vendors in database)
INSERT INTO purchaserequestvendors (purchase_request_id, vendor_id, quote_status, quoted_amount, quote_date, quote_notes) VALUES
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

-- Sample Purchase Request Materials
INSERT INTO purchaserequestmaterials (purchase_request_id, material_id, quantity, estimated_unit_cost) VALUES
-- PR 1: Cement
(1, 1, 150.00, 300.00),
-- PR 2: Aggregates
(2, 2, 200.00, 160.00),
-- PR 4: Steel
(4, 3, 100.00, 670.00),
-- PR 6: Additives
(6, 4, 80.00, 150.00),
-- PR 7: Ready-mix
(7, 5, 250.00, 356.00),
-- PR 9: Gypsum
(9, 6, 120.00, 150.00),
-- PR 10: Limestone
(10, 7, 300.00, 180.00),
-- PR 12: Fly ash
(12, 8, 180.00, 144.44),
-- PR 13: Admixtures
(13, 9, 100.00, 410.00),
-- PR 15: Sand
(15, 10, 150.00, 153.33),
-- PR 16: Pigments
(16, 1, 70.00, 200.00),
-- PR 18: Fibers
(18, 2, 90.00, 344.44);

-- Sample Purchase Request Services
INSERT INTO purchaserequestservices (purchase_request_id, service_id, estimated_cost) VALUES
-- PR 3: Maintenance
(3, 1, 28000.00),
-- PR 5: Transportation
(5, 2, 15000.00),
-- PR 8: Quality Control
(8, 3, 22000.00),
-- PR 11: Environmental Consulting
(11, 4, 35000.00),
-- PR 14: Calibration
(14, 5, 19000.00),
-- PR 17: Safety Training
(17, 1, 17000.00);

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Count purchase requests by status
-- SELECT status, COUNT(*) as count FROM purchaserequests GROUP BY status;

-- Count vendors per purchase request
-- SELECT pr.purchase_request_id, pr.status, COUNT(prv.vendor_id) as vendor_count
-- FROM purchaserequests pr
-- LEFT JOIN purchaserequestvendors prv ON pr.purchase_request_id = prv.purchase_request_id
-- GROUP BY pr.purchase_request_id, pr.status;

-- Show purchase requests with quote details
-- SELECT pr.purchase_request_id, pr.request_type, pr.status, 
--        v.vendor_name, prv.quote_status, prv.quoted_amount
-- FROM purchaserequests pr
-- JOIN purchaserequestvendors prv ON pr.purchase_request_id = prv.purchase_request_id
-- JOIN vendor v ON prv.vendor_id = v.vendor_id
-- ORDER BY pr.purchase_request_id, prv.quoted_amount;

-- Made with Bob
