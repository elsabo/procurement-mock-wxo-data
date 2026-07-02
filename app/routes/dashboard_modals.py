"""
Dashboard modal routes — detail view + edit + M-to-M relationship management
All endpoints live under /htmx and return HTML fragments for use with HTMX.
"""
from flask import Blueprint, render_template, request, jsonify
from sqlalchemy.orm import joinedload
from app.database import db
from app.models.location import Location
from app.models.user import User
from app.models.vendor import Vendor
from app.models.material import Material
from app.models.service import Service
from app.models.inventory import Inventory
from app.models.maintenance_order import MaintenanceOrder, MaintenanceOrderMaterial
from app.models.purchase_order import PurchaseOrder, PurchaseOrderMaterial, PurchaseOrderService
from app.models.voucher import Voucher
from app.models.agreement import Agreement, AgreementMaterial, AgreementService
from app.models.purchase_request import PurchaseRequest, PurchaseRequestVendor, PurchaseRequestMaterial, PurchaseRequestService

dashboard_modals_bp = Blueprint('dashboard_modals', __name__, url_prefix='/htmx')

# ── Helper ────────────────────────────────────────────────────────────────────

_CLOSE_REFRESH = ('', 204, {'HX-Trigger': '{"closeModal":null,"refreshTable":null}'})


def _ref_data():
    """Reference lists used by FK dropdowns across multiple modals."""
    return {
        'all_locations': Location.query.order_by(Location.name).all(),
        'all_users': User.query.order_by(User.name).all(),
        'all_vendors': Vendor.query.order_by(Vendor.vendor_name).all(),
        'all_materials': Material.query.order_by(Material.internal_code).all(),
        'all_services': Service.query.order_by(Service.short_description).all(),
    }


# ── Location modal ────────────────────────────────────────────────────────────

@dashboard_modals_bp.route('/locations/<int:loc_id>/modal')
def location_modal(loc_id):
    loc = Location.query.get_or_404(loc_id)
    return render_template('dashboard/partials/modal_locations.html', loc=loc)


@dashboard_modals_bp.route('/locations/<int:loc_id>/update', methods=['PUT'])
def location_update(loc_id):
    loc = Location.query.get_or_404(loc_id)
    f = request.form
    loc.name = f.get('name', loc.name).strip()
    loc.location_type = f.get('location_type', loc.location_type)
    loc.address = f.get('address', loc.address).strip()
    loc.city = f.get('city', loc.city or '').strip() or None
    loc.state = f.get('state', loc.state or '').strip() or None
    loc.country = f.get('country', loc.country).strip()
    loc.postal_code = f.get('postal_code', loc.postal_code or '').strip() or None
    db.session.commit()
    return _CLOSE_REFRESH


# ── User modal ────────────────────────────────────────────────────────────────

