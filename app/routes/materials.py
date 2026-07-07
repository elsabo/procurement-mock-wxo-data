"""
Material routes - API endpoints for materials catalog management
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.material import Material
from app.models.vendor import Vendor

materials_bp = Blueprint('materials', __name__, url_prefix='/api/materials')


@materials_bp.route('', methods=['GET'])
def get_materials():
    """Get all materials with optional filtering"""
    try:
        # Get query parameters
        vendor_id = request.args.get('vendor_id', type=int)
        search = request.args.get('search')
        
        # Build query
        query = Material.query
        
        # Apply filters
        if vendor_id:
            query = query.filter(Material.vendor_id == vendor_id)
        
        if search:
            search_pattern = f'%{search}%'
            query = query.filter(
                (Material.internal_code.ilike(search_pattern)) |
                (Material.short_description.ilike(search_pattern))
            )
        
        # Execute query
        materials = query.all()
        
        return jsonify({
            'success': True,
            'data': [material.to_dict() for material in materials],
            'count': len(materials)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@materials_bp.route('/<int:material_id>', methods=['GET'])
def get_material(material_id):
    """Get a specific material by ID"""
    try:
        material = Material.query.get(material_id)
        
        if not material:
            return jsonify({
                'success': False,
                'error': 'Material not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': material.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@materials_bp.route('', methods=['POST'])
def create_material():
    """Create a new material"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['internal_code', 'short_description', 'unit_of_measure', 'vendor_id']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Check if internal_code already exists
        existing = Material.query.filter_by(internal_code=data['internal_code']).first()
        if existing:
            return jsonify({
                'success': False,
                'error': 'Material with this internal code already exists'
            }), 400
        
        # Verify vendor exists
        vendor = Vendor.query.get(data['vendor_id'])
        if not vendor:
            return jsonify({
                'success': False,
                'error': 'Vendor not found'
            }), 404
        
        # Create new material
        material = Material(
            internal_code=data['internal_code'],
            short_description=data['short_description'],
            long_description=data.get('long_description'),
            picture_url=data.get('picture_url'),
            unit_of_measure=data['unit_of_measure'],
            vendor_id=data['vendor_id']
        )
        
        db.session.add(material)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': material.to_dict(),
            'message': 'Material created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@materials_bp.route('/<int:material_id>', methods=['PUT'])
def update_material(material_id):
    """Update an existing material"""
    try:
        material = Material.query.get(material_id)
        
        if not material:
            return jsonify({
                'success': False,
                'error': 'Material not found'
            }), 404
        
        data = request.get_json()
        
        # Check if internal_code is being changed and if it already exists
        if 'internal_code' in data and data['internal_code'] != material.internal_code:
            existing = Material.query.filter_by(internal_code=data['internal_code']).first()
            if existing:
                return jsonify({
                    'success': False,
                    'error': 'Material with this internal code already exists'
                }), 400
            material.internal_code = data['internal_code']
        
        # Update fields if provided
        if 'short_description' in data:
            material.short_description = data['short_description']
        
        if 'long_description' in data:
            material.long_description = data['long_description']
        
        if 'picture_url' in data:
            material.picture_url = data['picture_url']
        
        if 'unit_of_measure' in data:
            material.unit_of_measure = data['unit_of_measure']
        
        if 'vendor_id' in data:
            vendor = Vendor.query.get(data['vendor_id'])
            if not vendor:
                return jsonify({
                    'success': False,
                    'error': 'Vendor not found'
                }), 404
            material.vendor_id = data['vendor_id']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': material.to_dict(),
            'message': 'Material updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@materials_bp.route('/<int:material_id>', methods=['DELETE'])
def delete_material(material_id):
    """Delete a material"""
    try:
        material = Material.query.get(material_id)
        
        if not material:
            return jsonify({
                'success': False,
                'error': 'Material not found'
            }), 404
        
        db.session.delete(material)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Material deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 