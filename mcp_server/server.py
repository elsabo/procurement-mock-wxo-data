"""
CEMEX Procurement — MCP server.

A thin Model Context Protocol layer over the existing Flask REST API. Every
tool forwards to an HTTP endpoint, so all validation, business rules and the
Db2 connection pool live in the Flask app — this server stays stateless.

Transport: Streamable HTTP (for IBM Cloud Code Engine). Run locally over
stdio by setting MCP_TRANSPORT=stdio.

Config (env):
  PROCUREMENT_API_BASE   Base URL of the Flask API (default http://localhost:8080)
  MCP_TRANSPORT          "http" (default) or "stdio"
  PORT                   Port to bind for HTTP (Code Engine injects this; default 8080)
  MCP_PATH               HTTP path the MCP endpoint is served on (default /mcp)
  PROCUREMENT_API_TOKEN  Optional bearer token forwarded to the Flask API
"""
from __future__ import annotations

import os

# Load variables from the local .env file
from dotenv import load_dotenv
from typing import Any, Optional

import httpx
from fastmcp import FastMCP

from models import (
    LocationCreate, LocationUpdate,
    UserCreate, UserUpdate,
    VendorCreate, VendorUpdate,
    MaterialCreate, MaterialUpdate,
    ServiceCreate, ServiceUpdate,
    InventoryCreate, InventoryUpdate,
    MaintenanceOrderCreate, MaintenanceOrderUpdate,
    PurchaseOrderCreate, PurchaseOrderUpdate,
    PurchaseRequestCreate, PurchaseRequestUpdate, VendorQuoteUpdate,
    VoucherCreate, VoucherUpdate,
    AgreementCreate, AgreementUpdate,
)

load_dotenv()

API_BASE = os.getenv("PROCUREMENT_API_BASE", "http://localhost:8080")
API_TOKEN = os.getenv("PROCUREMENT_API_TOKEN")

_headers = {"Accept": "application/json"}
if API_TOKEN:
    _headers["Authorization"] = f"Bearer {API_TOKEN}"

http = httpx.AsyncClient(base_url=API_BASE, headers=_headers, timeout=30.0)

mcp = FastMCP(
    name="cemex-procurement",
    instructions=(
        "Tools for the CEMEX Procurement Management System: locations, users, "
        "vendors, materials, services, inventory, maintenance orders, purchase "
        "orders, purchase requests (with multi-vendor quotes), vouchers and "
        "agreements. Tools are named <resource>_<operation>."
    ),
)


# --------------------------------------------------------------------------
# HTTP helpers — uniform request + error surfacing
# --------------------------------------------------------------------------
async def _request(method: str, path: str, **kw: Any) -> dict:
    """Call the Flask API and return parsed JSON, raising readable errors."""
    resp = await http.request(method, path, **kw)
    if resp.is_error:
        # Bubble up the API's structured error body when present.
        try:
            detail = resp.json()
        except Exception:
            detail = resp.text
        raise RuntimeError(f"{method} {path} -> {resp.status_code}: {detail}")
    return resp.json()


def _params(**kw: Any) -> dict:
    """Drop None-valued query params."""
    return {k: v for k, v in kw.items() if v is not None}


def _body(model: Any) -> dict:
    """Serialize a Pydantic model to a JSON-ready dict, omitting unset fields."""
    return model.model_dump(exclude_none=True, mode="json")


# ==========================================================================
# 1. Locations
# ==========================================================================
@mcp.tool
async def location_list(location_type: Optional[str] = None, city: Optional[str] = None,
                        state: Optional[str] = None) -> dict:
    """List locations, optionally filtered by type, city or state."""
    return await _request("GET", "/api/locations",
                          params=_params(location_type=location_type, city=city, state=state))


@mcp.tool
async def location_get(id: int) -> dict:
    """Get a single location by id."""
    return await _request("GET", f"/api/locations/{id}")


@mcp.tool
async def location_create(data: LocationCreate) -> dict:
    """Create a location (requires name, location_type, address)."""
    return await _request("POST", "/api/locations", json=_body(data))


