"""
Inventory routes - API endpoints for inventory management
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.inventory import Inventory
from app.models.material import Material
from app.models.location import Location

inventory_bp = Blueprint('inventory', __name__, url_prefix='/api/inventory')


@inventory_bp.route('', methods=['GET'])
def get_inventory():
    """Get all inventory items with optional filtering"""
    try:
        # Get query parameters
        location_id = request.args.get('location_id', type=int)
        material_id = request.args.get('material_id', type=int)
        low_stock = request.args.get('low_stock', type=bool)
        
        # Build query
        query = Inventory.query
        
        # Apply filters
        if location_id:
            query = query.filter(Inventory.location_id == location_id)
        
        if material_id:
            query = query.filter(Inventory.material_id == material_id)
        
        if low_stock:
            # Filter items where quantity is at or below reorder point
            query = query.filter(Inventory.quantity <= Inventory.reorder_point)
        
        # Execute query
        inventory_items = query.all()
        
        return jsonify({
            'success': True,
            'data': [item.to_dict() for item in inventory_items],
            'count': len(inventory_items)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@inventory_bp.route('/<int:inventory_id>', methods=['GET'])
def get_inventory_item(inventory_id):
    """Get a specific inventory item by ID"""
    try:
        item = Inventory.query.get(inventory_id)
        
        if not item:
            return jsonify({
                'success': False,
                'error': 'Inventory item not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': item.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@inventory_bp.route('', methods=['POST'])
def create_inventory_item():
    """Create a new inventory item"""
    try:
        data = request.get_json()
        
        # Validate required fields - accept both naming conventions
        if 'material_id' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: material_id'
            }), 400
        
        if 'location_id' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: location_id'
            }), 400
        
        # Accept both 'quantity' and 'quantity_on_hand'
        if 'quantity' not in data and 'quantity_on_hand' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: quantity or quantity_on_hand'
            }), 400
        
        # Accept both 'reorder_point' and 'reorder_level'
        if 'reorder_point' not in data and 'reorder_level' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: reorder_point or reorder_level'
            }), 400
        
        # Normalize field names
        quantity = data.get('quantity') or data.get('quantity_on_hand')
        reorder_point = data.get('reorder_point') or data.get('reorder_level')
        
        # Check if inventory item already exists for this material-location combination
        existing = Inventory.query.filter_by(
            material_id=data['material_id'],
            location_id=data['location_id']
        ).first()
        
        if existing:
            return jsonify({
                'success': False,
                'error': 'Inventory item already exists for this material-location combination'
            }), 400
        
        # Verify material exists
        material = Material.query.get(data['material_id'])
        if not material:
            return jsonify({
                'success': False,
                'error': 'Material not found'
            }), 404
        
        # Verify location exists
        location = Location.query.get(data['location_id'])
        if not location:
            return jsonify({
                'success': False,
                'error': 'Location not found'
            }), 404
        
        # Create new inventory item
        item = Inventory(  # type: ignore
            material_id=data['material_id'],
            location_id=data['location_id'],
            quantity=quantity,
            reorder_point=reorder_point
        )
        
        db.session.add(item)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': item.to_dict(),
            'message': 'Inventory item created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@inventory_bp.route('/<int:inventory_id>', methods=['PUT'])
def update_inventory_item(inventory_id):
    """Update an existing inventory item"""
    try:
        item = Inventory.query.get(inventory_id)
        
        if not item:
            return jsonify({
                'success': False,
                'error': 'Inventory item not found'
            }), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'quantity' in data:
            item.quantity = data['quantity']
        
        if 'reorder_point' in data:
            item.reorder_point = data['reorder_point']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': item.to_dict(),
            'message': 'Inventory item updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@inventory_bp.route('/<int:inventory_id>', methods=['DELETE'])
def delete_inventory_item(inventory_id):
    """Delete an inventory item"""
    try:
        item = Inventory.query.get(inventory_id)
        
        if not item:
            return jsonify({
                'success': False,
                'error': 'Inventory item not found'
            }), 404
        
        db.session.delete(item)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Inventory item deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@inventory_bp.route('/low-stock', methods=['GET'])
def get_low_stock_items():
    """Get all inventory items that are at or below reorder point"""
    try:
        location_id = request.args.get('location_id', type=int)
        
        query = Inventory.query.filter(Inventory.quantity <= Inventory.reorder_point)
        
        if location_id:
            query = query.filter(Inventory.location_id == location_id)
        
        items = query.all()
        
        return jsonify({
            'success': True,
            'data': [item.to_dict() for item in items],
            'count': len(items)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 