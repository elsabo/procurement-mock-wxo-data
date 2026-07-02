"""
Pydantic input models for the CEMEX Procurement MCP server.

These mirror the writable fields documented in
docs/MCP_Server_API_Specification.MD. Computed fields (``*_name``),
primary keys and timestamps are intentionally omitted — they are returned
by the API but never sent.

Each model uses ``exclude_none=True`` at dump time (see server.py) so that
PUT/update payloads only carry the fields the caller actually set.
"""
from __future__ import annotations

from typing import Literal, Optional, List
from datetime import date

from pydantic import BaseModel, Field, ConfigDict


class _Base(BaseModel):
    # Reject unknown fields so the agent gets a clear error instead of a
    # silently-ignored typo.
    model_config = ConfigDict(extra="forbid")


# --------------------------------------------------------------------------
# Nested line-item models
# --------------------------------------------------------------------------
class MaintenanceMaterialLine(_Base):
    material_id: int
    quantity_used: float


class POMaterialLine(_Base):
    material_id: int
    quantity: float
    unit_cost: float


class POServiceLine(_Base):
    service_id: int
    cost: float


class PRMaterialLine(_Base):
    material_id: int
    quantity: float


class PRServiceLine(_Base):
    service_id: int
    description: Optional[str] = None


# --------------------------------------------------------------------------
# 1. Location
# --------------------------------------------------------------------------
LocationType = Literal["Plant", "Office", "Warehouse", "Distribution Center"]


class LocationCreate(_Base):
    name: str
    location_type: LocationType
    address: str
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None


class LocationUpdate(_Base):
    name: Optional[str] = None
    location_type: Optional[LocationType] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None


# --------------------------------------------------------------------------
# 2. User
# --------------------------------------------------------------------------
class UserCreate(_Base):
    name: str
    role: str
    location_id: int
    manager_id: Optional[int] = None


class UserUpdate(_Base):
    name: Optional[str] = None
    role: Optional[str] = None
    location_id: Optional[int] = None
    manager_id: Optional[int] = None


# --------------------------------------------------------------------------
# 3. Vendor
# --------------------------------------------------------------------------
class VendorCreate(_Base):
    vendor_name: str
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None
    location_ids: Optional[List[int]] = None


class VendorUpdate(_Base):
    vendor_name: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None


# --------------------------------------------------------------------------
# 4. Material
# --------------------------------------------------------------------------
class MaterialCreate(_Base):
    internal_code: str
    short_description: str
    unit_of_measure: str
    vendor_id: int
    picture_url: Optional[str] = Field(default=None, max_length=500)
    long_description: Optional[str] = None


class MaterialUpdate(_Base):
    internal_code: Optional[str] = None
    short_description: Optional[str] = None
    unit_of_measure: Optional[str] = None
    vendor_id: Optional[int] = None
    picture_url: Optional[str] = Field(default=None, max_length=500)
    long_description: Optional[str] = None


# --------------------------------------------------------------------------
# 5. Service
# --------------------------------------------------------------------------
class ServiceCreate(_Base):
    short_description: str
    long_description: Optional[str] = None
    vendor_ids: Optional[List[int]] = None


class ServiceUpdate(_Base):
    short_description: Optional[str] = None
    long_description: Optional[str] = None


# --------------------------------------------------------------------------
# 6. Inventory
# --------------------------------------------------------------------------
class InventoryCreate(_Base):
    material_id: int
    location_id: int
    quantity: float
    reorder_point: float


class InventoryUpdate(_Base):
    quantity: Optional[float] = None
    reorder_point: Optional[float] = None


# --------------------------------------------------------------------------
# 7. Maintenance Order
# --------------------------------------------------------------------------
MaintenanceStatus = Literal["Pending", "In Progress", "Completed", "Cancelled"]


class MaintenanceOrderCreate(_Base):
    order_name: str
    short_description: str
    equipment_name: str
    requestor_id: int
    assigned_to_id: int
    location_id: int
    request_date: date
    long_description: Optional[str] = None
    execution_date: Optional[date] = None
    status: Optional[MaintenanceStatus] = None
    materials: Optional[List[MaintenanceMaterialLine]] = None


class MaintenanceOrderUpdate(_Base):
    order_name: Optional[str] = None
    short_description: Optional[str] = None
    long_description: Optional[str] = None
    equipment_name: Optional[str] = None
    assigned_to_id: Optional[int] = None
    execution_date: Optional[date] = None
    status: Optional[MaintenanceStatus] = None


# --------------------------------------------------------------------------
# 8. Purchase Order
# --------------------------------------------------------------------------
OrderType = Literal["Material", "Service"]
PurchaseOrderStatus = Literal["Pending", "Approved", "Fulfilled", "Cancelled"]


class PurchaseOrderCreate(_Base):
    requestor_id: int
    location_id: int
    order_type: OrderType
    request_date: date
    total_cost: float = 0.0
    fulfillment_date: Optional[date] = None
    status: Optional[PurchaseOrderStatus] = None
    materials: Optional[List[POMaterialLine]] = None
    services: Optional[List[POServiceLine]] = None


class PurchaseOrderUpdate(_Base):
    status: Optional[PurchaseOrderStatus] = None
    fulfillment_date: Optional[date] = None


# --------------------------------------------------------------------------
# 9. Purchase Request
# --------------------------------------------------------------------------
RequestType = Literal["Material", "Service"]
PurchaseRequestStatus = Literal[
    "Draft", "Pending Quotes", "Quotes Received", "Approved", "Rejected", "Converted"
]
QuoteStatus = Literal["Pending", "Received", "Selected", "Declined"]


class PurchaseRequestCreate(_Base):
    requestor_id: int
    request_type: RequestType
    title: str = Field(max_length=200)
    description: Optional[str] = None
    justification: Optional[str] = None
    estimated_budget: Optional[float] = None
    required_by_date: Optional[date] = None
    materials: Optional[List[PRMaterialLine]] = None
    services: Optional[List[PRServiceLine]] = None


class PurchaseRequestUpdate(_Base):
    title: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = None
    justification: Optional[str] = None
    estimated_budget: Optional[float] = None
    required_by_date: Optional[date] = None
    status: Optional[PurchaseRequestStatus] = None


class VendorQuoteUpdate(_Base):
    quote_status: QuoteStatus
    quoted_price: Optional[float] = None
    quote_date: Optional[date] = None
    notes: Optional[str] = None


# --------------------------------------------------------------------------
# 10. Voucher
# --------------------------------------------------------------------------
VoucherStatus = Literal["Active", "Used", "Expired", "Cancelled"]


class VoucherCreate(_Base):
    user_id: int
    qr_code: str
    inventory_id: int
    issue_date: date
    expiry_date: date
    status: Optional[VoucherStatus] = None


class VoucherUpdate(_Base):
    status: Optional[VoucherStatus] = None
    expiry_date: Optional[date] = None


# --------------------------------------------------------------------------
# 11. Agreement
# --------------------------------------------------------------------------
AgreementStatus = Literal["Active", "Expired", "Terminated"]


class AgreementCreate(_Base):
    agreement_name: str
    location_id: int
    start_date: date
    end_date: date
    status: Optional[AgreementStatus] = None
    material_ids: Optional[List[int]] = None
    service_ids: Optional[List[int]] = None


class AgreementUpdate(_Base):
    agreement_name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[AgreementStatus] = None