@mcp.tool
async def location_update(id: int, data: LocationUpdate) -> dict:
    """Update fields of an existing location."""
    return await _request("PUT", f"/api/locations/{id}", json=_body(data))


@mcp.tool
async def location_delete(id: int) -> dict:
    """Delete a location by id."""
    return await _request("DELETE", f"/api/locations/{id}")


# ==========================================================================
# 2. Users
# ==========================================================================
@mcp.tool
async def user_list(role: Optional[str] = None, location_id: Optional[int] = None,
                    manager_id: Optional[int] = None) -> dict:
    """List users, optionally filtered by role, location_id or manager_id."""
    return await _request("GET", "/api/users",
                          params=_params(role=role, location_id=location_id, manager_id=manager_id))


@mcp.tool
async def user_get(id: int) -> dict:
    """Get a single user by id."""
    return await _request("GET", f"/api/users/{id}")


@mcp.tool
async def user_create(data: UserCreate) -> dict:
    """Create a user (requires name, role, location_id)."""
    return await _request("POST", "/api/users", json=_body(data))


@mcp.tool
async def user_update(id: int, data: UserUpdate) -> dict:
    """Update fields of an existing user."""
    return await _request("PUT", f"/api/users/{id}", json=_body(data))


@mcp.tool
async def user_delete(id: int) -> dict:
    """Delete a user by id."""
    return await _request("DELETE", f"/api/users/{id}")


@mcp.tool
async def user_get_subordinates(id: int) -> dict:
    """List users who report to the given user."""
    return await _request("GET", f"/api/users/{id}/subordinates")


@mcp.tool
async def user_requested_maintenance_orders(
    id: int, status: Optional[str] = None, start_date: Optional[str] = None,
    end_date: Optional[str] = None, limit: int = 100, offset: int = 0) -> dict:
    """Maintenance orders requested by the user (date filters are ISO 8601)."""
    return await _request("GET", f"/api/users/{id}/maintenance-orders/requested",
                          params=_params(status=status, start_date=start_date,
                                         end_date=end_date, limit=limit, offset=offset))


@mcp.tool
async def user_assigned_maintenance_orders(
    id: int, status: Optional[str] = None, start_date: Optional[str] = None,
    end_date: Optional[str] = None, limit: int = 100, offset: int = 0) -> dict:
    """Maintenance orders assigned to the user."""
    return await _request("GET", f"/api/users/{id}/maintenance-orders/assigned",
                          params=_params(status=status, start_date=start_date,
                                         end_date=end_date, limit=limit, offset=offset))


@mcp.tool
async def user_purchase_orders(
    id: int, status: Optional[str] = None, order_type: Optional[str] = None,
    start_date: Optional[str] = None, end_date: Optional[str] = None,
    limit: int = 100, offset: int = 0) -> dict:
    """Purchase orders raised by the user."""
    return await _request("GET", f"/api/users/{id}/purchase-orders",
                          params=_params(status=status, order_type=order_type,
                                         start_date=start_date, end_date=end_date,
                                         limit=limit, offset=offset))


@mcp.tool
async def user_vouchers(
    id: int, status: Optional[str] = None, start_date: Optional[str] = None,
    end_date: Optional[str] = None, limit: int = 100, offset: int = 0) -> dict:
    """Vouchers issued to the user."""
    return await _request("GET", f"/api/users/{id}/vouchers",
                          params=_params(status=status, start_date=start_date,
                                         end_date=end_date, limit=limit, offset=offset))


@mcp.tool
async def user_purchase_requests(
    id: int, status: Optional[str] = None, request_type: Optional[str] = None,
    start_date: Optional[str] = None, end_date: Optional[str] = None,
    limit: int = 100, offset: int = 0) -> dict:
    """Purchase requests created by the user."""
    return await _request("GET", f"/api/users/{id}/purchase-requests",
                          params=_params(status=status, request_type=request_type,
                                         start_date=start_date, end_date=end_date,
                                         limit=limit, offset=offset))


