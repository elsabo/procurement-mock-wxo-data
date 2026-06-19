-- CEMEX Procurement System - Migration 002
-- Add Picture URL Support to Materials
-- Date: 2026-06-19

-- ============================================================================
-- ALTER MATERIALS TABLE
-- ============================================================================

-- Add picture_url column to materials table
ALTER TABLE materials 
ADD COLUMN picture_url VARCHAR(500) AFTER long_description;

-- ============================================================================
-- UPDATE EXISTING MATERIALS WITH SAMPLE IMAGES
-- ============================================================================

-- Update existing materials with placeholder images
-- Using a placeholder service for demonstration purposes

UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Cement' WHERE material_id = 1;
UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Aggregates' WHERE material_id = 2;
UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Steel+Bars' WHERE material_id = 3;
UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Additives' WHERE material_id = 4;
UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Ready-Mix' WHERE material_id = 5;
UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Gypsum' WHERE material_id = 6;
UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Limestone' WHERE material_id = 7;
UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Fly+Ash' WHERE material_id = 8;
UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Admixtures' WHERE material_id = 9;
UPDATE materials SET picture_url = 'https://via.placeholder.com/300x300/003D7A/FFFFFF?text=Sand' WHERE material_id = 10;

-- ============================================================================
-- VERIFICATION QUERY
-- ============================================================================

-- Verify picture_url column was added and populated
-- SELECT material_id, internal_code, short_description, picture_url FROM materials LIMIT 10;

-- Made with Bob
