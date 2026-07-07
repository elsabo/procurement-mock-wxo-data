"""
User routes - API endpoints for user management
"""
from flask import Blueprint, request, jsonify
from sqlalchemy import or_
from app.database import db
from app.models.user import User
from app.models.location import Location

users_bp = Blueprint('users', __name__, url_prefix='/api/users')


@users_bp.route('', methods=['GET'])
def get_users():
    """Get all users with optional filtering"""
    try:
        # Get query parameters
        role = request.args.get('role')
        location_id = request.args.get('location_id', type=int)
        manager_id = request.args.get('manager_id', type=int)
        search = request.args.get('search')
        email = request.args.get('email')
        
        # Build query
        query = User.query
        
        # Apply filters
        if role:
            query = query.filter(User.role == role)
        
        if location_id:
            query = query.filter(User.location_id == location_id)
        
        if manager_id:
            query = query.filter(User.manager_id == manager_id)
        
        if email:
            query = query.filter(User.email == email)
        
        if search:
            search_pattern = f'%{search}%'
            query = query.filter(
                or_(
                    User.name.ilike(search_pattern),
                    User.email.ilike(search_pattern)
                )
            )
        
        # Execute query
        users = query.all()
        
        return jsonify({
            'success': True,
            'data': [user.to_dict() for user in users],
            'count': len(users)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@users_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user by ID"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@users_bp.route('', methods=['POST'])
def create_user():
    """Create a new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'role', 'location_id']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Verify location exists
        location = Location.query.get(data['location_id'])
        if not location:
            return jsonify({
                'success': False,
                'error': 'Location not found'
            }), 404
        
        # Verify manager exists if provided
        if 'manager_id' in data and data['manager_id']:
            manager = User.query.get(data['manager_id'])
            if not manager:
                return jsonify({
                    'success': False,
                    'error': 'Manager not found'
                }), 404
        
        # Create new user
        user = User(
            name=data['name'],
            email=data.get('email'),
            role=data['role'],
            manager_id=data.get('manager_id'),
            location_id=data['location_id']
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': user.to_dict(),
            'message': 'User created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@users_bp.route('/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update an existing user"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'name' in data:
            user.name = data['name']
        
        if 'email' in data:
            user.email = data['email']
        
        if 'role' in data:
            user.role = data['role']
        
        if 'manager_id' in data:
            if data['manager_id']:
                manager = User.query.get(data['manager_id'])
                if not manager:
                    return jsonify({
                        'success': False,
                        'error': 'Manager not found'
                    }), 404
            user.manager_id = data['manager_id']
        
        if 'location_id' in data:
            location = Location.query.get(data['location_id'])
            if not location:
                return jsonify({
                    'success': False,
                    'error': 'Location not found'
                }), 404
            user.location_id = data['location_id']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': user.to_dict(),
            'message': 'User updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@users_bp.route('/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Check if user has subordinates
        subordinates = User.query.filter_by(manager_id=user_id).count()
        if subordinates > 0:
            return jsonify({
                'success': False,
                'error': f'Cannot delete user with {subordinates} subordinates. Reassign them first.'
            }), 400
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@users_bp.route('/<int:user_id>/subordinates', methods=['GET'])
def get_user_subordinates(user_id):
    """Get all subordinates of a user"""
    try:
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        subordinates = User.query.filter_by(manager_id=user_id).all()
        
        return jsonify({
            'success': True,
            'data': [sub.to_dict() for sub in subordinates],
            'count': len(subordinates)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 


# ============================================================================
# USER-SPECIFIC ENDPOINTS - Get related entities for a specific user
# ============================================================================
@users_bp.route('/<int:user_id>/maintenance-orders', methods=['GET'])
def get_user_maintenance_orders(user_id):
    """Get all maintenance orders for a specific user (both requested and assigned)"""
    try:
        from app.models.maintenance_order import MaintenanceOrder
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Get query parameters
        status = request.args.get('status')
        role = request.args.get('role')  # 'requestor' or 'assigned'
        limit = request.args.get('limit', type=int, default=100)
        offset = request.args.get('offset', type=int, default=0)
        
        # Build query based on role
        if role == 'requestor':
            query = MaintenanceOrder.query.filter_by(requestor_id=user_id)
        elif role == 'assigned':
            query = MaintenanceOrder.query.filter_by(assigned_to_id=user_id)
        else:
            # Get both requested and assigned
            query = MaintenanceOrder.query.filter(
                or_(
                    MaintenanceOrder.requestor_id == user_id,
                    MaintenanceOrder.assigned_to_id == user_id
                )
            )
        
        if status:
            query = query.filter_by(status=status)
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        maintenance_orders = query.all()
        
        return jsonify({
            'success': True,
            'data': [mo.to_dict() for mo in maintenance_orders],
            'count': len(maintenance_orders)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500



@users_bp.route('/<int:user_id>/maintenance-orders/requested', methods=['GET'])
def get_user_requested_maintenance_orders(user_id):
    """Get all maintenance orders requested by a specific user"""
    try:
        from app.models.maintenance_order import MaintenanceOrder
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Get query parameters
        status = request.args.get('status')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = request.args.get('limit', type=int, default=100)
        offset = request.args.get('offset', type=int, default=0)
        
        # Build query
        query = MaintenanceOrder.query.filter_by(requestor_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if start_date:
            query = query.filter(MaintenanceOrder.request_date >= start_date)
        
        if end_date:
            query = query.filter(MaintenanceOrder.request_date <= end_date)
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        maintenance_orders = query.all()
        
        return jsonify({
            'success': True,
            'data': [mo.to_dict() for mo in maintenance_orders],
            'count': len(maintenance_orders)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@users_bp.route('/<int:user_id>/maintenance-orders/assigned', methods=['GET'])
def get_user_assigned_maintenance_orders(user_id):
    """Get all maintenance orders assigned to a specific user"""
    try:
        from app.models.maintenance_order import MaintenanceOrder
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Get query parameters
        status = request.args.get('status')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = request.args.get('limit', type=int, default=100)
        offset = request.args.get('offset', type=int, default=0)
        
        # Build query
        query = MaintenanceOrder.query.filter_by(assigned_to_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if start_date:
            query = query.filter(MaintenanceOrder.request_date >= start_date)
        
        if end_date:
            query = query.filter(MaintenanceOrder.request_date <= end_date)
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        maintenance_orders = query.all()
        
        return jsonify({
            'success': True,
            'data': [mo.to_dict() for mo in maintenance_orders],
            'count': len(maintenance_orders)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@users_bp.route('/<int:user_id>/purchase-orders', methods=['GET'])
def get_user_purchase_orders(user_id):
    """Get all purchase orders created by a specific user"""
    try:
        from app.models.purchase_order import PurchaseOrder
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Get query parameters
        status = request.args.get('status')
        order_type = request.args.get('order_type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = request.args.get('limit', type=int, default=100)
        offset = request.args.get('offset', type=int, default=0)
        
        # Build query
        query = PurchaseOrder.query.filter_by(requestor_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if order_type:
            query = query.filter_by(order_type=order_type)
        
        if start_date:
            query = query.filter(PurchaseOrder.request_date >= start_date)
        
        if end_date:
            query = query.filter(PurchaseOrder.request_date <= end_date)
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        purchase_orders = query.all()
        
        return jsonify({
            'success': True,
            'data': [po.to_dict() for po in purchase_orders],
            'count': len(purchase_orders)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@users_bp.route('/<int:user_id>/vouchers', methods=['GET'])
def get_user_vouchers(user_id):
    """Get all vouchers created by a specific user"""
    try:
        from app.models.voucher import Voucher
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Get query parameters
        status = request.args.get('status')
        voucher_type = request.args.get('voucher_type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = request.args.get('limit', type=int, default=100)
        offset = request.args.get('offset', type=int, default=0)
        
        # Build query
        query = Voucher.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if voucher_type:
            query = query.filter_by(voucher_type=voucher_type)
        
        if start_date:
            query = query.filter(Voucher.voucher_date >= start_date)
        
        if end_date:
            query = query.filter(Voucher.voucher_date <= end_date)
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
        vouchers = query.all()
        
        return jsonify({
            'success': True,
            'data': [v.to_dict() for v in vouchers],
            'count': len(vouchers)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@users_bp.route('/<int:user_id>/purchase-requests', methods=['GET'])
def get_user_purchase_requests(user_id):
    """Get all purchase requests created by a specific user"""
    try:
        from app.models.purchase_request import PurchaseRequest
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Get query parameters
        status = request.args.get('status')
        request_type = request.args.get('request_type')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = request.args.get('limit', type=int, default=100)
        offset = request.args.get('offset', type=int, default=0)
        
        # Build query
        query = PurchaseRequest.query.filter_by(requestor_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if request_type:
            query = query.filter_by(request_type=request_type)
        
        if start_date:
            query = query.filter(PurchaseRequest.request_date >= start_date)
        
        if end_date:
            query = query.filter(PurchaseRequest.request_date <= end_date)
        
        # Apply pagination
        query = query.limit(limit).offset(offset)
        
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


@users_bp.route('/<int:user_id>/activity', methods=['GET'])
def get_user_activity(user_id):
    """Get aggregated activity summary for a specific user"""
    try:
        from app.models.maintenance_order import MaintenanceOrder
        from app.models.purchase_order import PurchaseOrder
        from app.models.purchase_request import PurchaseRequest
        from app.models.voucher import Voucher
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Get counts for different activities
        maintenance_orders_requested = MaintenanceOrder.query.filter_by(requestor_id=user_id).count()
        maintenance_orders_assigned = MaintenanceOrder.query.filter_by(assigned_to_id=user_id).count()
        purchase_orders = PurchaseOrder.query.filter_by(requestor_id=user_id).count()
        purchase_requests = PurchaseRequest.query.filter_by(requestor_id=user_id).count()
        vouchers = Voucher.query.filter_by(user_id=user_id).count()
        
        # Get recent activity (last 10 items)
        recent_maintenance_orders = MaintenanceOrder.query.filter(
            or_(
                MaintenanceOrder.requestor_id == user_id,
                MaintenanceOrder.assigned_to_id == user_id
            )
        ).order_by(MaintenanceOrder.created_at.desc()).limit(5).all()
        
        recent_purchase_orders = PurchaseOrder.query.filter_by(
            requestor_id=user_id
        ).order_by(PurchaseOrder.created_at.desc()).limit(5).all()
        
        return jsonify({
            'success': True,
            'data': {
                'user': user.to_dict(),
                'summary': {
                    'maintenance_orders_requested': maintenance_orders_requested,
                    'maintenance_orders_assigned': maintenance_orders_assigned,
                    'purchase_orders': purchase_orders,
                    'purchase_requests': purchase_requests,
                    'vouchers': vouchers,
                    'total_activities': (
                        maintenance_orders_requested + 
                        maintenance_orders_assigned + 
                        purchase_orders + 
                        purchase_requests + 
                        vouchers
                    )
                },
                'recent_activity': {
                    'maintenance_orders': [mo.to_dict() for mo in recent_maintenance_orders],
                    'purchase_orders': [po.to_dict() for po in recent_purchase_orders]
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 