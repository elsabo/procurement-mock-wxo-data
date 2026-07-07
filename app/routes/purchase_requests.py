"""
Purchase Request routes - API endpoints for purchase request management
"""
from flask import Blueprint, request, jsonify
from sqlalchemy import or_, and_
from datetime import datetime, date
from decimal import Decimal
from app.database import db
from app.models.purchase_request import (
    PurchaseRequest,
    PurchaseRequestVendor,
    PurchaseRequestMaterial,
    PurchaseRequestService
)
from app.models.user import User
from app.models.location import Location
from app.models.vendor import Vendor
from app.models.material import Material
from app.models.service import Service
from app.models.purchase_order import PurchaseOrder, PurchaseOrderMaterial, PurchaseOrderService

purchase_requests_bp = Blueprint('purchase_requests', __name__, url_prefix='/api/purchase-requests')


@purchase_requests_bp.route('', methods=['GET'])
def get_purchase_requests():
    """Get all purchase requests with optional filtering"""
    try:
        # Get query parameters
        status = request.args.get('status')
        request_type = request.args.get('request_type')
        requestor_id = request.args.get('requestor_id', type=int)
        location_id = request.args.get('location_id', type=int)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        search = request.args.get('search')
        
        # Build query
        query = PurchaseRequest.query
        
        # Apply filters
        if status:
            query = query.filter(PurchaseRequest.status == status)
        
        if request_type:
            query = query.filter(PurchaseRequest.request_type == request_type)
        
        if requestor_id:
            query = query.filter(PurchaseRequest.requestor_id == requestor_id)
        
        if location_id:
            query = query.filter(PurchaseRequest.location_id == location_id)
        
        if start_date:
            query = query.filter(PurchaseRequest.request_date >= start_date)
        
        if end_date:
            query = query.filter(PurchaseRequest.request_date <= end_date)
        
        if search:
            search_pattern = f'%{search}%'
            query = query.join(User).filter(
                or_(
                    User.name.ilike(search_pattern),
                    PurchaseRequest.justification.ilike(search_pattern)
                )
            )
        
        # Execute query
        purchase_requests = query.all()
        
        return jsonify({
            'success': True,
            'data': [pr.to_dict() for pr in purchase_requests],
            'count': len(purchase_requests)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>', methods=['GET'])
def get_purchase_request(pr_id):
    """Get a specific purchase request by ID"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': purchase_request.to_dict(include_details=True)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('', methods=['POST'])
def create_purchase_request():
    """Create a new purchase request"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['requestor_id', 'location_id', 'request_type', 'request_date']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Create purchase request
        purchase_request = PurchaseRequest(
            requestor_id=data['requestor_id'],
            location_id=data['location_id'],
            request_type=data['request_type'],
            request_date=datetime.strptime(data['request_date'], '%Y-%m-%d').date(),
            required_by_date=datetime.strptime(data['required_by_date'], '%Y-%m-%d').date() if data.get('required_by_date') else None,
            justification=data.get('justification'),
            status=data.get('status', 'Draft'),
            total_estimated_cost=Decimal(str(data.get('total_estimated_cost', 0)))
        )
        
        db.session.add(purchase_request)
        db.session.flush()  # Get the ID
        
        # Add vendors if provided
        if 'vendors' in data and data['vendors']:
            for vendor_data in data['vendors']:
                pr_vendor = PurchaseRequestVendor(
                    purchase_request_id=purchase_request.purchase_request_id,
                    vendor_id=vendor_data['vendor_id'],
                    quote_status=vendor_data.get('quote_status', 'Pending')
                )
                db.session.add(pr_vendor)
        
        # Add materials if Material type
        if data['request_type'] == 'Material' and 'materials' in data:
            for material_data in data['materials']:
                pr_material = PurchaseRequestMaterial(
                    purchase_request_id=purchase_request.purchase_request_id,
                    material_id=material_data['material_id'],
                    quantity=Decimal(str(material_data['quantity'])),
                    estimated_unit_cost=Decimal(str(material_data.get('estimated_unit_cost', 0))) if material_data.get('estimated_unit_cost') else None
                )
                db.session.add(pr_material)
        
        # Add services if Service type
        if data['request_type'] == 'Service' and 'services' in data:
            for service_data in data['services']:
                pr_service = PurchaseRequestService(
                    purchase_request_id=purchase_request.purchase_request_id,
                    service_id=service_data['service_id'],
                    estimated_cost=Decimal(str(service_data.get('estimated_cost', 0))) if service_data.get('estimated_cost') else None
                )
                db.session.add(pr_service)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': purchase_request.to_dict(include_details=True),
            'message': 'Purchase request created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>', methods=['PUT'])
def update_purchase_request(pr_id):
    """Update an existing purchase request"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        data = request.get_json()
        
        # Update fields
        if 'request_type' in data:
            purchase_request.request_type = data['request_type']
        if 'request_date' in data:
            purchase_request.request_date = datetime.strptime(data['request_date'], '%Y-%m-%d').date()
        if 'required_by_date' in data:
            purchase_request.required_by_date = datetime.strptime(data['required_by_date'], '%Y-%m-%d').date() if data['required_by_date'] else None
        if 'justification' in data:
            purchase_request.justification = data['justification']
        if 'status' in data:
            purchase_request.status = data['status']
        if 'total_estimated_cost' in data:
            purchase_request.total_estimated_cost = Decimal(str(data['total_estimated_cost']))
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': purchase_request.to_dict(include_details=True),
            'message': 'Purchase request updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>', methods=['DELETE'])
def delete_purchase_request(pr_id):
    """Delete a purchase request"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        db.session.delete(purchase_request)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Purchase request deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/vendors', methods=['GET'])
def get_request_vendors(pr_id):
    """Get all vendors for a purchase request"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        vendors = PurchaseRequestVendor.query.filter_by(
            purchase_request_id=pr_id
        ).all()
        
        vendor_data = []
        for prv in vendors:
            vendor_info = {
                'pr_vendor_id': prv.pr_vendor_id,
                'vendor_id': prv.vendor_id,
                'quote_status': prv.quote_status,
                'quoted_amount': float(prv.quoted_amount) if prv.quoted_amount else None,
                'quote_date': prv.quote_date.isoformat() if prv.quote_date else None,
                'quote_notes': prv.quote_notes
            }
            if prv.vendor:
                vendor_info['vendor_name'] = prv.vendor.vendor_name
                vendor_info['vendor_contact'] = prv.vendor.contact_name
            vendor_data.append(vendor_info)
        
        return jsonify({
            'success': True,
            'data': vendor_data,
            'count': len(vendor_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/vendors', methods=['POST'])
def add_vendor_to_request(pr_id):
    """Add a vendor to a purchase request"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        data = request.get_json()
        
        if 'vendor_id' not in data:
            return jsonify({
                'success': False,
                'error': 'vendor_id is required'
            }), 400
        
        # Check if vendor already exists for this request
        existing = PurchaseRequestVendor.query.filter_by(
            purchase_request_id=pr_id,
            vendor_id=data['vendor_id']
        ).first()
        
        if existing:
            return jsonify({
                'success': False,
                'error': 'Vendor already added to this request'
            }), 400
        
        pr_vendor = PurchaseRequestVendor(
            purchase_request_id=pr_id,
            vendor_id=data['vendor_id'],
            quote_status=data.get('quote_status', 'Pending'),
            quoted_amount=Decimal(str(data['quoted_amount'])) if data.get('quoted_amount') else None,
            quote_date=datetime.strptime(data['quote_date'], '%Y-%m-%d').date() if data.get('quote_date') else None,
            quote_notes=data.get('quote_notes')
        )
        
        db.session.add(pr_vendor)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': purchase_request.to_dict(include_details=True),
            'message': 'Vendor added successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/vendors/<int:vendor_id>', methods=['PUT'])
