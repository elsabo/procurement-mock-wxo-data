export interface NavEntry {
  path: string
  label: string
}

// Mirrors the original HTMX dashboard's top nav (app/templates/base.html:606-619).
export const NAV_ENTRIES: NavEntry[] = [
  { path: '/', label: 'Dashboard' },
  { path: '/locations', label: 'Locations' },
  { path: '/users', label: 'Users' },
  { path: '/vendors', label: 'Vendors' },
  { path: '/materials', label: 'Materials' },
  { path: '/services', label: 'Services' },
  { path: '/inventory', label: 'Inventory' },
  { path: '/maintenance-orders', label: 'Maintenance' },
  { path: '/purchase-orders', label: 'Purchase Orders' },
  { path: '/purchase-requests', label: 'Requests' },
  { path: '/vouchers', label: 'Vouchers' },
  { path: '/agreements', label: 'Agreements' },
]