# ==========================================================================
# 3. Vendors
# ==========================================================================
@mcp.tool
async def vendor_list() -> dict:
    """List all vendors."""
    return await _request("GET", "/api/vendors")


@mcp.tool
async def vendor_get(id: int) -> dict:
    """Get a single vendor by id."""
    return await _request("GET", f"/api/vendors/{id}")


@mcp.tool
async def vendor_create(data: VendorCreate) -> dict:
    """Create a vendor (requires vendor_name; optional location_ids)."""
    return await _request("POST", "/api/vendors", json=_body(data))


@mcp.tool
async def vendor_update(id: int, data: VendorUpdate) -> dict:
    """Update fields of an existing vendor."""
    return await _request("PUT", f"/api/vendors/{id}", json=_body(data))


@mcp.tool
async def vendor_delete(id: int) -> dict:
    """Delete a vendor by id."""
    return await _request("DELETE", f"/api/vendors/{id}")


@mcp.tool
async def vendor_add_location(id: int, location_id: int) -> dict:
    """Associate a vendor with a location."""
    return await _request("POST", f"/api/vendors/{id}/locations", json={"location_id": location_id})


@mcp.tool
async def vendor_remove_location(vendor_id: int, location_id: int) -> dict:
    """Remove a vendor-location association."""
    return await _request("DELETE", f"/api/vendors/{vendor_id}/locations/{location_id}")


# ==========================================================================
# 4. Materials
# ==========================================================================
@mcp.tool
async def material_list(vendor_id: Optional[int] = None) -> dict:
    """List materials, optionally filtered by vendor_id."""
    return await _request("GET", "/api/materials", params=_params(vendor_id=vendor_id))


@mcp.tool
async def material_get(id: int) -> dict:
    """Get a single material by id."""
    return await _request("GET", f"/api/materials/{id}")


@mcp.tool
async def material_get_by_code(code: str) -> dict:
    """Get a material by its unique internal_code."""
    return await _request("GET", f"/api/materials/code/{code}")


@mcp.tool
async def material_create(data: MaterialCreate) -> dict:
    """Create a material (requires internal_code, short_description, unit_of_measure, vendor_id)."""
    return await _request("POST", "/api/materials", json=_body(data))


@mcp.tool
async def material_update(id: int, data: MaterialUpdate) -> dict:
    """Update fields of an existing material."""
    return await _request("PUT", f"/api/materials/{id}", json=_body(data))


@mcp.tool
async def material_delete(id: int) -> dict:
    """Delete a material by id."""
    return await _request("DELETE", f"/api/materials/{id}")


# ==========================================================================
# 5. Services
# ==========================================================================
@mcp.tool
async def service_list() -> dict:
    """List all services."""
    return await _request("GET", "/api/services")


@mcp.tool
async def service_get(id: int) -> dict:
    """Get a single service by id."""
    return await _request("GET", f"/api/services/{id}")


@mcp.tool
async def service_create(data: ServiceCreate) -> dict:
    """Create a service (requires short_description; optional vendor_ids)."""
    return await _request("POST", "/api/services", json=_body(data))


@mcp.tool
async def service_update(id: int, data: ServiceUpdate) -> dict:
    """Update fields of an existing service."""
    return await _request("PUT", f"/api/services/{id}", json=_body(data))


@mcp.tool
async def service_delete(id: int) -> dict:
    """Delete a service by id."""
    return await _request("DELETE", f"/api/services/{id}")


@mcp.tool
async def service_add_vendor(id: int, vendor_id: int) -> dict:
    """Associate a vendor with a service."""
    return await _request("POST", f"/api/services/{id}/vendors", json={"vendor_id": vendor_id})


@mcp.tool
async def service_remove_vendor(service_id: int, vendor_id: int) -> dict:
    """Remove a service-vendor association."""
    return await _request("DELETE", f"/api/services/{service_id}/vendors/{vendor_id}")


