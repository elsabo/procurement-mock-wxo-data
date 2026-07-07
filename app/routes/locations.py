"""
Location routes - API endpoints for location management
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.location import Location
from sqlalchemy.exc import SQLAlchemyError

locations_bp = Blueprint('locations', __name__, url_prefix='/api/locations')


@locations_bp.route('', methods=['GET'])
def get_locations():
    """Get all locations with optional filtering"""
    try:
        # Get query parameters
        location_type = request.args.get('location_type')
        city = request.args.get('city')
        state = request.args.get('state')
        
        # Build query
        query = Location.query
        
        if location_type:
            query = query.filter(Location.location_type == location_type)
        if city:
            query = query.filter(Location.city.ilike(f'%{city}%'))
        if state:
            query = query.filter(Location.state.ilike(f'%{state}%'))
        
        locations = query.all()
        
        return jsonify({
            'success': True,
            'data': [location.to_dict() for location in locations],
            'count': len(locations)
        }), 200
        
    except SQLAlchemyError as e:
        return jsonify({
            'success': False,
            'error': f'Database error: {str(e)}'
        }), 500


@locations_bp.route('/<int:location_id>', methods=['GET'])
def get_location(location_id):
    """Get a specific location by ID"""
    try:
        location = Location.query.get(location_id)
        
        if not location:
            return jsonify({
                'success': False,
                'error': 'Location not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': location.to_dict()
        }), 200
        
    except SQLAlchemyError as e:
        return jsonify({
            'success': False,
            'error': f'Database error: {str(e)}'
        }), 500


@locations_bp.route('', methods=['POST'])
def create_location():
    """Create a new location"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'address', 'location_type']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Validate location_type
        if data['location_type'] not in ['Office', 'Plant']:
            return jsonify({
                'success': False,
                'error': 'location_type must be either "Office" or "Plant"'
            }), 400
        
        # Create new location
        location = Location(
            name=data['name'],
            address=data['address'],
            city=data.get('city'),
            state=data.get('state'),
            country=data.get('country', 'Mexico'),
            postal_code=data.get('postal_code'),
            location_type=data['location_type']
        )
        
        db.session.add(location)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': location.to_dict(),
            'message': 'Location created successfully'
        }), 201
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Database error: {str(e)}'
        }), 500


@locations_bp.route('/<int:location_id>', methods=['PUT'])
def update_location(location_id):
    """Update an existing location"""
    try:
        location = Location.query.get(location_id)
        
        if not location:
            return jsonify({
                'success': False,
                'error': 'Location not found'
            }), 404
        
        data = request.get_json()
        
        # Validate location_type if provided
        if 'location_type' in data and data['location_type'] not in ['Office', 'Plant']:
            return jsonify({
                'success': False,
                'error': 'location_type must be either "Office" or "Plant"'
            }), 400
        
        # Update fields
        if 'name' in data:
            location.name = data['name']
        if 'address' in data:
            location.address = data['address']
        if 'city' in data:
            location.city = data['city']
        if 'state' in data:
            location.state = data['state']
        if 'country' in data:
            location.country = data['country']
        if 'postal_code' in data:
            location.postal_code = data['postal_code']
        if 'location_type' in data:
            location.location_type = data['location_type']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': location.to_dict(),
            'message': 'Location updated successfully'
        }), 200
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Database error: {str(e)}'
        }), 500


@locations_bp.route('/<int:location_id>', methods=['DELETE'])
def delete_location(location_id):
    """Delete a location"""
    try:
        location = Location.query.get(location_id)
        
        if not location:
            return jsonify({
                'success': False,
                'error': 'Location not found'
            }), 404
        
        db.session.delete(location)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Location deleted successfully'
        }), 200
        
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Database error: {str(e)}'
        }), 500

# Built by Sabo with the help of Bob 
