import { 
  Dashboard, 
  Location, 
  User, 
  Store, 
  Layers, 
  Settings, 
  InventoryManagement, 
  Tools, 
  ShoppingBag, 
  DocumentAdd, 
  Receipt, 
  Document 
} from '@carbon/icons-react';
export interface NavEntry {
  path: string;
  label: string;
  icon: React.ComponentType<any>; 
}

/*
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
*/

export const NAV_ENTRIES: NavEntry[] = [
  { path: '/', label: 'Dashboard', icon: Dashboard },
  { path: '/locations', label: 'Locations', icon: Location },
  { path: '/users', label: 'Users', icon: User },
  { path: '/vendors', label: 'Vendors', icon: Store },
  { path: '/materials', label: 'Materials', icon: Layers },
  { path: '/services', label: 'Services', icon: Settings },
  { path: '/inventory', label: 'Inventory', icon: InventoryManagement },
  { path: '/maintenance-orders', label: 'Maintenance', icon: Tools },
  { path: '/purchase-orders', label: 'Purchase Orders', icon: ShoppingBag },
  { path: '/purchase-requests', label: 'Requests', icon: DocumentAdd },
  { path: '/vouchers', label: 'Vouchers', icon: Receipt },
  { path: '/agreements', label: 'Agreements', icon: Document },
];