# ==========================================================================
# 6. Inventory
# ==========================================================================
@mcp.tool
async def inventory_list(location_id: Optional[int] = None,
                         material_id: Optional[int] = None) -> dict:
    """List inventory records, optionally filtered by location_id or material_id."""
    return await _request("GET", "/api/inventory",
                          params=_params(location_id=location_id, material_id=material_id))


@mcp.tool
async def inventory_get(id: int) -> dict:
    """Get a single inventory record by id."""
    return await _request("GET", f"/api/inventory/{id}")


@mcp.tool
async def inventory_low_stock(location_id: Optional[int] = None) -> dict:
    """List inventory items at or below their reorder point."""
    return await _request("GET", "/api/inventory/low-stock",
                          params=_params(location_id=location_id))


@mcp.tool
async def inventory_create(data: InventoryCreate) -> dict:
    """Create an inventory record (requires material_id, location_id, quantity, reorder_point)."""
    return await _request("POST", "/api/inventory", json=_body(data))


@mcp.tool
async def inventory_update(id: int, data: InventoryUpdate) -> dict:
    """Update quantity and/or reorder_point of an inventory record."""
    return await _request("PUT", f"/api/inventory/{id}", json=_body(data))


@mcp.tool
async def inventory_delete(id: int) -> dict:
    """Delete an inventory record by id."""
    return await _request("DELETE", f"/api/inventory/{id}")


# ==========================================================================
# 7. Maintenance Orders
# ==========================================================================
@mcp.tool
async def maintenance_order_list(
    status: Optional[str] = None, location_id: Optional[int] = None,
    requestor_id: Optional[int] = None, assigned_to_id: Optional[int] = None) -> dict:
    """List maintenance orders with optional filters."""
    return await _request("GET", "/api/maintenance-orders",
                          params=_params(status=status, location_id=location_id,
                                         requestor_id=requestor_id, assigned_to_id=assigned_to_id))


@mcp.tool
async def maintenance_order_get(id: int) -> dict:
    """Get a single maintenance order by id."""
    return await _request("GET", f"/api/maintenance-orders/{id}")


@mcp.tool
async def maintenance_order_create(data: MaintenanceOrderCreate) -> dict:
    """Create a maintenance order (see schema for required fields; optional materials[])."""
    return await _request("POST", "/api/maintenance-orders", json=_body(data))


@mcp.tool
async def maintenance_order_update(id: int, data: MaintenanceOrderUpdate) -> dict:
    """Update fields of an existing maintenance order."""
    return await _request("PUT", f"/api/maintenance-orders/{id}", json=_body(data))


@mcp.tool
async def maintenance_order_delete(id: int) -> dict:
    """Delete a maintenance order by id."""
    return await _request("DELETE", f"/api/maintenance-orders/{id}")


@mcp.tool
async def maintenance_order_add_material(id: int, material_id: int, quantity_used: float) -> dict:
    """Add a material line to a maintenance order."""
    return await _request("POST", f"/api/maintenance-orders/{id}/materials",
                          json={"material_id": material_id, "quantity_used": quantity_used})


@mcp.tool
async def maintenance_order_remove_material(order_id: int, material_id: int) -> dict:
    """Remove a material line from a maintenance order."""
    return await _request("DELETE", f"/api/maintenance-orders/{order_id}/materials/{material_id}")


# ==========================================================================
# 8. Purchase Orders
# ==========================================================================
@mcp.tool
async def purchase_order_list(
    status: Optional[str] = None, order_type: Optional[str] = None,
    location_id: Optional[int] = None, requestor_id: Optional[int] = None) -> dict:
    """List purchase orders with optional filters."""
    return await _request("GET", "/api/purchase-orders",
                          params=_params(status=status, order_type=order_type,
                                         location_id=location_id, requestor_id=requestor_id))


@mcp.tool
async def purchase_order_get(id: int) -> dict:
    """Get a single purchase order by id."""
    return await _request("GET", f"/api/purchase-orders/{id}")


