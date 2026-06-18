"""
Dashboard routes for CEMEX Procurement System
Provides web UI for viewing all procurement data
"""
from flask import Blueprint, render_template, jsonify, request
from app.database import db
from app.models.location import Location
from app.models.user import User
from app.models.vendor import Vendor
from app.models.material import Material
from app.models.service import Service
from app.models.inventory import Inventory
from app.models.maintenance_order import MaintenanceOrder
from app.models.purchase_order import PurchaseOrder
from app.models.voucher import Voucher
from app.models.agreement import Agreement

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='')

@dashboard_bp.route('/')
def index():
    """Dashboard home page with overview statistics"""
    return render_template('dashboard/index.html')

@dashboard_bp.route('/locations')
def locations_page():
    """Locations list page"""
    return render_template('dashboard/locations.html')

@dashboard_bp.route('/users')
def users_page():
    """Users list page"""
    return render_template('dashboard/users.html')

@dashboard_bp.route('/vendors')
def vendors_page():
    """Vendors list page"""
    return render_template('dashboard/vendors.html')

@dashboard_bp.route('/materials')
def materials_page():
    """Materials list page"""
    return render_template('dashboard/materials.html')

@dashboard_bp.route('/services')
def services_page():
    """Services list page"""
    return render_template('dashboard/services.html')

@dashboard_bp.route('/inventory')
def inventory_page():
    """Inventory list page"""
    return render_template('dashboard/inventory.html')

@dashboard_bp.route('/maintenance-orders')
def maintenance_orders_page():
    """Maintenance Orders list page"""
    return render_template('dashboard/maintenance_orders.html')

@dashboard_bp.route('/purchase-orders')
def purchase_orders_page():
    """Purchase Orders list page"""
    return render_template('dashboard/purchase_orders.html')

@dashboard_bp.route('/vouchers')
def vouchers_page():
    """Vouchers list page"""
    return render_template('dashboard/vouchers.html')

@dashboard_bp.route('/agreements')
def agreements_page():
    """Agreements list page"""
    return render_template('dashboard/agreements.html')

# HTMX endpoints for loading data tables
@dashboard_bp.route('/htmx/locations-table')
def htmx_locations_table():
    """Load locations table via HTMX"""
    search = request.args.get('search', '').strip()
    location_type = request.args.get('location_type', '').strip()
    
    query = Location.query
    if search:
        query = query.filter(
            (Location.name.ilike(f'%{search}%')) |
            (Location.city.ilike(f'%{search}%')) |
            (Location.state.ilike(f'%{search}%'))
        )
    if location_type:
        query = query.filter(Location.location_type == location_type)
    
    locations = query.order_by(Location.name).all()
    return render_template('dashboard/partials/locations_table.html', locations=locations)

@dashboard_bp.route('/htmx/users-table')
def htmx_users_table():
    """Load users table via HTMX"""
    search = request.args.get('search', '').strip()
    role = request.args.get('role', '').strip()
    
    query = User.query
    if search:
        query = query.filter(User.name.ilike(f'%{search}%'))
    if role:
        query = query.filter(User.role == role)
    
    users = query.order_by(User.name).all()
    return render_template('dashboard/partials/users_table.html', users=users)

@dashboard_bp.route('/htmx/vendors-table')
def htmx_vendors_table():
    """Load vendors table via HTMX"""
    search = request.args.get('search', '').strip()
    
    query = Vendor.query
    if search:
        query = query.filter(
            (Vendor.vendor_name.ilike(f'%{search}%')) |
            (Vendor.contact_name.ilike(f'%{search}%'))
        )
    
    vendors = query.order_by(Vendor.vendor_name).all()
    return render_template('dashboard/partials/vendors_table.html', vendors=vendors)

@dashboard_bp.route('/htmx/materials-table')
def htmx_materials_table():
    """Load materials table via HTMX"""
    search = request.args.get('search', '').strip()
    
    query = Material.query
    if search:
        query = query.filter(
            (Material.internal_code.ilike(f'%{search}%')) |
            (Material.short_description.ilike(f'%{search}%'))
        )
    
    materials = query.order_by(Material.internal_code).all()
    return render_template('dashboard/partials/materials_table.html', materials=materials)

