"""
Service routes - API endpoints for services catalog management
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.service import Service
from app.models.vendor import Vendor

services_bp = Blueprint('services', __name__, url_prefix='/api/services')


@services_bp.route('', methods=['GET'])
def get_services():
    """Get all services with optional filtering"""
    try:
        # Get query parameters
        vendor_id = request.args.get('vendor_id', type=int)
        search = request.args.get('search')
        
        # Build query
        query = Service.query
        
        # Apply filters
        if vendor_id:
            # Filter services by vendor
            query = query.join(Service.vendors).filter(Vendor.vendor_id == vendor_id)
        
        if search:
            search_pattern = f'%{search}%'
            query = query.filter(Service.short_description.ilike(search_pattern))
        
        # Execute query
        services = query.all()
        
        return jsonify({
            'success': True,
            'data': [service.to_dict(include_vendors=True) for service in services],
            'count': len(services)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@services_bp.route('/<int:service_id>', methods=['GET'])
def get_service(service_id):
    """Get a specific service by ID"""
    try:
        service = Service.query.get(service_id)
        
        if not service:
            return jsonify({
                'success': False,
                'error': 'Service not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': service.to_dict(include_vendors=True)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@services_bp.route('', methods=['POST'])
def create_service():
    """Create a new service"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'short_description' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: short_description'
            }), 400
        
        # Create new service
        service = Service(
            short_description=data['short_description'],
            long_description=data.get('long_description')
        )
        
        # Add vendor associations if provided
        if 'vendor_ids' in data and data['vendor_ids']:
            vendors = Vendor.query.filter(Vendor.vendor_id.in_(data['vendor_ids'])).all()
            service.vendors = vendors
        
        db.session.add(service)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': service.to_dict(include_vendors=True),
            'message': 'Service created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@services_bp.route('/<int:service_id>', methods=['PUT'])
def update_service(service_id):
    """Update an existing service"""
    try:
        service = Service.query.get(service_id)
        
        if not service:
            return jsonify({
                'success': False,
                'error': 'Service not found'
            }), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'short_description' in data:
            service.short_description = data['short_description']
        
        if 'long_description' in data:
            service.long_description = data['long_description']
        
        # Update vendor associations if provided
        if 'vendor_ids' in data:
            vendors = Vendor.query.filter(Vendor.vendor_id.in_(data['vendor_ids'])).all()
            service.vendors = vendors
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': service.to_dict(include_vendors=True),
            'message': 'Service updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@services_bp.route('/<int:service_id>', methods=['DELETE'])
def delete_service(service_id):
    """Delete a service"""
    try:
        service = Service.query.get(service_id)
        
        if not service:
            return jsonify({
                'success': False,
                'error': 'Service not found'
            }), 404
        
        db.session.delete(service)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Service deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 