@mcp.tool
async def purchase_order_create(data: PurchaseOrderCreate) -> dict:
    """Create a purchase order (requires requestor_id, location_id, order_type, request_date; provide materials[] or services[])."""
    return await _request("POST", "/api/purchase-orders", json=_body(data))


@mcp.tool
async def purchase_order_update(id: int, data: PurchaseOrderUpdate) -> dict:
    """Update status / fulfillment_date of a purchase order."""
    return await _request("PUT", f"/api/purchase-orders/{id}", json=_body(data))


@mcp.tool
async def purchase_order_delete(id: int) -> dict:
    """Delete a purchase order by id."""
    return await _request("DELETE", f"/api/purchase-orders/{id}")


@mcp.tool
async def purchase_order_add_material(id: int, material_id: int, quantity: float,
                                      unit_cost: float) -> dict:
    """Add a material line item to a purchase order."""
    return await _request("POST", f"/api/purchase-orders/{id}/materials",
                          json={"material_id": material_id, "quantity": quantity,
                                "unit_cost": unit_cost})


@mcp.tool
async def purchase_order_add_service(id: int, service_id: int, cost: float) -> dict:
    """Add a service line item to a purchase order."""
    return await _request("POST", f"/api/purchase-orders/{id}/services",
                          json={"service_id": service_id, "cost": cost})


# ==========================================================================
# 9. Purchase Requests (with multi-vendor quotes)
# ==========================================================================
@mcp.tool
async def purchase_request_list(
    status: Optional[str] = None, request_type: Optional[str] = None,
    requestor_id: Optional[int] = None) -> dict:
    """List purchase requests with optional filters."""
    return await _request("GET", "/api/purchase-requests",
                          params=_params(status=status, request_type=request_type,
                                         requestor_id=requestor_id))


@mcp.tool
async def purchase_request_get(id: int) -> dict:
    """Get a single purchase request by id (includes materials/services/vendor quotes)."""
    return await _request("GET", f"/api/purchase-requests/{id}")


@mcp.tool
async def purchase_request_create(data: PurchaseRequestCreate) -> dict:
    """Create a purchase request (requires requestor_id, request_type, title; provide materials[] or services[])."""
    return await _request("POST", "/api/purchase-requests", json=_body(data))


@mcp.tool
async def purchase_request_update(id: int, data: PurchaseRequestUpdate) -> dict:
    """Update fields of an existing purchase request."""
    return await _request("PUT", f"/api/purchase-requests/{id}", json=_body(data))


@mcp.tool
async def purchase_request_delete(id: int) -> dict:
    """Delete a purchase request (only allowed while in Draft status)."""
    return await _request("DELETE", f"/api/purchase-requests/{id}")


@mcp.tool
async def purchase_request_get_vendors(id: int) -> dict:
    """List the vendor quotes attached to a purchase request."""
    return await _request("GET", f"/api/purchase-requests/{id}/vendors")


@mcp.tool
async def purchase_request_add_vendor(id: int, vendor_id: int,
                                      notes: Optional[str] = None) -> dict:
    """Invite a vendor to quote on a purchase request."""
    return await _request("POST", f"/api/purchase-requests/{id}/vendors",
                          json=_params(vendor_id=vendor_id, notes=notes))


@mcp.tool
async def purchase_request_update_vendor_quote(id: int, vendor_id: int,
                                               data: VendorQuoteUpdate) -> dict:
    """Record/update a vendor's quote (status, price, date, notes) on a purchase request."""
    return await _request("PUT", f"/api/purchase-requests/{id}/vendors/{vendor_id}",
                          json=_body(data))


@mcp.tool
async def purchase_request_remove_vendor(id: int, vendor_id: int) -> dict:
    """Remove a vendor quote from a purchase request."""
    return await _request("DELETE", f"/api/purchase-requests/{id}/vendors/{vendor_id}")


@mcp.tool
async def purchase_request_approve(id: int) -> dict:
    """Approve a purchase request (status -> Approved)."""
    return await _request("POST", f"/api/purchase-requests/{id}/approve")


