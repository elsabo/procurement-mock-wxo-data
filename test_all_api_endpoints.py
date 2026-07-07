#!/usr/bin/env python3
"""
Comprehensive API Endpoint Testing Script
Tests all 60+ endpoints of the CEMEX Procurement System
"""

import requests
import json
from datetime import datetime, date
from typing import Dict, List, Tuple

# Configuration
BASE_URL = "http://localhost:8080"
HEADERS = {"Content-Type": "application/json"}

# Test results tracking
test_results = {
    "passed": 0,
    "failed": 0,
    "errors": []
}

def print_section(title: str):
    """Print a formatted section header"""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")

def test_endpoint(method: str, endpoint: str, data: Dict = None, expected_status: int = 200, description: str = "", extra_headers: Dict = None) -> Tuple[bool, any]:
    """Test a single endpoint and return success status and response"""
    try:
        url = f"{BASE_URL}{endpoint}"
        headers = {**HEADERS, **(extra_headers or {})}

        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=data)
        elif method == "PUT":
            response = requests.put(url, headers=headers, json=data)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers)
        else:
            raise ValueError(f"Unsupported method: {method}")
        
        success = response.status_code == expected_status
        
        if success:
            test_results["passed"] += 1
            status_icon = "✓"
        else:
            test_results["failed"] += 1
            status_icon = "✗"
            test_results["errors"].append({
                "endpoint": f"{method} {endpoint}",
                "expected": expected_status,
                "actual": response.status_code,
                "description": description
            })
        
        print(f"{status_icon} {method:6} {endpoint:50} [{response.status_code}] {description}")
        
        return success, response.json() if response.content else None
        
    except Exception as e:
        test_results["failed"] += 1
        test_results["errors"].append({
            "endpoint": f"{method} {endpoint}",
            "error": str(e),
            "description": description
        })
        print(f"✗ {method:6} {endpoint:50} [ERROR] {str(e)}")
        return False, None