@dashboard_bp.route('/htmx/services-table')
def htmx_services_table():
    """Load services table via HTMX"""
    search = request.args.get('search', '').strip()
    
    query = Service.query
    if search:
        query = query.filter(
            (Service.short_description.ilike(f'%{search}%')) |
            (Service.long_description.ilike(f'%{search}%'))
        )
    
    services = query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/services_table.html', services=services)

@dashboard_bp.route('/htmx/inventory-table')
def htmx_inventory_table():
    """Load inventory table via HTMX"""
    search = request.args.get('search', '').strip()
    low_stock = request.args.get('low_stock', '').strip()
    
    query = Inventory.query
    if search:
        query = query.join(Material).filter(
            (Material.internal_code.ilike(f'%{search}%')) |
            (Material.short_description.ilike(f'%{search}%'))
        )
    if low_stock == 'true':
        query = query.filter(Inventory.quantity < Inventory.reorder_point)
    
    inventory = query.order_by(Inventory.inventory_id).all()
    return render_template('dashboard/partials/inventory_table.html', inventory=inventory)

@dashboard_bp.route('/htmx/maintenance-orders-table')
def htmx_maintenance_orders_table():
    """Load maintenance orders table via HTMX"""
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    
    query = MaintenanceOrder.query
    if search:
        query = query.filter(
            (MaintenanceOrder.order_name.ilike(f'%{search}%')) |
            (MaintenanceOrder.short_description.ilike(f'%{search}%'))
        )
    if status:
        query = query.filter(MaintenanceOrder.status == status)
    
    orders = query.order_by(MaintenanceOrder.created_at.desc()).all()
    return render_template('dashboard/partials/maintenance_orders_table.html', orders=orders)

@dashboard_bp.route('/htmx/purchase-orders-table')
def htmx_purchase_orders_table():
    """Load purchase orders table via HTMX"""
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    
    query = PurchaseOrder.query
    if search:
        query = query.filter(PurchaseOrder.order_type.ilike(f'%{search}%'))
    if status:
        query = query.filter(PurchaseOrder.status == status)
    
    orders = query.order_by(PurchaseOrder.created_at.desc()).all()
    return render_template('dashboard/partials/purchase_orders_table.html', orders=orders)

@dashboard_bp.route('/htmx/vouchers-table')
def htmx_vouchers_table():
    """Load vouchers table via HTMX"""
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    
    query = Voucher.query
    if search:
        query = query.filter(Voucher.qr_code.ilike(f'%{search}%'))
    if status:
        query = query.filter(Voucher.status == status)
    
    vouchers = query.order_by(Voucher.created_at.desc()).all()
    return render_template('dashboard/partials/vouchers_table.html', vouchers=vouchers)

@dashboard_bp.route('/htmx/agreements-table')
def htmx_agreements_table():
    """Load agreements table via HTMX"""
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    
    query = Agreement.query
    if search:
        query = query.filter(Agreement.agreement_name.ilike(f'%{search}%'))
    if status:
        query = query.filter(Agreement.status == status)
    
    agreements = query.order_by(Agreement.start_date.desc()).all()
    return render_template('dashboard/partials/agreements_table.html', agreements=agreements)

# API endpoint for dashboard statistics
@dashboard_bp.route('/api/stats')
def api_stats():
    """Get dashboard statistics"""
    try:
        stats = {
            'locations': Location.query.count(),
            'users': User.query.count(),
            'vendors': Vendor.query.count(),
            'materials': Material.query.count(),
            'services': Service.query.count(),
            'inventory_items': Inventory.query.count(),
            'low_stock_items': Inventory.query.filter(
                Inventory.quantity < Inventory.reorder_point
            ).count(),
            'maintenance_orders': MaintenanceOrder.query.count(),
            'active_maintenance_orders': MaintenanceOrder.query.filter(
                MaintenanceOrder.status.in_(['Pending', 'In Progress'])
            ).count(),
            'purchase_orders': PurchaseOrder.query.count(),
            'active_purchase_orders': PurchaseOrder.query.filter(
                PurchaseOrder.status.in_(['Pending', 'Approved'])
            ).count(),
            'vouchers': Voucher.query.count(),
            'active_vouchers': Voucher.query.filter(
                Voucher.status == 'Active'
            ).count(),
            'agreements': Agreement.query.count(),
            'active_agreements': Agreement.query.filter(
                Agreement.status == 'Active'
            ).count()
        }
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Made with Bob