@dashboard_modals_bp.route('/users/<int:user_id>/modal')
def user_modal(user_id):
    user = User.query.options(
        joinedload(User.location),
        joinedload(User.manager)
    ).get_or_404(user_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_users.html', user=user, **ref)


@dashboard_modals_bp.route('/users/<int:user_id>/update', methods=['PUT'])
def user_update(user_id):
    user = User.query.get_or_404(user_id)
    f = request.form
    user.name = f.get('name', user.name).strip()
    user.role = f.get('role', user.role)
    email = f.get('email', '').strip()
    user.email = email or None
    loc_id = f.get('location_id')
    if loc_id:
        user.location_id = int(loc_id)
    mgr_id = f.get('manager_id', '').strip()
    user.manager_id = int(mgr_id) if mgr_id else None
    db.session.commit()
    return _CLOSE_REFRESH


# ── Vendor modal ──────────────────────────────────────────────────────────────

@dashboard_modals_bp.route('/vendors/<int:vendor_id>/modal')
def vendor_modal(vendor_id):
    vendor = Vendor.query.options(joinedload(Vendor.locations)).get_or_404(vendor_id)
    all_locations = Location.query.order_by(Location.name).all()
    return render_template('dashboard/partials/modal_vendors.html',
                           vendor=vendor, all_locations=all_locations)


@dashboard_modals_bp.route('/vendors/<int:vendor_id>/update', methods=['PUT'])
def vendor_update(vendor_id):
    vendor = Vendor.query.get_or_404(vendor_id)
    f = request.form
    vendor.vendor_name = f.get('vendor_name', vendor.vendor_name).strip()
    vendor.contact_name = f.get('contact_name', '').strip() or None
    vendor.contact_email = f.get('contact_email', '').strip() or None
    vendor.contact_phone = f.get('contact_phone', '').strip() or None
    vendor.address = f.get('address', '').strip() or None
    db.session.commit()
    return _CLOSE_REFRESH


@dashboard_modals_bp.route('/vendors/<int:vendor_id>/locations', methods=['POST'])
def vendor_add_location(vendor_id):
    vendor = Vendor.query.options(joinedload(Vendor.locations)).get_or_404(vendor_id)
    loc_id = request.form.get('location_id')
    if loc_id:
        loc = Location.query.get(int(loc_id))
        if loc and loc not in vendor.locations:
            vendor.locations.append(loc)
            db.session.commit()
    vendor = Vendor.query.options(joinedload(Vendor.locations)).get(vendor_id)
    all_locations = Location.query.order_by(Location.name).all()
    vendor = Vendor.query.options(joinedload(Vendor.locations)).get(vendor_id)
    all_locations = Location.query.order_by(Location.name).all()
    return render_template('dashboard/partials/modal_vendors_locations.html',
                           vendor=vendor, all_locations=all_locations)


@dashboard_modals_bp.route('/vendors/<int:vendor_id>/locations/<int:loc_id>', methods=['DELETE'])
def vendor_remove_location(vendor_id, loc_id):
    vendor = Vendor.query.options(joinedload(Vendor.locations)).get_or_404(vendor_id)
    loc = Location.query.get(loc_id)
    if loc and loc in vendor.locations:
        vendor.locations.remove(loc)
        db.session.commit()
    vendor = Vendor.query.options(joinedload(Vendor.locations)).get(vendor_id)
    all_locations = Location.query.order_by(Location.name).all()
    return render_template('dashboard/partials/modal_vendors_locations.html',
                           vendor=vendor, all_locations=all_locations)


# ── Material modal ────────────────────────────────────────────────────────────

@dashboard_modals_bp.route('/materials/<int:material_id>/modal')
def material_modal(material_id):
    material = Material.query.options(joinedload(Material.vendor)).get_or_404(material_id)
    all_vendors = Vendor.query.order_by(Vendor.vendor_name).all()
    return render_template('dashboard/partials/modal_materials.html',
                           material=material, all_vendors=all_vendors)


@dashboard_modals_bp.route('/materials/<int:material_id>/update', methods=['PUT'])
def material_update(material_id):
    material = Material.query.get_or_404(material_id)
    f = request.form
    material.internal_code = f.get('internal_code', material.internal_code).strip()
    material.short_description = f.get('short_description', material.short_description).strip()
    material.long_description = f.get('long_description', '').strip() or None
    material.unit_of_measure = f.get('unit_of_measure', material.unit_of_measure).strip()
    material.picture_url = f.get('picture_url', '').strip() or None
    vendor_id = f.get('vendor_id')
    if vendor_id:
        material.vendor_id = int(vendor_id)
    db.session.commit()
    return _CLOSE_REFRESH


# ── Service modal ─────────────────────────────────────────────────────────────

@dashboard_modals_bp.route('/services/<int:service_id>/modal')
def service_modal(service_id):
    service = Service.query.options(joinedload(Service.vendors)).get_or_404(service_id)
    all_vendors = Vendor.query.order_by(Vendor.vendor_name).all()
    return render_template('dashboard/partials/modal_services.html',
                           service=service, all_vendors=all_vendors)


@dashboard_modals_bp.route('/services/<int:service_id>/update', methods=['PUT'])
def service_update(service_id):
    service = Service.query.get_or_404(service_id)
    f = request.form
    service.short_description = f.get('short_description', service.short_description).strip()
    service.long_description = f.get('long_description', '').strip() or None
    db.session.commit()
    return _CLOSE_REFRESH


@dashboard_modals_bp.route('/services/<int:service_id>/vendors', methods=['POST'])
def service_add_vendor(service_id):
    service = Service.query.options(joinedload(Service.vendors)).get_or_404(service_id)
    vendor_id = request.form.get('vendor_id')
    if vendor_id:
        vendor = Vendor.query.get(int(vendor_id))
        if vendor and vendor not in service.vendors:
            service.vendors.append(vendor)
            db.session.commit()
    service = Service.query.options(joinedload(Service.vendors)).get(service_id)
    all_vendors = Vendor.query.order_by(Vendor.vendor_name).all()
    return render_template('dashboard/partials/modal_services_vendors.html',
                           service=service, all_vendors=all_vendors)


@dashboard_modals_bp.route('/services/<int:service_id>/vendors/<int:vendor_id>', methods=['DELETE'])
def service_remove_vendor(service_id, vendor_id):
    service = Service.query.options(joinedload(Service.vendors)).get_or_404(service_id)
    vendor = Vendor.query.get(vendor_id)
    if vendor and vendor in service.vendors:
        service.vendors.remove(vendor)
        db.session.commit()
    service = Service.query.options(joinedload(Service.vendors)).get(service_id)
    all_vendors = Vendor.query.order_by(Vendor.vendor_name).all()
    return render_template('dashboard/partials/modal_services_vendors.html',
                           service=service, all_vendors=all_vendors)


# ── Inventory modal ───────────────────────────────────────────────────────────

@dashboard_modals_bp.route('/inventory/<int:inv_id>/modal')
def inventory_modal(inv_id):
    item = Inventory.query.options(
        joinedload(Inventory.material),
        joinedload(Inventory.location)
    ).get_or_404(inv_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_locations = Location.query.order_by(Location.name).all()
    return render_template('dashboard/partials/modal_inventory.html',
                           item=item, all_materials=all_materials, all_locations=all_locations)


@dashboard_modals_bp.route('/inventory/<int:inv_id>/update', methods=['PUT'])
def inventory_update(inv_id):
    item = Inventory.query.get_or_404(inv_id)
    f = request.form
    mat_id = f.get('material_id')
    if mat_id:
        item.material_id = int(mat_id)
    loc_id = f.get('location_id')
    if loc_id:
        item.location_id = int(loc_id)
    item.quantity = float(f.get('quantity', item.quantity))
    item.reorder_point = float(f.get('reorder_point', item.reorder_point))
    db.session.commit()
    return _CLOSE_REFRESH


# ── Maintenance Order modal ───────────────────────────────────────────────────

@dashboard_modals_bp.route('/maintenance-orders/<int:mo_id>/modal')
def maintenance_order_modal(mo_id):
    order = MaintenanceOrder.query.options(
        joinedload(MaintenanceOrder.requestor),
        joinedload(MaintenanceOrder.assigned_to),
        joinedload(MaintenanceOrder.location),
        joinedload(MaintenanceOrder.materials).joinedload(MaintenanceOrderMaterial.material)
    ).get_or_404(mo_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_maintenance_orders.html', order=order, **ref)


@dashboard_modals_bp.route('/maintenance-orders/<int:mo_id>/update', methods=['PUT'])
def maintenance_order_update(mo_id):
    order = MaintenanceOrder.query.get_or_404(mo_id)
    f = request.form
    order.order_name = f.get('order_name', order.order_name).strip()
    order.short_description = f.get('short_description', order.short_description).strip()
    order.long_description = f.get('long_description', '').strip() or None
    order.equipment_name = f.get('equipment_name', order.equipment_name).strip()
    order.status = f.get('status', order.status)
    loc_id = f.get('location_id')
    if loc_id:
        order.location_id = int(loc_id)
    assigned_id = f.get('assigned_to_id', '').strip()
    order.assigned_to_id = int(assigned_id) if assigned_id else None
    exec_date = f.get('execution_date', '').strip()
    if exec_date:
        from datetime import date
        order.execution_date = date.fromisoformat(exec_date)
    else:
        order.execution_date = None
    db.session.commit()
    return _CLOSE_REFRESH


@dashboard_modals_bp.route('/maintenance-orders/<int:mo_id>/materials', methods=['POST'])
def maintenance_order_add_material(mo_id):
    order = MaintenanceOrder.query.options(
        joinedload(MaintenanceOrder.materials).joinedload(MaintenanceOrderMaterial.material)
    ).get_or_404(mo_id)
    mat_id = request.form.get('material_id')
    qty = request.form.get('quantity', '1')
    if mat_id:
        existing_ids = [m.material_id for m in order.materials]
        if int(mat_id) not in existing_ids:
            mom = MaintenanceOrderMaterial(
                maintenance_order_id=mo_id,
                material_id=int(mat_id),
                quantity_used=float(qty)
            )
            db.session.add(mom)
            db.session.commit()
    order = MaintenanceOrder.query.options(
        joinedload(MaintenanceOrder.materials).joinedload(MaintenanceOrderMaterial.material)
    ).get(mo_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    return render_template('dashboard/partials/modal_mo_materials.html',
                           order=order, all_materials=all_materials)


@dashboard_modals_bp.route('/maintenance-orders/<int:mo_id>/materials/<int:mat_id>', methods=['DELETE'])
def maintenance_order_remove_material(mo_id, mat_id):
    mom = MaintenanceOrderMaterial.query.filter_by(
        maintenance_order_id=mo_id, material_id=mat_id
    ).first()
    if mom:
        db.session.delete(mom)
        db.session.commit()
    order = MaintenanceOrder.query.options(
        joinedload(MaintenanceOrder.materials).joinedload(MaintenanceOrderMaterial.material)
    ).get(mo_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    return render_template('dashboard/partials/modal_mo_materials.html',
                           order=order, all_materials=all_materials)


# ── Purchase Order modal ──────────────────────────────────────────────────────

@dashboard_modals_bp.route('/purchase-orders/<int:po_id>/modal')
def purchase_order_modal(po_id):
    order = PurchaseOrder.query.options(
        joinedload(PurchaseOrder.requestor),
        joinedload(PurchaseOrder.location),
        joinedload(PurchaseOrder.materials).joinedload(PurchaseOrderMaterial.material),
        joinedload(PurchaseOrder.services).joinedload(PurchaseOrderService.service)
    ).get_or_404(po_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_purchase_orders.html', order=order, **ref)


@dashboard_modals_bp.route('/purchase-orders/<int:po_id>/update', methods=['PUT'])
def purchase_order_update(po_id):
    order = PurchaseOrder.query.get_or_404(po_id)
    f = request.form
    order.status = f.get('status', order.status)
    order.total_cost = float(f.get('total_cost', order.total_cost))
    loc_id = f.get('location_id')
    if loc_id:
        order.location_id = int(loc_id)
    fulfill_date = f.get('fulfillment_date', '').strip()
    if fulfill_date:
        from datetime import date
        order.fulfillment_date = date.fromisoformat(fulfill_date)
    else:
        order.fulfillment_date = None
    db.session.commit()
    return _CLOSE_REFRESH


@dashboard_modals_bp.route('/purchase-orders/<int:po_id>/materials', methods=['POST'])
def purchase_order_add_material(po_id):
    order = PurchaseOrder.query.options(
        joinedload(PurchaseOrder.materials).joinedload(PurchaseOrderMaterial.material)
    ).get_or_404(po_id)
    mat_id = request.form.get('material_id')
    qty = float(request.form.get('quantity', 1))
    unit_cost = float(request.form.get('unit_cost', 0))
    if mat_id:
        existing_ids = [m.material_id for m in order.materials]
        if int(mat_id) not in existing_ids:
            pom = PurchaseOrderMaterial(
                purchase_order_id=po_id,
                material_id=int(mat_id),
                quantity=qty,
                unit_cost=unit_cost
            )
            db.session.add(pom)
            db.session.commit()
    order = PurchaseOrder.query.options(
        joinedload(PurchaseOrder.materials).joinedload(PurchaseOrderMaterial.material),
        joinedload(PurchaseOrder.services).joinedload(PurchaseOrderService.service)
    ).get(po_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_services = Service.query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/modal_po_items.html',
                           order=order, all_materials=all_materials, all_services=all_services)


@dashboard_modals_bp.route('/purchase-orders/<int:po_id>/materials/<int:mat_id>', methods=['DELETE'])
def purchase_order_remove_material(po_id, mat_id):
    pom = PurchaseOrderMaterial.query.filter_by(
        purchase_order_id=po_id, material_id=mat_id
    ).first()
    if pom:
        db.session.delete(pom)
        db.session.commit()
    order = PurchaseOrder.query.options(
        joinedload(PurchaseOrder.materials).joinedload(PurchaseOrderMaterial.material),
        joinedload(PurchaseOrder.services).joinedload(PurchaseOrderService.service)
    ).get(po_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_services = Service.query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/modal_po_items.html',
                           order=order, all_materials=all_materials, all_services=all_services)


@dashboard_modals_bp.route('/purchase-orders/<int:po_id>/services', methods=['POST'])
def purchase_order_add_service(po_id):
    order = PurchaseOrder.query.options(
        joinedload(PurchaseOrder.services).joinedload(PurchaseOrderService.service)
    ).get_or_404(po_id)
    svc_id = request.form.get('service_id')
    cost = float(request.form.get('cost', 0))
    if svc_id:
        existing_ids = [s.service_id for s in order.services]
        if int(svc_id) not in existing_ids:
            pos = PurchaseOrderService(
                purchase_order_id=po_id,
                service_id=int(svc_id),
                cost=cost
            )
            db.session.add(pos)
            db.session.commit()
    order = PurchaseOrder.query.options(
        joinedload(PurchaseOrder.materials).joinedload(PurchaseOrderMaterial.material),
        joinedload(PurchaseOrder.services).joinedload(PurchaseOrderService.service)
    ).get(po_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_services = Service.query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/modal_po_items.html',
                           order=order, all_materials=all_materials, all_services=all_services)


@dashboard_modals_bp.route('/purchase-orders/<int:po_id>/services/<int:svc_id>', methods=['DELETE'])
def purchase_order_remove_service(po_id, svc_id):
    pos = PurchaseOrderService.query.filter_by(
        purchase_order_id=po_id, service_id=svc_id
    ).first()
    if pos:
        db.session.delete(pos)
        db.session.commit()
    order = PurchaseOrder.query.options(
        joinedload(PurchaseOrder.materials).joinedload(PurchaseOrderMaterial.material),
        joinedload(PurchaseOrder.services).joinedload(PurchaseOrderService.service)
    ).get(po_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_services = Service.query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/modal_po_items.html',
                           order=order, all_materials=all_materials, all_services=all_services)


# ── Voucher modal ─────────────────────────────────────────────────────────────

@dashboard_modals_bp.route('/vouchers/<int:voucher_id>/modal')
def voucher_modal(voucher_id):
    voucher = Voucher.query.options(
        joinedload(Voucher.user),
        joinedload(Voucher.inventory).joinedload(Inventory.material),
        joinedload(Voucher.inventory).joinedload(Inventory.location)
    ).get_or_404(voucher_id)
    return render_template('dashboard/partials/modal_vouchers.html', voucher=voucher)


@dashboard_modals_bp.route('/vouchers/<int:voucher_id>/update', methods=['PUT'])
def voucher_update(voucher_id):
    voucher = Voucher.query.get_or_404(voucher_id)
    f = request.form
    voucher.status = f.get('status', voucher.status)
    expiry = f.get('expiry_date', '').strip()
    if expiry:
        from datetime import date
        voucher.expiry_date = date.fromisoformat(expiry)
    db.session.commit()
    return _CLOSE_REFRESH


# ── Agreement modal ───────────────────────────────────────────────────────────

@dashboard_modals_bp.route('/agreements/<int:agr_id>/modal')
def agreement_modal(agr_id):
    agreement = Agreement.query.options(
        joinedload(Agreement.location),
        joinedload(Agreement.agreement_materials).joinedload(AgreementMaterial.material),
        joinedload(Agreement.agreement_services).joinedload(AgreementService.service)
    ).get_or_404(agr_id)
    all_locations = Location.query.order_by(Location.name).all()
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_services = Service.query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/modal_agreements.html',
                           agreement=agreement, all_locations=all_locations,
                           all_materials=all_materials, all_services=all_services)


@dashboard_modals_bp.route('/agreements/<int:agr_id>/update', methods=['PUT'])
def agreement_update(agr_id):
    agreement = Agreement.query.get_or_404(agr_id)
    f = request.form
    agreement.agreement_name = f.get('agreement_name', agreement.agreement_name).strip()
    agreement.status = f.get('status', agreement.status)
    loc_id = f.get('location_id')
    if loc_id:
        agreement.location_id = int(loc_id)
    from datetime import date
    start = f.get('start_date', '').strip()
    if start:
        agreement.start_date = date.fromisoformat(start)
    end = f.get('end_date', '').strip()
    agreement.end_date = date.fromisoformat(end) if end else None
    db.session.commit()
    return _CLOSE_REFRESH


@dashboard_modals_bp.route('/agreements/<int:agr_id>/materials', methods=['POST'])
def agreement_add_material(agr_id):
    agreement = Agreement.query.options(
        joinedload(Agreement.agreement_materials).joinedload(AgreementMaterial.material),
        joinedload(Agreement.agreement_services).joinedload(AgreementService.service)
    ).get_or_404(agr_id)
    mat_id = request.form.get('material_id')
    if mat_id:
        existing_ids = [am.material_id for am in agreement.agreement_materials]
        if int(mat_id) not in existing_ids:
            am = AgreementMaterial(agreement_id=agr_id, material_id=int(mat_id))
            db.session.add(am)
            db.session.commit()
    agreement = Agreement.query.options(
        joinedload(Agreement.agreement_materials).joinedload(AgreementMaterial.material),
        joinedload(Agreement.agreement_services).joinedload(AgreementService.service)
    ).get(agr_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_services = Service.query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/modal_agr_items.html',
                           agreement=agreement, all_materials=all_materials, all_services=all_services)


@dashboard_modals_bp.route('/agreements/<int:agr_id>/materials/<int:mat_id>', methods=['DELETE'])
def agreement_remove_material(agr_id, mat_id):
    am = AgreementMaterial.query.filter_by(
        agreement_id=agr_id, material_id=mat_id
    ).first()
    if am:
        db.session.delete(am)
        db.session.commit()
    agreement = Agreement.query.options(
        joinedload(Agreement.agreement_materials).joinedload(AgreementMaterial.material),
        joinedload(Agreement.agreement_services).joinedload(AgreementService.service)
    ).get(agr_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_services = Service.query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/modal_agr_items.html',
                           agreement=agreement, all_materials=all_materials, all_services=all_services)


@dashboard_modals_bp.route('/agreements/<int:agr_id>/services', methods=['POST'])
def agreement_add_service(agr_id):
    agreement = Agreement.query.options(
        joinedload(Agreement.agreement_materials).joinedload(AgreementMaterial.material),
        joinedload(Agreement.agreement_services).joinedload(AgreementService.service)
    ).get_or_404(agr_id)
    svc_id = request.form.get('service_id')
    if svc_id:
        existing_ids = [ag.service_id for ag in agreement.agreement_services]
        if int(svc_id) not in existing_ids:
            ag = AgreementService(agreement_id=agr_id, service_id=int(svc_id))
            db.session.add(ag)
            db.session.commit()
    agreement = Agreement.query.options(
        joinedload(Agreement.agreement_materials).joinedload(AgreementMaterial.material),
        joinedload(Agreement.agreement_services).joinedload(AgreementService.service)
    ).get(agr_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_services = Service.query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/modal_agr_items.html',
                           agreement=agreement, all_materials=all_materials, all_services=all_services)


@dashboard_modals_bp.route('/agreements/<int:agr_id>/services/<int:svc_id>', methods=['DELETE'])
def agreement_remove_service(agr_id, svc_id):
    ag = AgreementService.query.filter_by(
        agreement_id=agr_id, service_id=svc_id
    ).first()
    if ag:
        db.session.delete(ag)
        db.session.commit()
    agreement = Agreement.query.options(
        joinedload(Agreement.agreement_materials).joinedload(AgreementMaterial.material),
        joinedload(Agreement.agreement_services).joinedload(AgreementService.service)
    ).get(agr_id)
    all_materials = Material.query.order_by(Material.internal_code).all()
    all_services = Service.query.order_by(Service.short_description).all()
    return render_template('dashboard/partials/modal_agr_items.html',
                           agreement=agreement, all_materials=all_materials, all_services=all_services)


# ── Purchase Request modal ────────────────────────────────────────────────────

@dashboard_modals_bp.route('/purchase-requests/<int:pr_id>/modal')
def purchase_request_modal(pr_id):
    pr = PurchaseRequest.query.options(
        joinedload(PurchaseRequest.requestor),
        joinedload(PurchaseRequest.location),
        joinedload(PurchaseRequest.approved_by),
        joinedload(PurchaseRequest.vendors).joinedload(PurchaseRequestVendor.vendor),
        joinedload(PurchaseRequest.materials).joinedload(PurchaseRequestMaterial.material),
        joinedload(PurchaseRequest.services).joinedload(PurchaseRequestService.service)
    ).get_or_404(pr_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_purchase_requests.html', pr=pr, **ref)


@dashboard_modals_bp.route('/purchase-requests/<int:pr_id>/update', methods=['PUT'])
def purchase_request_update(pr_id):
    pr = PurchaseRequest.query.get_or_404(pr_id)
    f = request.form
    pr.request_type = f.get('request_type', pr.request_type)
    pr.justification = f.get('justification', '').strip() or None
    pr.total_estimated_cost = float(f.get('total_estimated_cost', pr.total_estimated_cost))
    pr.status = f.get('status', pr.status)
    loc_id = f.get('location_id')
    if loc_id:
        pr.location_id = int(loc_id)
    from datetime import date
    req_by = f.get('required_by_date', '').strip()
    pr.required_by_date = date.fromisoformat(req_by) if req_by else None
    db.session.commit()
    return _CLOSE_REFRESH


@dashboard_modals_bp.route('/purchase-requests/<int:pr_id>/vendors', methods=['POST'])
def purchase_request_add_vendor(pr_id):
    pr = PurchaseRequest.query.options(
        joinedload(PurchaseRequest.vendors).joinedload(PurchaseRequestVendor.vendor),
        joinedload(PurchaseRequest.materials).joinedload(PurchaseRequestMaterial.material),
        joinedload(PurchaseRequest.services).joinedload(PurchaseRequestService.service)
    ).get_or_404(pr_id)
    vendor_id = request.form.get('vendor_id')
    if vendor_id:
        existing_ids = [v.vendor_id for v in pr.vendors]
        if int(vendor_id) not in existing_ids:
            prv = PurchaseRequestVendor(
                purchase_request_id=pr_id,
                vendor_id=int(vendor_id),
                quote_status='Pending'
            )
            db.session.add(prv)
            db.session.commit()
    pr = _reload_pr(pr_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_pr_vendors.html', pr=pr, **ref)


@dashboard_modals_bp.route('/purchase-requests/<int:pr_id>/vendors/<int:vendor_id>', methods=['DELETE'])
def purchase_request_remove_vendor(pr_id, vendor_id):
    prv = PurchaseRequestVendor.query.filter_by(
        purchase_request_id=pr_id, vendor_id=vendor_id
    ).first()
    if prv:
        db.session.delete(prv)
        db.session.commit()
    pr = _reload_pr(pr_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_pr_vendors.html', pr=pr, **ref)


@dashboard_modals_bp.route('/purchase-requests/<int:pr_id>/materials', methods=['POST'])
def purchase_request_add_material(pr_id):
    pr = PurchaseRequest.query.options(
        joinedload(PurchaseRequest.materials).joinedload(PurchaseRequestMaterial.material),
        joinedload(PurchaseRequest.services).joinedload(PurchaseRequestService.service)
    ).get_or_404(pr_id)
    mat_id = request.form.get('material_id')
    qty = float(request.form.get('quantity', 1))
    est_cost = request.form.get('estimated_unit_cost', '').strip()
    if mat_id:
        existing_ids = [m.material_id for m in pr.materials]
        if int(mat_id) not in existing_ids:
            prm = PurchaseRequestMaterial(
                purchase_request_id=pr_id,
                material_id=int(mat_id),
                quantity=qty,
                estimated_unit_cost=float(est_cost) if est_cost else None
            )
            db.session.add(prm)
            db.session.commit()
    pr = _reload_pr(pr_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_pr_items.html', pr=pr, **ref)


@dashboard_modals_bp.route('/purchase-requests/<int:pr_id>/materials/<int:mat_id>', methods=['DELETE'])
def purchase_request_remove_material(pr_id, mat_id):
    prm = PurchaseRequestMaterial.query.filter_by(
        purchase_request_id=pr_id, material_id=mat_id
    ).first()
    if prm:
        db.session.delete(prm)
        db.session.commit()
    pr = _reload_pr(pr_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_pr_items.html', pr=pr, **ref)


@dashboard_modals_bp.route('/purchase-requests/<int:pr_id>/services', methods=['POST'])
def purchase_request_add_service(pr_id):
    pr = PurchaseRequest.query.options(
        joinedload(PurchaseRequest.materials).joinedload(PurchaseRequestMaterial.material),
        joinedload(PurchaseRequest.services).joinedload(PurchaseRequestService.service)
    ).get_or_404(pr_id)
    svc_id = request.form.get('service_id')
    est_cost = request.form.get('estimated_cost', '').strip()
    if svc_id:
        existing_ids = [s.service_id for s in pr.services]
        if int(svc_id) not in existing_ids:
            prs = PurchaseRequestService(
                purchase_request_id=pr_id,
                service_id=int(svc_id),
                estimated_cost=float(est_cost) if est_cost else None
            )
            db.session.add(prs)
            db.session.commit()
    pr = _reload_pr(pr_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_pr_items.html', pr=pr, **ref)


@dashboard_modals_bp.route('/purchase-requests/<int:pr_id>/services/<int:svc_id>', methods=['DELETE'])
def purchase_request_remove_service(pr_id, svc_id):
    prs = PurchaseRequestService.query.filter_by(
        purchase_request_id=pr_id, service_id=svc_id
    ).first()
    if prs:
        db.session.delete(prs)
        db.session.commit()
    pr = _reload_pr(pr_id)
    ref = _ref_data()
    return render_template('dashboard/partials/modal_pr_items.html', pr=pr, **ref)


def _reload_pr(pr_id):
    return PurchaseRequest.query.options(
        joinedload(PurchaseRequest.requestor),
        joinedload(PurchaseRequest.location),
        joinedload(PurchaseRequest.approved_by),
        joinedload(PurchaseRequest.vendors).joinedload(PurchaseRequestVendor.vendor),
        joinedload(PurchaseRequest.materials).joinedload(PurchaseRequestMaterial.material),
        joinedload(PurchaseRequest.services).joinedload(PurchaseRequestService.service)
    ).get(pr_id)

# Made with Bob