@mcp.tool
async def purchase_request_convert_to_po(id: int, selected_vendor_id: int) -> dict:
    """Convert an approved purchase request into a purchase order using the selected vendor."""
    return await _request("POST", f"/api/purchase-requests/{id}/convert-to-po",
                          json={"selected_vendor_id": selected_vendor_id})


# ==========================================================================
# 10. Vouchers
# ==========================================================================
@mcp.tool
async def voucher_list(status: Optional[str] = None,
                       recipient_id: Optional[int] = None) -> dict:
    """List vouchers, optionally filtered by status or recipient_id."""
    return await _request("GET", "/api/vouchers",
                          params=_params(status=status, recipient_id=recipient_id))


@mcp.tool
async def voucher_get(id: int) -> dict:
    """Get a single voucher by id."""
    return await _request("GET", f"/api/vouchers/{id}")


@mcp.tool
async def voucher_get_by_qr(qr_code: str) -> dict:
    """Look up a voucher by its QR code."""
    return await _request("GET", f"/api/vouchers/qr/{qr_code}")


@mcp.tool
async def voucher_create(data: VoucherCreate) -> dict:
    """Create a voucher (requires recipient_id, inventory_id, issue_date, expiry_date; QR auto-generated)."""
    return await _request("POST", "/api/vouchers", json=_body(data))


@mcp.tool
async def voucher_update(id: int, data: VoucherUpdate) -> dict:
    """Update status / expiry_date of a voucher."""
    return await _request("PUT", f"/api/vouchers/{id}", json=_body(data))


@mcp.tool
async def voucher_delete(id: int) -> dict:
    """Delete a voucher by id."""
    return await _request("DELETE", f"/api/vouchers/{id}")


# ==========================================================================
# 11. Agreements
# ==========================================================================
@mcp.tool
async def agreement_list(status: Optional[str] = None,
                         location_id: Optional[int] = None) -> dict:
    """List agreements, optionally filtered by status or location_id."""
    return await _request("GET", "/api/agreements",
                          params=_params(status=status, location_id=location_id))


@mcp.tool
async def agreement_get(id: int) -> dict:
    """Get a single agreement by id."""
    return await _request("GET", f"/api/agreements/{id}")


@mcp.tool
async def agreement_create(data: AgreementCreate) -> dict:
    """Create an agreement (requires agreement_name, location_id, start_date, end_date)."""
    return await _request("POST", "/api/agreements", json=_body(data))


@mcp.tool
async def agreement_update(id: int, data: AgreementUpdate) -> dict:
    """Update fields of an existing agreement."""
    return await _request("PUT", f"/api/agreements/{id}", json=_body(data))


@mcp.tool
async def agreement_delete(id: int) -> dict:
    """Delete an agreement by id."""
    return await _request("DELETE", f"/api/agreements/{id}")


@mcp.tool
async def agreement_add_material(id: int, material_id: int) -> dict:
    """Add a material to an agreement."""
    return await _request("POST", f"/api/agreements/{id}/materials",
                          json={"material_id": material_id})


@mcp.tool
async def agreement_add_service(id: int, service_id: int) -> dict:
    """Add a service to an agreement."""
    return await _request("POST", f"/api/agreements/{id}/services",
                          json={"service_id": service_id})


# ==========================================================================
# System
# ==========================================================================
@mcp.tool
async def system_stats() -> dict:
    """Real-time dashboard statistics across the whole system."""
    return await _request("GET", "/api/stats")


@mcp.tool
async def system_health() -> dict:
    """Health check of the underlying Flask API."""
    return await _request("GET", "/health")


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------
if __name__ == "__main__":
    transport = os.getenv("MCP_TRANSPORT", "http")
    if transport == "stdio":
        mcp.run()  # stdio for local clients (Claude Desktop, Insomnia, dev)
    else:
        mcp.run(
            transport="http",
            host="0.0.0.0",
            port=int(os.getenv("PORT", "8080")),
            path=os.getenv("MCP_PATH", "/mcp"),
        )
