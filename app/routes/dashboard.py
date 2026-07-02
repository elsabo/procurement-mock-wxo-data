"""
Dashboard routes for CEMEX Procurement System
Provides web UI for viewing all procurement data
"""
from flask import Blueprint, render_template, jsonify, request
from sqlalchemy.orm import joinedload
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
from app.models.purchase_request import PurchaseRequest

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='')

@dashboard_bp.route('/')
def index():
    return render_template('dashboard/index.html')

@dashboard_bp.route('/locations')
def locations_page():
    return render_template('dashboard/locations.html')

@dashboard_bp.route('/users')
def users_page():
    return render_template('dashboard/users.html')

@dashboard_bp.route('/vendors')
def vendors_page():
    return render_template('dashboard/vendors.html')

@dashboard_bp.route('/materials')
def materials_page():
    return render_template('dashboard/materials.html')

@dashboard_bp.route('/services')
def services_page():
    return render_template('dashboard/services.html')

@dashboard_bp.route('/inventory')
def inventory_page():
    return render_template('dashboard/inventory.html')

@dashboard_bp.route('/maintenance-orders')
def maintenance_orders_page():
    return render_template('dashboard/maintenance_orders.html')

@dashboard_bp.route('/purchase-orders')
def purchase_orders_page():
    return render_template('dashboard/purchase_orders.html')

@dashboard_bp.route('/purchase-requests')
def purchase_requests_page():
    return render_template('dashboard/purchase_requests.html')

@dashboard_bp.route('/vouchers')
def vouchers_page():
    return render_template('dashboard/vouchers.html')

@dashboard_bp.route('/agreements')
def agreements_page():
    return render_template('dashboard/agreements.html')


# ── HTMX table endpoints ──────────────────────────────────────────────────────

@dashboard_bp.route('/htmx/locations-table')
def htmx_locations_table():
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

    locations = query.order_by(Location.location_id).all()
    return render_template('dashboard/partials/locations_table.html', locations=locations)


@dashboard_bp.route('/htmx/users-table')
def htmx_users_table():
    search = request.args.get('search', '').strip()
    role = request.args.get('role', '').strip()

    query = User.query.options(joinedload(User.location), joinedload(User.manager))
    if search:
        query = query.filter(User.name.ilike(f'%{search}%'))
    if role:
        query = query.filter(User.role == role)

    users = query.order_by(User.user_id).all()
    return render_template('dashboard/partials/users_table.html', users=users)


@dashboard_bp.route('/htmx/vendors-table')
def htmx_vendors_table():
    search = request.args.get('search', '').strip()

    query = Vendor.query
    if search:
        query = query.filter(
            (Vendor.vendor_name.ilike(f'%{search}%')) |
            (Vendor.contact_name.ilike(f'%{search}%'))
        )

    vendors = query.order_by(Vendor.vendor_id).all()
    return render_template('dashboard/partials/vendors_table.html', vendors=vendors)


@dashboard_bp.route('/htmx/materials-table')
def htmx_materials_table():
    search = request.args.get('search', '').strip()

    query = Material.query.options(joinedload(Material.vendor))
    if search:
        query = query.filter(
            (Material.internal_code.ilike(f'%{search}%')) |
            (Material.short_description.ilike(f'%{search}%'))
        )

    materials = query.order_by(Material.material_id).all()
    return render_template('dashboard/partials/materials_table.html', materials=materials)


@dashboard_bp.route('/htmx/services-table')
def htmx_services_table():
    search = request.args.get('search', '').strip()

    query = Service.query
    if search:
        query = query.filter(
            (Service.short_description.ilike(f'%{search}%')) |
            (Service.long_description.ilike(f'%{search}%'))
        )

    services = query.order_by(Service.service_id).all()
    return render_template('dashboard/partials/services_table.html', services=services)


@dashboard_bp.route('/htmx/inventory-table')
def htmx_inventory_table():
    search = request.args.get('search', '').strip()
    low_stock = request.args.get('low_stock', '').strip()

    query = Inventory.query.options(
        joinedload(Inventory.material),
        joinedload(Inventory.location)
    )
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
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()

    query = MaintenanceOrder.query.options(
        joinedload(MaintenanceOrder.requestor),
        joinedload(MaintenanceOrder.assigned_to),
        joinedload(MaintenanceOrder.location)
    )
    if search:
        query = query.filter(
            (MaintenanceOrder.order_name.ilike(f'%{search}%')) |
            (MaintenanceOrder.short_description.ilike(f'%{search}%'))
        )
    if status:
        query = query.filter(MaintenanceOrder.status == status)

    orders = query.order_by(MaintenanceOrder.maintenance_order_id).all()
    return render_template('dashboard/partials/maintenance_orders_table.html', orders=orders)


@dashboard_bp.route('/htmx/purchase-orders-table')
def htmx_purchase_orders_table():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()

    query = PurchaseOrder.query.options(
        joinedload(PurchaseOrder.requestor),
        joinedload(PurchaseOrder.location)
    )
    if search:
        query = query.filter(PurchaseOrder.order_type.ilike(f'%{search}%'))
    if status:
        query = query.filter(PurchaseOrder.status == status)

    orders = query.order_by(PurchaseOrder.purchase_order_id).all()
    return render_template('dashboard/partials/purchase_orders_table.html', orders=orders)


@dashboard_bp.route('/htmx/purchase-requests-table')
def htmx_purchase_requests_table():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    request_type = request.args.get('request_type', '').strip()

    query = PurchaseRequest.query.options(
        joinedload(PurchaseRequest.requestor),
        joinedload(PurchaseRequest.location),
        joinedload(PurchaseRequest.vendors)
    )
    if search:
        query = query.join(User, PurchaseRequest.requestor_id == User.user_id).filter(
            (User.name.ilike(f'%{search}%')) |
            (PurchaseRequest.justification.ilike(f'%{search}%'))
        )
    if status:
        query = query.filter(PurchaseRequest.status == status)
    if request_type:
        query = query.filter(PurchaseRequest.request_type == request_type)

    requests = query.order_by(PurchaseRequest.purchase_request_id).all()
    return render_template('dashboard/partials/purchase_requests_table.html', requests=requests)


@dashboard_bp.route('/htmx/vouchers-table')
def htmx_vouchers_table():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()

    query = Voucher.query.options(
        joinedload(Voucher.user),
        joinedload(Voucher.inventory).joinedload(Inventory.material)
    )
    if search:
        query = query.filter(Voucher.qr_code.ilike(f'%{search}%'))
    if status:
        query = query.filter(Voucher.status == status)

    vouchers = query.order_by(Voucher.voucher_id).all()
    return render_template('dashboard/partials/vouchers_table.html', vouchers=vouchers)


@dashboard_bp.route('/htmx/agreements-table')
def htmx_agreements_table():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()

    query = Agreement.query.options(joinedload(Agreement.location))
    if search:
        query = query.filter(Agreement.agreement_name.ilike(f'%{search}%'))
    if status:
        query = query.filter(Agreement.status == status)

    agreements = query.order_by(Agreement.agreement_id).all()
    return render_template('dashboard/partials/agreements_table.html', agreements=agreements)


# ── Stats API ─────────────────────────────────────────────────────────────────

@dashboard_bp.route('/api/stats')
def api_stats():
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
            'purchase_requests': PurchaseRequest.query.count(),
            'active_purchase_requests': PurchaseRequest.query.filter(
                PurchaseRequest.status.in_(['Draft', 'Approved'])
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