def update_vendor_quote(pr_id, vendor_id):
    """Update vendor quote information"""
    try:
        pr_vendor = PurchaseRequestVendor.query.filter_by(
            purchase_request_id=pr_id,
            vendor_id=vendor_id
        ).first()
        
        if not pr_vendor:
            return jsonify({
                'success': False,
                'error': 'Vendor not found for this purchase request'
            }), 404
        
        data = request.get_json()
        
        # Update quote information
        if 'quote_status' in data:
            pr_vendor.quote_status = data['quote_status']
        if 'quoted_amount' in data:
            pr_vendor.quoted_amount = Decimal(str(data['quoted_amount']))
        if 'quote_date' in data:
            pr_vendor.quote_date = datetime.strptime(data['quote_date'], '%Y-%m-%d').date() if data['quote_date'] else None
        if 'quote_notes' in data:
            pr_vendor.quote_notes = data['quote_notes']
        
        db.session.commit()
        
        purchase_request = PurchaseRequest.query.get(pr_id)
        
        return jsonify({
            'success': True,
            'data': purchase_request.to_dict(include_details=True),
            'message': 'Vendor quote updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/vendors/<int:vendor_id>', methods=['DELETE'])
def remove_vendor_from_request(pr_id, vendor_id):
    """Remove a vendor from a purchase request"""
    try:
        pr_vendor = PurchaseRequestVendor.query.filter_by(
            purchase_request_id=pr_id,
            vendor_id=vendor_id
        ).first()

        if not pr_vendor:
            return jsonify({
                'success': False,
                'error': 'Vendor not found for this purchase request'
            }), 404

        db.session.delete(pr_vendor)
        db.session.commit()

        purchase_request = PurchaseRequest.query.get(pr_id)

        return jsonify({
            'success': True,
            'data': purchase_request.to_dict(include_details=True),
            'message': 'Vendor removed successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/approve', methods=['POST'])
def approve_purchase_request(pr_id):
    """Approve a purchase request"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        data = request.get_json()
        
        if 'approved_by_id' not in data:
            return jsonify({
                'success': False,
                'error': 'approved_by_id is required'
            }), 400
        
        purchase_request.status = 'Approved'
        purchase_request.approved_by_id = data['approved_by_id']
        purchase_request.approval_date = date.today()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': purchase_request.to_dict(include_details=True),
            'message': 'Purchase request approved successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/convert-to-po', methods=['POST'])
def convert_to_purchase_order(pr_id):
    """Convert an approved purchase request to a purchase order"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        if purchase_request.status != 'Approved':
            return jsonify({
                'success': False,
                'error': 'Purchase request must be approved before conversion'
            }), 400
        
        data = request.get_json()
        
        # Get selected vendor if provided
        selected_vendor_id = data.get('selected_vendor_id')
        
        # Create purchase order
        purchase_order = PurchaseOrder(
            requestor_id=purchase_request.requestor_id,
            location_id=purchase_request.location_id,
            order_type=purchase_request.request_type,
            request_date=date.today(),
            total_cost=purchase_request.total_estimated_cost,
            status='Pending'
        )
        
        db.session.add(purchase_order)
        db.session.flush()

        # Copy materials or services from the request onto the new order
        if purchase_request.request_type == 'Material':
            for pr_material in purchase_request.materials:
                db.session.add(PurchaseOrderMaterial(
                    purchase_order_id=purchase_order.purchase_order_id,
                    material_id=pr_material.material_id,
                    quantity=pr_material.quantity,
                    unit_cost=pr_material.estimated_unit_cost or Decimal('0')
                ))
        elif purchase_request.request_type == 'Service':
            for pr_service in purchase_request.services:
                db.session.add(PurchaseOrderService(
                    purchase_order_id=purchase_order.purchase_order_id,
                    service_id=pr_service.service_id,
                    cost=pr_service.estimated_cost or Decimal('0')
                ))

        purchase_request.status = 'Converted'
        purchase_request.converted_to_po_id = purchase_order.purchase_order_id
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'purchase_request': purchase_request.to_dict(include_details=True),
                'purchase_order': purchase_order.to_dict(include_details=True)
            },
            'message': 'Purchase request converted to purchase order successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/by-user/<int:user_id>', methods=['GET'])
