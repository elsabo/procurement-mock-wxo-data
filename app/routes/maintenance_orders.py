"""
Maintenance Order routes - API endpoints for maintenance work order management
"""
from flask import Blueprint, request, jsonify
from datetime import date
from app.database import db
from app.models.maintenance_order import MaintenanceOrder, MaintenanceOrderMaterial
from app.models.user import User
from app.models.location import Location
from app.models.material import Material

maintenance_orders_bp = Blueprint('maintenance_orders', __name__, url_prefix='/api/maintenance-orders')


@maintenance_orders_bp.route('', methods=['GET'])
def get_maintenance_orders():
    """Get all maintenance orders with optional filtering"""
    try:
        # Get query parameters
        status = request.args.get('status')
        location_id = request.args.get('location_id', type=int)
        requestor_id = request.args.get('requestor_id', type=int)
        assigned_to_id = request.args.get('assigned_to_id', type=int)
        
        # Build query
        query = MaintenanceOrder.query
        
        # Apply filters
        if status:
            query = query.filter(MaintenanceOrder.status == status)
        
        if location_id:
            query = query.filter(MaintenanceOrder.location_id == location_id)
        
        if requestor_id:
            query = query.filter(MaintenanceOrder.requestor_id == requestor_id)
        
        if assigned_to_id:
            query = query.filter(MaintenanceOrder.assigned_to_id == assigned_to_id)
        
        # Execute query
        orders = query.order_by(MaintenanceOrder.request_date.desc()).all()
        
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


@maintenance_orders_bp.route('/<int:order_id>', methods=['GET'])
def get_maintenance_order(order_id):
    """Get a specific maintenance order by ID"""
    try:
        order = MaintenanceOrder.query.get(order_id)
        
        if not order:
            return jsonify({
                'success': False,
                'error': 'Maintenance order not found'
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


@maintenance_orders_bp.route('', methods=['POST'])
def create_maintenance_order():
    """Create a new maintenance order"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['order_name', 'short_description', 'equipment_name', 
                          'requestor_id', 'location_id', 'request_date']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Verify requestor exists
        requestor = User.query.get(data['requestor_id'])
        if not requestor:
            return jsonify({
                'success': False,
                'error': 'Requestor not found'
            }), 404
        
        # Verify assigned_to exists if provided
        if 'assigned_to_id' in data and data['assigned_to_id']:
            assigned_to = User.query.get(data['assigned_to_id'])
            if not assigned_to:
                return jsonify({
                    'success': False,
                    'error': 'Assigned user not found'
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
        execution_date = None
        if 'execution_date' in data and data['execution_date']:
            execution_date = date.fromisoformat(data['execution_date'])
        
        # Create new maintenance order
        order = MaintenanceOrder(
            order_name=data['order_name'],
            short_description=data['short_description'],
            long_description=data.get('long_description'),
            equipment_name=data['equipment_name'],
            requestor_id=data['requestor_id'],
            assigned_to_id=data.get('assigned_to_id'),
            location_id=data['location_id'],
            request_date=request_date,
            execution_date=execution_date,
            status=data.get('status', 'Pending')
        )
        
        db.session.add(order)
        db.session.flush()  # Get the order ID
        
        # Add materials if provided
        if 'materials' in data and data['materials']:
            for mat_data in data['materials']:
                if 'material_id' not in mat_data or 'quantity_used' not in mat_data:
                    continue
                
                material = Material.query.get(mat_data['material_id'])
                if not material:
                    continue
                
                mo_material = MaintenanceOrderMaterial(
                    maintenance_order_id=order.maintenance_order_id,
                    material_id=mat_data['material_id'],
                    quantity_used=mat_data['quantity_used']
                )
                db.session.add(mo_material)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Maintenance order created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@maintenance_orders_bp.route('/<int:order_id>', methods=['PUT'])
def update_maintenance_order(order_id):
    """Update an existing maintenance order"""
    try:
        order = MaintenanceOrder.query.get(order_id)
        
        if not order:
            return jsonify({
                'success': False,
                'error': 'Maintenance order not found'
            }), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'order_name' in data:
            order.order_name = data['order_name']
        
        if 'short_description' in data:
            order.short_description = data['short_description']
        
        if 'long_description' in data:
            order.long_description = data['long_description']
        
        if 'equipment_name' in data:
            order.equipment_name = data['equipment_name']
        
        if 'assigned_to_id' in data:
            if data['assigned_to_id']:
                assigned_to = User.query.get(data['assigned_to_id'])
                if not assigned_to:
                    return jsonify({
                        'success': False,
                        'error': 'Assigned user not found'
                    }), 404
            order.assigned_to_id = data['assigned_to_id']
        
        if 'execution_date' in data:
            if data['execution_date']:
                order.execution_date = date.fromisoformat(data['execution_date'])
            else:
                order.execution_date = None
        
        if 'status' in data:
            order.status = data['status']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Maintenance order updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@maintenance_orders_bp.route('/<int:order_id>', methods=['DELETE'])
def delete_maintenance_order(order_id):
    """Delete a maintenance order"""
    try:
        order = MaintenanceOrder.query.get(order_id)
        
        if not order:
            return jsonify({
                'success': False,
                'error': 'Maintenance order not found'
            }), 404
        
        db.session.delete(order)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Maintenance order deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@maintenance_orders_bp.route('/<int:order_id>/materials', methods=['POST'])
def add_maintenance_order_material(order_id):
    """Attach a material to a maintenance order"""
    try:
        order = MaintenanceOrder.query.get(order_id)
        if not order:
            return jsonify({
                'success': False,
                'error': 'Maintenance order not found'
            }), 404

        data = request.get_json()
        if not data or 'material_id' not in data or 'quantity_used' not in data:
            return jsonify({
                'success': False,
                'error': 'material_id and quantity_used are required'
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
                'error': 'Material already attached to this maintenance order'
            }), 400

        mo_material = MaintenanceOrderMaterial(
            maintenance_order_id=order_id,
            material_id=data['material_id'],
            quantity_used=data['quantity_used']
        )
        db.session.add(mo_material)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Material added to maintenance order'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@maintenance_orders_bp.route('/<int:order_id>/materials/<int:material_id>', methods=['DELETE'])
def remove_maintenance_order_material(order_id, material_id):
    """Detach a material from a maintenance order"""
    try:
        mo_material = MaintenanceOrderMaterial.query.filter_by(
            maintenance_order_id=order_id, material_id=material_id
        ).first()

        if not mo_material:
            return jsonify({
                'success': False,
                'error': 'Material is not attached to this maintenance order'
            }), 404

        db.session.delete(mo_material)
        db.session.commit()

        order = MaintenanceOrder.query.get(order_id)
        return jsonify({
            'success': True,
            'data': order.to_dict(),
            'message': 'Material removed from maintenance order'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@maintenance_orders_bp.route('/status/<status>', methods=['GET'])
def get_orders_by_status(status):
    """Get all maintenance orders with a specific status"""
    try:
        valid_statuses = ['Pending', 'In Progress', 'Completed', 'Cancelled']
        
        if status not in valid_statuses:
            return jsonify({
                'success': False,
                'error': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'
            }), 400
        
        orders = MaintenanceOrder.query.filter_by(status=status).order_by(
            MaintenanceOrder.request_date.desc()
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