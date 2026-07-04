// Mirrors the to_dict() shape of each SQLAlchemy model (see app/models/*.py).
// Field lists were verified against app/routes/*.py during the migration's exploration phase.

export interface Location {
  location_id: number
  name: string
  address: string
  city: string | null
  state: string | null
  country: string
  postal_code: string | null
  location_type: 'Plant' | 'Office' | string
  created_at: string
  updated_at: string
}

export interface User {
  user_id: number
  name: string
  role: string
  email: string | null
  manager_id: number | null
  location_id: number
  location_name?: string
  manager_name?: string
  created_at: string
  updated_at: string
}

export interface Vendor {
  vendor_id: number
  vendor_name: string
  contact_name: string | null
  contact_email: string | null
  contact_phone: string | null
  address: string | null
  locations: number[]
  created_at: string
  updated_at: string
}

export interface Material {
  material_id: number
  internal_code: string
  short_description: string
  long_description: string | null
  unit_of_measure: string
  picture_url: string | null
  vendor_id: number | null
  vendor_name?: string
  created_at: string
  updated_at: string
}

export interface Service {
  service_id: number
  short_description: string
  long_description: string | null
  vendors: number[]
  vendor_names: string[]
  created_at: string
  updated_at: string
}

export interface InventoryItem {
  inventory_id: number
  material_id: number
  location_id: number
  quantity: number
  reorder_point: number
  status: 'Low Stock' | 'OK'
  material_code?: string
  material_name?: string
  unit_of_measure?: string
  location_name?: string
  last_updated: string
}

export interface MaintenanceOrderMaterialLine {
  material_id: number
  material_code: string
  short_description: string
  quantity_used: number
}

export interface MaintenanceOrder {
  maintenance_order_id: number
  order_name: string
  short_description: string
  long_description: string | null
  equipment_name: string
  requestor_id: number
  assigned_to_id: number | null
  location_id: number
  request_date: string
  execution_date: string | null
  status: 'Pending' | 'In Progress' | 'Completed' | 'Cancelled' | string
  requestor_name?: string
  assigned_to_name?: string
  location_name?: string
  materials: MaintenanceOrderMaterialLine[]
  created_at: string
  updated_at: string
}

export interface PurchaseOrderMaterialLine {
  material_id: number
  material_code: string
  material_name: string
  quantity: number
  unit_cost: number
}

export interface PurchaseOrderServiceLine {
  service_id: number
  service_name: string
  cost: number
}

export interface PurchaseOrder {
  purchase_order_id: number
  requestor_id: number
  location_id: number
  order_type: 'Material' | 'Service'
  request_date: string
  fulfillment_date: string | null
  total_cost: number
  status: 'Pending' | 'Approved' | 'Fulfilled' | 'Cancelled' | string
  requestor_name?: string
  location_name?: string
  items: (PurchaseOrderMaterialLine | PurchaseOrderServiceLine)[]
  created_at: string
  updated_at: string
}

export interface Voucher {
  voucher_id: number
  qr_code: string
  recipient_id: number
  inventory_id: number
  issue_date: string
  expiry_date: string
  status: 'Active' | 'Used' | 'Expired' | 'Cancelled' | string
  material_code?: string
  material_name?: string
  user_name?: string
  is_expired: boolean
  created_at: string
  updated_at: string
}

export interface Agreement {
  agreement_id: number
  agreement_name: string
  location_id: number
  start_date: string
  end_date: string | null
  status: 'Active' | 'Expired' | 'Terminated' | string
  location_name?: string
  materials: number[]
  services: number[]
  created_at: string
  updated_at: string
}

export interface PurchaseRequestVendorQuote {
  pr_vendor_id: number
  vendor_id: number
  vendor_name: string
  vendor_contact?: string
  quote_status: 'Pending' | 'Received' | 'Selected' | 'Declined' | string
  quoted_amount: number | null
  quote_date: string | null
  quote_notes: string | null
}

export interface PurchaseRequestItemLine {
  material_id?: number
  service_id?: number
  quantity?: number
  estimated_unit_cost?: number | null
  estimated_cost?: number | null
  material_code?: string
  material_name?: string
  service_name?: string
}

export interface PurchaseRequest {
  purchase_request_id: number
  requestor_id: number
  request_type: 'Material' | 'Service'
  title?: string
  justification: string | null
  estimated_budget?: number
  total_estimated_cost: number
  required_by_date: string | null
  request_date: string
  status: 'Draft' | 'Pending Quotes' | 'Quotes Received' | 'Approved' | 'Rejected' | 'Converted' | string
  requestor_name?: string
  location_id: number
  location_name?: string
  approved_by_id?: number | null
  approved_by_name?: string
  approval_date?: string | null
  converted_to_po_id?: number | null
  vendors: PurchaseRequestVendorQuote[]
  vendors_count?: number
  items: PurchaseRequestItemLine[]
  created_at: string
  updated_at: string
}

export interface Stats {
  locations: number
  users: number
  vendors: number
  materials: number
  services: number
  inventory_items: number
  low_stock_items: number
  maintenance_orders: number
  active_maintenance_orders: number
  purchase_orders: number
  active_purchase_orders: number
  purchase_requests: number
  active_purchase_requests: number
  vouchers: number
  active_vouchers: number
  agreements: number
  active_agreements: number
}
