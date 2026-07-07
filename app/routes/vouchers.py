"""
Voucher routes - API endpoints for inventory voucher management
"""
from flask import Blueprint, request, jsonify
from datetime import date
from app.database import db
from app.models.voucher import Voucher
from app.models.inventory import Inventory
from app.models.user import User

vouchers_bp = Blueprint('vouchers', __name__, url_prefix='/api/vouchers')


@vouchers_bp.route('', methods=['GET'])
def get_vouchers():
    """Get all vouchers with optional filtering"""
    try:
        # Get query parameters
        status = request.args.get('status')
        user_id = request.args.get('user_id', type=int)
        inventory_id = request.args.get('inventory_id', type=int)
        
        # Build query
        query = Voucher.query
        
        # Apply filters
        if status:
            query = query.filter(Voucher.status == status)
        
        if user_id:
            query = query.filter(Voucher.user_id == user_id)
        
        if inventory_id:
            query = query.filter(Voucher.inventory_id == inventory_id)
        
        # Execute query
        vouchers = query.order_by(Voucher.issue_date.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [voucher.to_dict() for voucher in vouchers],
            'count': len(vouchers)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vouchers_bp.route('/<int:voucher_id>', methods=['GET'])
def get_voucher(voucher_id):
    """Get a specific voucher by ID"""
    try:
        voucher = Voucher.query.get(voucher_id)
        
        if not voucher:
            return jsonify({
                'success': False,
                'error': 'Voucher not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': voucher.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vouchers_bp.route('/qr/<qr_code>', methods=['GET'])
def get_voucher_by_qr(qr_code):
    """Get a voucher by QR code"""
    try:
        voucher = Voucher.query.filter_by(qr_code=qr_code).first()
        
        if not voucher:
            return jsonify({
                'success': False,
                'error': 'Voucher not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': voucher.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vouchers_bp.route('', methods=['POST'])
def create_voucher():
    """Create a new voucher"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['inventory_id', 'user_id', 'qr_code', 'issue_date', 'expiry_date']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Check if QR code already exists
        existing = Voucher.query.filter_by(qr_code=data['qr_code']).first()
        if existing:
            return jsonify({
                'success': False,
                'error': 'Voucher with this QR code already exists'
            }), 400
        
        # Verify inventory item exists
        inventory = Inventory.query.get(data['inventory_id'])
        if not inventory:
            return jsonify({
                'success': False,
                'error': 'Inventory item not found'
            }), 404
        
        # Verify user exists
        user = User.query.get(data['user_id'])
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Parse dates
        issue_date = date.fromisoformat(data['issue_date'])
        expiry_date = date.fromisoformat(data['expiry_date'])
        
        # Validate dates
        if expiry_date <= issue_date:
            return jsonify({
                'success': False,
                'error': 'Expiry date must be after issue date'
            }), 400
        
        # Create new voucher
        voucher = Voucher(
            inventory_id=data['inventory_id'],
            user_id=data['user_id'],
            qr_code=data['qr_code'],
            issue_date=issue_date,
            expiry_date=expiry_date,
            status=data.get('status', 'Active')
        )
        
        db.session.add(voucher)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': voucher.to_dict(),
            'message': 'Voucher created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vouchers_bp.route('/<int:voucher_id>', methods=['PUT'])
def update_voucher(voucher_id):
    """Update an existing voucher"""
    try:
        voucher = Voucher.query.get(voucher_id)
        
        if not voucher:
            return jsonify({
                'success': False,
                'error': 'Voucher not found'
            }), 404
        
        data = request.get_json()
        
        # Update status if provided
        if 'status' in data:
            valid_statuses = ['Active', 'Used', 'Expired', 'Cancelled']
            if data['status'] not in valid_statuses:
                return jsonify({
                    'success': False,
                    'error': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'
                }), 400
            voucher.status = data['status']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': voucher.to_dict(),
            'message': 'Voucher updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vouchers_bp.route('/<int:voucher_id>', methods=['DELETE'])
def delete_voucher(voucher_id):
    """Delete a voucher"""
    try:
        voucher = Voucher.query.get(voucher_id)
        
        if not voucher:
            return jsonify({
                'success': False,
                'error': 'Voucher not found'
            }), 404
        
        db.session.delete(voucher)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Voucher deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vouchers_bp.route('/expired', methods=['GET'])
def get_expired_vouchers():
    """Get all expired vouchers"""
    try:
        today = date.today()
        vouchers = Voucher.query.filter(Voucher.expiry_date < today).all()
        
        return jsonify({
            'success': True,
            'data': [voucher.to_dict() for voucher in vouchers],
            'count': len(vouchers)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 