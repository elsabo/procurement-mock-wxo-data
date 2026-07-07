"""
Purchase Order routes - API endpoints for purchase order management
"""
from flask import Blueprint, request, jsonify
from datetime import date
from decimal import Decimal
from app.database import db
from app.models.purchase_order import PurchaseOrder, PurchaseOrderMaterial, PurchaseOrderService
from app.models.user import User
from app.models.location import Location
from app.models.material import Material
from app.models.service import Service

purchase_orders_bp = Blueprint('purchase_orders', __name__, url_prefix='/api/purchase-orders')


@purchase_orders_bp.route('', methods=['GET'])
def get_purchase_orders():
    """Get all purchase orders with optional filtering"""
    try:
        # Get query parameters
        status = request.args.get('status')
        order_type = request.args.get('order_type')
        location_id = request.args.get('location_id', type=int)
        requestor_id = request.args.get('requestor_id', type=int)
        
        # Build query
        query = PurchaseOrder.query
        
        # Apply filters
        if status:
            query = query.filter(PurchaseOrder.status == status)
        
        if order_type:
            query = query.filter(PurchaseOrder.order_type == order_type)
        
        if location_id:
            query = query.filter(PurchaseOrder.location_id == location_id)
        
        if requestor_id:
            query = query.filter(PurchaseOrder.requestor_id == requestor_id)
        
        # Execute query
        orders = query.order_by(PurchaseOrder.request_date.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [order.to_dict() for order in orders],
            'count': len(orders)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_orders_bp.route('/<int:order_id>', methods=['GET'])
def get_purchase_order(order_id):
    """Get a specific purchase order by ID"""
    try:
        order = PurchaseOrder.query.get(order_id)
        
        if not order:
            return jsonify({
                'success': False,
                'error': 'Purchase order not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': order.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_orders_bp.route('', methods=['POST'])
def create_purchase_order():
    """Create a new purchase order"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['requestor_id', 'location_id', 'order_type', 
                          'request_date', 'total_cost']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Validate order_type
        if data['order_type'] not in ['Material', 'Service']:
            return jsonify({
                'success': False,
                'error': 'order_type must be either "Material" or "Service"'
            }), 400
        
        # Verify requestor exists
        requestor = User.query.get(data['requestor_id'])
        if not requestor:
            return jsonify({
                'success': False,
                'error': 'Requestor not found'
            }), 404
        
        # Verify location exists
        location = Location.query.get(data['location_id'])
        if not location:
            return jsonify({
                'success': False,
                'error': 'Location not found'
            }), 404
        
        # Parse dates
        request_date = date.fromisoformat(data['request_date'])
        fulfillment_date = None
        if 'fulfillment_date' in data and data['fulfillment_date']:
            fulfillment_date = date.fromisoformat(data['fulfillment_date'])
        
        # Create new purchase order
        order = PurchaseOrder(
            requestor_id=data['requestor_id'],
            location_id=data['location_id'],
            order_type=data['order_type'],
            request_date=request_date,
            fulfillment_date=fulfillment_date,
            total_cost=Decimal(str(data['total_cost'])),
            status=data.get('status', 'Pending')
        )
        
        db.session.add(order)
        db.session.flush()  # Get the order ID
        
        # Add materials if order_type is Material
        if data['order_type'] == 'Material' and 'materials' in data:
            for mat_data in data['materials']:
                if 'material_id' not in mat_data or 'quantity' not in mat_data or 'unit_cost' not in mat_data:
                    continue
                
                material = Material.query.get(mat_data['material_id'])
                if not material:
                    continue
                
                po_material = PurchaseOrderMaterial(
                    purchase_order_id=order.purchase_order_id,
                    material_id=mat_data['material_id'],
                    quantity=Decimal(str(mat_data['quantity'])),
                    unit_cost=Decimal(str(mat_data['unit_cost']))
                )
                db.session.add(po_material)
        
        # Add services if order_type is Service
        if data['order_type'] == 'Service' and 'services' in data:
            for svc_data in data['services']:
                if 'service_id' not in svc_data or 'cost' not in svc_data:
                    continue
                
                service = Service.query.get(svc_data['service_id'])
                if not service:
                    continue
                
                po_service = PurchaseOrderService(
                    purchase_order_id=order.purchase_order_id,
                    service_id=svc_data['service_id'],
                    cost=Decimal(str(svc_data['cost']))
                )
                db.session.add(po_service)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Purchase order created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_orders_bp.route('/<int:order_id>', methods=['PUT'])
def update_purchase_order(order_id):
    """Update an existing purchase order"""
    try:
        order = PurchaseOrder.query.get(order_id)
        
        if not order:
            return jsonify({
                'success': False,
                'error': 'Purchase order not found'
            }), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'fulfillment_date' in data:
            if data['fulfillment_date']:
                order.fulfillment_date = date.fromisoformat(data['fulfillment_date'])
            else:
                order.fulfillment_date = None
        
        if 'total_cost' in data:
            order.total_cost = Decimal(str(data['total_cost']))
        
        if 'status' in data:
            order.status = data['status']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Purchase order updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_orders_bp.route('/<int:order_id>', methods=['DELETE'])
def delete_purchase_order(order_id):
    """Delete a purchase order"""
    try:
        order = PurchaseOrder.query.get(order_id)
        
        if not order:
            return jsonify({
                'success': False,
                'error': 'Purchase order not found'
            }), 404
        
        db.session.delete(order)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Purchase order deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_orders_bp.route('/<int:order_id>/materials', methods=['POST'])
def add_purchase_order_material(order_id):
    """Attach a material line item to a purchase order"""
    try:
        order = PurchaseOrder.query.get(order_id)
        if not order:
            return jsonify({
                'success': False,
                'error': 'Purchase order not found'
            }), 404

        data = request.get_json()
        if not data or 'material_id' not in data or 'quantity' not in data or 'unit_cost' not in data:
            return jsonify({
                'success': False,
                'error': 'material_id, quantity and unit_cost are required'
            }), 400

        material = Material.query.get(data['material_id'])
        if not material:
            return jsonify({
                'success': False,
                'error': 'Material not found'
            }), 404

        existing_ids = [m.material_id for m in order.materials]
        if data['material_id'] in existing_ids:
            return jsonify({
                'success': False,
                'error': 'Material already attached to this purchase order'
            }), 400

        po_material = PurchaseOrderMaterial(
            purchase_order_id=order_id,
            material_id=data['material_id'],
            quantity=Decimal(str(data['quantity'])),
            unit_cost=Decimal(str(data['unit_cost']))
        )
        db.session.add(po_material)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Material added to purchase order'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_orders_bp.route('/<int:order_id>/materials/<int:material_id>', methods=['DELETE'])
def remove_purchase_order_material(order_id, material_id):
    """Detach a material line item from a purchase order"""
    try:
        po_material = PurchaseOrderMaterial.query.filter_by(
            purchase_order_id=order_id, material_id=material_id
        ).first()

        if not po_material:
            return jsonify({
                'success': False,
                'error': 'Material is not attached to this purchase order'
            }), 404

        db.session.delete(po_material)
        db.session.commit()

        order = PurchaseOrder.query.get(order_id)
        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Material removed from purchase order'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_orders_bp.route('/<int:order_id>/services', methods=['POST'])
def add_purchase_order_service(order_id):
    """Attach a service line item to a purchase order"""
    try:
        order = PurchaseOrder.query.get(order_id)
        if not order:
            return jsonify({
                'success': False,
                'error': 'Purchase order not found'
            }), 404

        data = request.get_json()
        if not data or 'service_id' not in data or 'cost' not in data:
            return jsonify({
                'success': False,
                'error': 'service_id and cost are required'
            }), 400

        service = Service.query.get(data['service_id'])
        if not service:
            return jsonify({
                'success': False,
                'error': 'Service not found'
            }), 404

        existing_ids = [s.service_id for s in order.services]
        if data['service_id'] in existing_ids:
            return jsonify({
                'success': False,
                'error': 'Service already attached to this purchase order'
            }), 400

        po_service = PurchaseOrderService(
            purchase_order_id=order_id,
            service_id=data['service_id'],
            cost=Decimal(str(data['cost']))
        )
        db.session.add(po_service)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Service added to purchase order'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_orders_bp.route('/<int:order_id>/services/<int:service_id>', methods=['DELETE'])
def remove_purchase_order_service(order_id, service_id):
    """Detach a service line item from a purchase order"""
    try:
        po_service = PurchaseOrderService.query.filter_by(
            purchase_order_id=order_id, service_id=service_id
        ).first()

        if not po_service:
            return jsonify({
                'success': False,
                'error': 'Service is not attached to this purchase order'
            }), 404

        db.session.delete(po_service)
        db.session.commit()

        order = PurchaseOrder.query.get(order_id)
        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Service removed from purchase order'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@purchase_orders_bp.route('/status/<status>', methods=['GET'])
def get_orders_by_status(status):
    """Get all purchase orders with a specific status"""
    try:
        valid_statuses = ['Pending', 'Approved', 'Fulfilled', 'Cancelled']
        
        if status not in valid_statuses:
            return jsonify({
                'success': False,
                'error': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'
            }), 400
        
        orders = PurchaseOrder.query.filter_by(status=status).order_by(
            PurchaseOrder.request_date.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'data': [order.to_dict() for order in orders],
            'count': len(orders)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 