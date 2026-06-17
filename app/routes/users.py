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
        
        # Build query
        query = User.query
        
        # Apply filters
        if role:
            query = query.filter(User.role == role)
        
        if location_id:
            query = query.filter(User.location_id == location_id)
        
        if manager_id:
            query = query.filter(User.manager_id == manager_id)
        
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


# Made with Bob