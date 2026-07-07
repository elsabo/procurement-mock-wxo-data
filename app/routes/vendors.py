"""
Vendor routes - API endpoints for vendor management
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.vendor import Vendor
from app.models.location import Location

vendors_bp = Blueprint('vendors', __name__, url_prefix='/api/vendors')


@vendors_bp.route('', methods=['GET'])
def get_vendors():
    """Get all vendors with optional filtering"""
    try:
        # Get query parameters
        location_id = request.args.get('location_id', type=int)
        search = request.args.get('search')
        
        # Build query
        query = Vendor.query
        
        # Apply filters
        if location_id:
            # Filter vendors by location
            query = query.join(Vendor.locations).filter(Location.location_id == location_id)
        
        if search:
            search_pattern = f'%{search}%'
            query = query.filter(Vendor.vendor_name.ilike(search_pattern))
        
        # Execute query
        vendors = query.all()
        
        return jsonify({
            'success': True,
            'data': [vendor.to_dict(include_locations=True) for vendor in vendors],
            'count': len(vendors)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vendors_bp.route('/<int:vendor_id>', methods=['GET'])
def get_vendor(vendor_id):
    """Get a specific vendor by ID"""
    try:
        vendor = Vendor.query.get(vendor_id)
        
        if not vendor:
            return jsonify({
                'success': False,
                'error': 'Vendor not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': vendor.to_dict(include_locations=True)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vendors_bp.route('', methods=['POST'])
def create_vendor():
    """Create a new vendor"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'vendor_name' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: vendor_name'
            }), 400
        
        # Create new vendor
        vendor = Vendor(
            vendor_name=data['vendor_name'],
            contact_name=data.get('contact_name'),
            contact_email=data.get('contact_email'),
            contact_phone=data.get('contact_phone'),
            address=data.get('address')
        )
        
        # Add location associations if provided
        if 'location_ids' in data and data['location_ids']:
            locations = Location.query.filter(Location.location_id.in_(data['location_ids'])).all()
            vendor.locations = locations
        
        db.session.add(vendor)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': vendor.to_dict(include_locations=True),
            'message': 'Vendor created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vendors_bp.route('/<int:vendor_id>', methods=['PUT'])
def update_vendor(vendor_id):
    """Update an existing vendor"""
    try:
        vendor = Vendor.query.get(vendor_id)
        
        if not vendor:
            return jsonify({
                'success': False,
                'error': 'Vendor not found'
            }), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'vendor_name' in data:
            vendor.vendor_name = data['vendor_name']
        
        if 'contact_name' in data:
            vendor.contact_name = data['contact_name']
        
        if 'contact_email' in data:
            vendor.contact_email = data['contact_email']
        
        if 'contact_phone' in data:
            vendor.contact_phone = data['contact_phone']
        
        if 'address' in data:
            vendor.address = data['address']
        
        # Update location associations if provided
        if 'location_ids' in data:
            locations = Location.query.filter(Location.location_id.in_(data['location_ids'])).all()
            vendor.locations = locations
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': vendor.to_dict(include_locations=True),
            'message': 'Vendor updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@vendors_bp.route('/<int:vendor_id>', methods=['DELETE'])
def delete_vendor(vendor_id):
    """Delete a vendor"""
    try:
        vendor = Vendor.query.get(vendor_id)
        
        if not vendor:
            return jsonify({
                'success': False,
                'error': 'Vendor not found'
            }), 404
        
        db.session.delete(vendor)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Vendor deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 