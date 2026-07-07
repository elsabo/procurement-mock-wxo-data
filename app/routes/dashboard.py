"""
Dashboard stats API for CEMEX Procurement System

The Jinja2/HTMX pages this blueprint used to serve were replaced by the
Carbon React SPA (frontend/); this blueprint now only exposes /api/stats,
which the SPA's dashboard page consumes directly.
"""
from flask import Blueprint, jsonify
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

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api')


@dashboard_bp.route('/stats')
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