def main():
    """Run all API endpoint tests"""
    
    print_section("CEMEX Procurement System - Comprehensive API Testing")
    print(f"Base URL: {BASE_URL}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # ========================================================================
    # SYSTEM ENDPOINTS
    # ========================================================================
    print_section("1. System Endpoints")
    
    test_endpoint("GET", "/health", description="Health check")
    test_endpoint("GET", "/api/stats", description="Dashboard statistics")
    
    # ========================================================================
    # LOCATION ENDPOINTS
    # ========================================================================
    print_section("2. Location Endpoints")
    
    test_endpoint("GET", "/api/locations", description="Get all locations")
    test_endpoint("GET", "/api/locations/1", description="Get location by ID")
    
    new_location = {
        "name": "Test Plant",
        "address": "Test Address 123",
        "city": "Test City",
        "state": "Test State",
        "country": "Mexico",
        "postal_code": "12345",
        "location_type": "Plant"
    }
    success, response = test_endpoint("POST", "/api/locations", data=new_location, expected_status=201, description="Create new location")
    location_id = response.get("data", {}).get("location_id") if success and response else None
    
    if location_id:
        update_data = {"name": "Updated Test Plant"}
        test_endpoint("PUT", f"/api/locations/{location_id}", data=update_data, description="Update location")
        test_endpoint("DELETE", f"/api/locations/{location_id}", description="Delete location")
    
    # ========================================================================
    # USER ENDPOINTS
    # ========================================================================
    print_section("3. User Endpoints")
    
    test_endpoint("GET", "/api/users", description="Get all users")
    test_endpoint("GET", "/api/users/1", description="Get user by ID")
    
    new_user = {
        "name": "Test User",
        "email": "test@cemex.com",
        "role": "Procurement Specialist",
        "location_id": 1
    }
    success, response = test_endpoint("POST", "/api/users", data=new_user, expected_status=201, description="Create new user")
    user_id = response.get("data", {}).get("user_id") if success and response else None
    
    if user_id:
        update_data = {"name": "Updated Test User"}
        test_endpoint("PUT", f"/api/users/{user_id}", data=update_data, description="Update user")
        test_endpoint("DELETE", f"/api/users/{user_id}", description="Delete user")
    
    # User-specific endpoints
    test_endpoint("GET", "/api/users/1/purchase-orders", description="Get user's purchase orders")
    test_endpoint("GET", "/api/users/1/maintenance-orders", description="Get user's maintenance orders")
    test_endpoint("GET", "/api/users/1/purchase-requests", description="Get user's purchase requests")
    test_endpoint("GET", "/api/users/1/vouchers", description="Get user's vouchers")
    test_endpoint("GET", "/api/users/1/activity", description="Get user's activity summary")
    
    # ========================================================================
    # VENDOR ENDPOINTS
    # ========================================================================
    print_section("4. Vendor Endpoints")
    
    test_endpoint("GET", "/api/vendors", description="Get all vendors")
    test_endpoint("GET", "/api/vendors/1", description="Get vendor by ID")
    
    new_vendor = {
        "vendor_name": "Test Vendor Inc",
        "contact_name": "John Doe",
        "contact_email": "john@testvendor.com",
        "contact_phone": "555-1234",
        "address": "123 Vendor St",
        "city": "Vendor City",
        "state": "Vendor State",
        "country": "Mexico"
    }
    success, response = test_endpoint("POST", "/api/vendors", data=new_vendor, expected_status=201, description="Create new vendor")
    vendor_id = response.get("data", {}).get("vendor_id") if success and response else None
    
    if vendor_id:
        update_data = {"vendor_name": "Updated Test Vendor Inc"}
        test_endpoint("PUT", f"/api/vendors/{vendor_id}", data=update_data, description="Update vendor")
        test_endpoint("DELETE", f"/api/vendors/{vendor_id}", description="Delete vendor")
    
    # ========================================================================
    # MATERIAL ENDPOINTS
    # ========================================================================
    print_section("5. Material Endpoints")
    
    test_endpoint("GET", "/api/materials", description="Get all materials")
    test_endpoint("GET", "/api/materials/1", description="Get material by ID")
    
    new_material = {
        "internal_code": "TEST-MAT-001",
        "short_description": "Test Material",
        "long_description": "This is a test material",
        "unit_of_measure": "KG",
        "vendor_id": 1,
        "unit_cost": 100.50,
        "material_type": "Raw Material"
    }
    success, response = test_endpoint("POST", "/api/materials", data=new_material, expected_status=201, description="Create new material")
    material_id = response.get("data", {}).get("material_id") if success and response else None
    
    if material_id:
        update_data = {"short_description": "Updated Test Material"}
        test_endpoint("PUT", f"/api/materials/{material_id}", data=update_data, description="Update material")
        test_endpoint("DELETE", f"/api/materials/{material_id}", description="Delete material")
    
    # ========================================================================
    # SERVICE ENDPOINTS
    # ========================================================================
    print_section("6. Service Endpoints")
    
    test_endpoint("GET", "/api/services", description="Get all services")
    test_endpoint("GET", "/api/services/1", description="Get service by ID")
    
    new_service = {
        "service_code": "TEST-SVC-001",
        "short_description": "Test Service",
        "long_description": "This is a test service",
        "service_type": "Maintenance",
        "unit_cost": 500.00
    }
    success, response = test_endpoint("POST", "/api/services", data=new_service, expected_status=201, description="Create new service")
    service_id = response.get("data", {}).get("service_id") if success and response else None
    
    if service_id:
        update_data = {"short_description": "Updated Test Service"}
        test_endpoint("PUT", f"/api/services/{service_id}", data=update_data, description="Update service")
        test_endpoint("DELETE", f"/api/services/{service_id}", description="Delete service")
    
    # ========================================================================
    # INVENTORY ENDPOINTS
    # ========================================================================
    print_section("7. Inventory Endpoints")
    
    test_endpoint("GET", "/api/inventory", description="Get all inventory")
    test_endpoint("GET", "/api/inventory/1", description="Get inventory by ID")
    
    new_inventory = {
        "material_id": 6,
        "location_id": 2,
        "quantity_on_hand": 100.0,
        "reorder_level": 20.0
    }
    success, response = test_endpoint("POST", "/api/inventory", data=new_inventory, expected_status=201, description="Create new inventory")
    inventory_id = response.get("data", {}).get("inventory_id") if success and response else None
    
    if inventory_id:
        update_data = {"quantity_on_hand": 150.0}
        test_endpoint("PUT", f"/api/inventory/{inventory_id}", data=update_data, description="Update inventory")
        test_endpoint("DELETE", f"/api/inventory/{inventory_id}", description="Delete inventory")
    
    # ========================================================================
    # MAINTENANCE ORDER ENDPOINTS
    # ========================================================================
    print_section("8. Maintenance Order Endpoints")
    
    test_endpoint("GET", "/api/maintenance-orders", description="Get all maintenance orders")
    test_endpoint("GET", "/api/maintenance-orders/1", description="Get maintenance order by ID")
    
    new_mo = {
        "order_name": "Test MO",
        "short_description": "Test maintenance order",
        "equipment_name": "Test Equipment",
        "requestor_id": 1,
        "location_id": 1,
        "request_date": date.today().isoformat(),
        "status": "Pending"
    }
    success, response = test_endpoint("POST", "/api/maintenance-orders", data=new_mo, expected_status=201, description="Create new maintenance order")
    mo_id = response.get("data", {}).get("maintenance_order_id") if success and response else None
    
    if mo_id:
        update_data = {"status": "In Progress"}
        test_endpoint("PUT", f"/api/maintenance-orders/{mo_id}", data=update_data, description="Update maintenance order")
        test_endpoint("DELETE", f"/api/maintenance-orders/{mo_id}", description="Delete maintenance order")
    
    # ========================================================================
    # PURCHASE ORDER ENDPOINTS
    # ========================================================================
    print_section("9. Purchase Order Endpoints")
    
    test_endpoint("GET", "/api/purchase-orders", description="Get all purchase orders")
    test_endpoint("GET", "/api/purchase-orders/1", description="Get purchase order by ID")
    
    new_po = {
        "requestor_id": 1,
        "location_id": 1,
        "order_type": "Material",
        "request_date": date.today().isoformat(),
        "status": "Pending",
        "total_cost": 1000.00
    }
    success, response = test_endpoint("POST", "/api/purchase-orders", data=new_po, expected_status=201, description="Create new purchase order")
    po_id = response.get("data", {}).get("purchase_order_id") if success and response else None
    
    if po_id:
        update_data = {"status": "Approved"}
        test_endpoint("PUT", f"/api/purchase-orders/{po_id}", data=update_data, description="Update purchase order")
        test_endpoint("DELETE", f"/api/purchase-orders/{po_id}", description="Delete purchase order")
    
    # ========================================================================
    # PURCHASE REQUEST ENDPOINTS (NEW in v1.1.0)
    # ========================================================================
    print_section("10. Purchase Request Endpoints (v1.1.0)")
    
    test_endpoint("GET", "/api/purchase-requests", description="Get all purchase requests")
    test_endpoint("GET", "/api/purchase-requests/1", description="Get purchase request by ID")
    
    new_pr = {
        "requestor_id": 1,
        "location_id": 1,
        "request_type": "Material",
        "request_date": date.today().isoformat(),
        "status": "Draft",
        "justification": "Test purchase request",
        "total_estimated_cost": 5000.00
    }
    success, response = test_endpoint("POST", "/api/purchase-requests", data=new_pr, expected_status=201, description="Create new purchase request")
    pr_id = response.get("data", {}).get("purchase_request_id") if success and response else None
    
    if pr_id:
        update_data = {"status": "Pending Quotes"}
        test_endpoint("PUT", f"/api/purchase-requests/{pr_id}", data=update_data, description="Update purchase request")
        
        # Test vendor quote endpoints
        quote_data = {
            "vendor_id": 1,
            "quote_status": "Pending"
        }
        test_endpoint("POST", f"/api/purchase-requests/{pr_id}/vendors", data=quote_data, expected_status=201, description="Add vendor to PR")
        test_endpoint("GET", f"/api/purchase-requests/{pr_id}/vendors", description="Get PR vendors")
        
        # Test material/service endpoints
        if new_pr["request_type"] == "Material":
            material_data = {
                "material_id": 1,
                "quantity": 10.0,
                "estimated_unit_cost": 100.00
            }
            test_endpoint("POST", f"/api/purchase-requests/{pr_id}/materials", data=material_data, expected_status=201, description="Add material to PR")
            test_endpoint("GET", f"/api/purchase-requests/{pr_id}/materials", description="Get PR materials")
        
        test_endpoint("DELETE", f"/api/purchase-requests/{pr_id}", description="Delete purchase request")
    
    # ========================================================================
    # VOUCHER ENDPOINTS
    # ========================================================================
    print_section("11. Voucher Endpoints")
    
    test_endpoint("GET", "/api/vouchers", description="Get all vouchers")
    test_endpoint("GET", "/api/vouchers/1", description="Get voucher by ID")
    
    new_voucher = {
        "inventory_id": 1,
        "user_id": 1,
        "qr_code": "TEST-QR-" + datetime.now().strftime("%Y%m%d%H%M%S"),
        "issue_date": date.today().isoformat(),
        "expiry_date": "2026-12-31",
        "status": "Active"
    }
    success, response = test_endpoint("POST", "/api/vouchers", data=new_voucher, expected_status=201, description="Create new voucher")
    voucher_id = response.get("data", {}).get("voucher_id") if success and response else None
    
    if voucher_id:
        update_data = {"status": "Used"}
        test_endpoint("PUT", f"/api/vouchers/{voucher_id}", data=update_data, description="Update voucher")
        test_endpoint("DELETE", f"/api/vouchers/{voucher_id}", description="Delete voucher")
    
    # ========================================================================
    # AGREEMENT ENDPOINTS
    # ========================================================================
    print_section("12. Agreement Endpoints")
    
    test_endpoint("GET", "/api/agreements", description="Get all agreements")
    test_endpoint("GET", "/api/agreements/1", description="Get agreement by ID")
    
    new_agreement = {
        "location_id": 1,
        "agreement_name": "Test Agreement",
        "start_date": date.today().isoformat(),
        "status": "Active"
    }
    success, response = test_endpoint("POST", "/api/agreements", data=new_agreement, expected_status=201, description="Create new agreement")
    agreement_id = response.get("data", {}).get("agreement_id") if success and response else None
    
    if agreement_id:
        update_data = {"status": "Expired"}
        test_endpoint("PUT", f"/api/agreements/{agreement_id}", data=update_data, description="Update agreement")
        test_endpoint("DELETE", f"/api/agreements/{agreement_id}", description="Delete agreement")

    # ========================================================================
    # AUTHENTICATION & API KEY ENDPOINTS (NEW in v1.3.0)
    # ========================================================================
    print_section("13. Authentication & API Key Endpoints (v1.3.0)")

    # Plain /api/* routes (tested above) never require credentials; /api/v2/*
    # mirrors the same routes behind JWT-or-API-key auth (see app/auth/guard.py).
    test_endpoint("GET", "/api/v2/locations", expected_status=401, description="v2 route without credentials")

    # Dedicated user for login testing: fresh salt/upassword bootstraps a
    # password on first login (see app/routes/auth.py).
    auth_test_user = {
        "name": "Auth Test User",
        "email": "auth-test@cemex.com",
        "role": "Procurement Specialist",
        "location_id": 1
    }
    success, response = test_endpoint("POST", "/api/users", data=auth_test_user, expected_status=201, description="Create user for auth testing")
    auth_user_id = response.get("data", {}).get("user_id") if success and response else None

    token = None
    if auth_user_id:
        login_data = {"email": "auth-test@cemex.com", "password": "Test1234!"}
        success, response = test_endpoint("POST", "/api/auth/login", data=login_data, description="Login (bootstraps password on first use)")
        token = response.get("data", {}).get("token") if success and response else None

        bad_login = {"email": "auth-test@cemex.com", "password": "wrong-password"}
        test_endpoint("POST", "/api/auth/login", data=bad_login, expected_status=401, description="Login with wrong password")

    if token:
        test_endpoint("GET", "/api/v2/locations", extra_headers={"Authorization": f"Bearer {token}"}, description="v2 route with valid JWT")
        test_endpoint("GET", "/api/v2/locations", extra_headers={"Authorization": "Bearer not-a-real-token"}, expected_status=401, description="v2 route with invalid JWT")

    # API key lifecycle
    new_key = {"name": "test-suite-key"}
    success, response = test_endpoint("POST", "/api/apikeys", data=new_key, expected_status=201, description="Create API key")
    apikey_id = response.get("data", {}).get("apikey_id") if success and response else None
    raw_key = response.get("data", {}).get("apikey") if success and response else None

    test_endpoint("GET", "/api/apikeys", description="Get all API keys")

    if apikey_id:
        test_endpoint("GET", f"/api/apikeys/{apikey_id}", description="Get API key by ID")
        test_endpoint("PUT", f"/api/apikeys/{apikey_id}", data={"name": "test-suite-key-renamed"}, description="Update API key")

    if raw_key:
        test_endpoint("POST", "/api/apikeys/validate", data={"apikey": raw_key}, description="Validate a real API key")
        test_endpoint("GET", "/api/v2/materials", extra_headers={"X-API-Key": raw_key}, description="v2 route with valid API key")

    test_endpoint("POST", "/api/apikeys/validate", data={"apikey": "not-a-real-key"}, description="Validate a bogus API key")
    test_endpoint("GET", "/api/v2/materials", extra_headers={"X-API-Key": "not-a-real-key"}, expected_status=401, description="v2 route with invalid API key")

    if apikey_id:
        test_endpoint("DELETE", f"/api/apikeys/{apikey_id}", description="Delete API key")

    if auth_user_id:
        test_endpoint("DELETE", f"/api/users/{auth_user_id}", description="Delete auth test user")

    # ========================================================================
    # QUERY PARAMETER TESTS
    # ========================================================================
    print_section("14. Query Parameter Tests")
    
    test_endpoint("GET", "/api/locations?page=1&per_page=5", description="Pagination test")
    test_endpoint("GET", "/api/materials?search=cement", description="Search test")
    test_endpoint("GET", "/api/purchase-orders?status=Approved", description="Filter test")
    test_endpoint("GET", "/api/users?sort=name&order=asc", description="Sort test")
    
    # ========================================================================
    # PRINT SUMMARY
    # ========================================================================
    print_section("Test Summary")
    
    total_tests = test_results["passed"] + test_results["failed"]
    pass_rate = (test_results["passed"] / total_tests * 100) if total_tests > 0 else 0
    
    print(f"Total Tests:  {total_tests}")
    print(f"Passed:       {test_results['passed']} ({pass_rate:.1f}%)")
    print(f"Failed:       {test_results['failed']}")
    
    if test_results["errors"]:
        print(f"\n{'='*80}")
        print("Failed Tests Details:")
        print(f"{'='*80}\n")
        for error in test_results["errors"]:
            print(f"Endpoint: {error.get('endpoint')}")
            print(f"Description: {error.get('description', 'N/A')}")
            if 'expected' in error:
                print(f"Expected: {error['expected']}, Actual: {error['actual']}")
            if 'error' in error:
                print(f"Error: {error['error']}")
            print()
    
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*80}\n")
    
    return test_results["failed"] == 0

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)

# Built by Sabo with the help of Bob 