def get_purchase_requests_by_user(user_id):
    """Get all purchase requests created by a specific user"""
    try:
        status = request.args.get('status')
        
        query = PurchaseRequest.query.filter_by(requestor_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        purchase_requests = query.all()
        
        return jsonify({
            'success': True,
            'data': [pr.to_dict() for pr in purchase_requests],
            'count': len(purchase_requests)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/by-location/<int:location_id>', methods=['GET'])
def get_purchase_requests_by_location(location_id):
    """Get all purchase requests for a specific location"""
    try:
        status = request.args.get('status')
        
        query = PurchaseRequest.query.filter_by(location_id=location_id)
        
        if status:
            query = query.filter_by(status=status)
        
        purchase_requests = query.all()
        
        return jsonify({
            'success': True,
            'data': [pr.to_dict() for pr in purchase_requests],
            'count': len(purchase_requests)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 
# Materials endpoints for purchase requests
@purchase_requests_bp.route('/<int:pr_id>/materials', methods=['GET'])
def get_purchase_request_materials(pr_id):
    """Get all materials for a purchase request"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        # Get materials through the junction table
        materials = []
        for pr_material in purchase_request.materials:
            material_data = pr_material.material.to_dict()
            material_data['quantity'] = float(pr_material.quantity)
            material_data['estimated_unit_cost'] = float(pr_material.estimated_unit_cost) if pr_material.estimated_unit_cost else None
            materials.append(material_data)
        
        return jsonify({
            'success': True,
            'data': materials,
            'count': len(materials)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/materials', methods=['POST'])
def add_purchase_request_material(pr_id):
    """Add a material to a purchase request"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('material_id'):
            return jsonify({
                'success': False,
                'error': 'material_id is required'
            }), 400
        
        if not data.get('quantity'):
            return jsonify({
                'success': False,
                'error': 'quantity is required'
            }), 400
        
        # Check if material exists
        material = Material.query.get(data['material_id'])
        if not material:
            return jsonify({
                'success': False,
                'error': 'Material not found'
            }), 404
        
        # Check if material is already in the purchase request
        existing = PurchaseRequestMaterial.query.filter_by(
            purchase_request_id=pr_id,
            material_id=data['material_id']
        ).first()
        
        if existing:
            return jsonify({
                'success': False,
                'error': 'Material already added to this purchase request'
            }), 400
        
        # Add material to purchase request
        pr_material = PurchaseRequestMaterial(  # type: ignore
            purchase_request_id=pr_id,
            material_id=data['material_id'],
            quantity=data['quantity'],
            estimated_unit_cost=data.get('estimated_unit_cost')
        )
        db.session.add(pr_material)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Material added to purchase request successfully',
            'data': {
                'pr_material_id': pr_material.pr_material_id,
                'material_id': pr_material.material_id,
                'quantity': float(pr_material.quantity)
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/materials/<int:material_id>', methods=['DELETE'])
def remove_purchase_request_material(pr_id, material_id):
    """Remove a material from a purchase request"""
    try:
        pr_material = PurchaseRequestMaterial.query.filter_by(
            purchase_request_id=pr_id,
            material_id=material_id
        ).first()

        if not pr_material:
            return jsonify({
                'success': False,
                'error': 'Material not found on this purchase request'
            }), 404

        db.session.delete(pr_material)
        db.session.commit()

        purchase_request = PurchaseRequest.query.get(pr_id)

        return jsonify({
            'success': True,
            'data': purchase_request.to_dict(include_details=True),
            'message': 'Material removed from purchase request'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Services endpoints for purchase requests
@purchase_requests_bp.route('/<int:pr_id>/services', methods=['GET'])
def get_purchase_request_services(pr_id):
    """Get all services for a purchase request"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        # Get services through the junction table
        services = []
        for pr_service in purchase_request.services:
            service_data = pr_service.service.to_dict()
            service_data['estimated_cost'] = float(pr_service.estimated_cost) if pr_service.estimated_cost else None
            services.append(service_data)
        
        return jsonify({
            'success': True,
            'data': services,
            'count': len(services)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/services', methods=['POST'])
def add_purchase_request_service(pr_id):
    """Add a service to a purchase request"""
    try:
        purchase_request = PurchaseRequest.query.get(pr_id)
        if not purchase_request:
            return jsonify({
                'success': False,
                'error': 'Purchase request not found'
            }), 404
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('service_id'):
            return jsonify({
                'success': False,
                'error': 'service_id is required'
            }), 400
        
        # Check if service exists
        service = Service.query.get(data['service_id'])
        if not service:
            return jsonify({
                'success': False,
                'error': 'Service not found'
            }), 404
        
        # Check if service is already in the purchase request
        existing = PurchaseRequestService.query.filter_by(
            purchase_request_id=pr_id,
            service_id=data['service_id']
        ).first()
        
        if existing:
            return jsonify({
                'success': False,
                'error': 'Service already added to this purchase request'
            }), 400
        
        # Add service to purchase request
        pr_service = PurchaseRequestService(  # type: ignore
            purchase_request_id=pr_id,
            service_id=data['service_id'],
            estimated_cost=data.get('estimated_cost')
        )
        db.session.add(pr_service)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Service added to purchase request successfully',
            'data': {
                'pr_service_id': pr_service.pr_service_id,
                'service_id': pr_service.service_id,
                'estimated_cost': float(pr_service.estimated_cost) if pr_service.estimated_cost else None
            }
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_requests_bp.route('/<int:pr_id>/services/<int:service_id>', methods=['DELETE'])
def remove_purchase_request_service(pr_id, service_id):
    """Remove a service from a purchase request"""
    try:
        pr_service = PurchaseRequestService.query.filter_by(
            purchase_request_id=pr_id,
            service_id=service_id
        ).first()

        if not pr_service:
            return jsonify({
                'success': False,
                'error': 'Service not found on this purchase request'
            }), 404

        db.session.delete(pr_service)
        db.session.commit()

        purchase_request = PurchaseRequest.query.get(pr_id)

        return jsonify({
            'success': True,
            'data': purchase_request.to_dict(include_details=True),
            'message': 'Service removed from purchase request'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500