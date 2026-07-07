"""
Agreement routes - API endpoints for agreement management
"""
from flask import Blueprint, request, jsonify
from datetime import date
from app.database import db
from app.models.agreement import Agreement, AgreementMaterial, AgreementService
from app.models.location import Location
from app.models.material import Material
from app.models.service import Service

agreements_bp = Blueprint('agreements', __name__, url_prefix='/api/agreements')


@agreements_bp.route('', methods=['GET'])
def get_agreements():
    """Get all agreements with optional filtering"""
    try:
        # Get query parameters
        status = request.args.get('status')
        location_id = request.args.get('location_id', type=int)
        
        # Build query
        query = Agreement.query
        
        # Apply filters
        if status:
            query = query.filter(Agreement.status == status)
        
        if location_id:
            query = query.filter(Agreement.location_id == location_id)
        
        # Execute query
        agreements = query.order_by(Agreement.start_date.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [agreement.to_dict() for agreement in agreements],
            'count': len(agreements)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@agreements_bp.route('/<int:agreement_id>', methods=['GET'])
def get_agreement(agreement_id):
    """Get a specific agreement by ID"""
    try:
        agreement = Agreement.query.get(agreement_id)
        
        if not agreement:
            return jsonify({
                'success': False,
                'error': 'Agreement not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': agreement.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@agreements_bp.route('', methods=['POST'])
def create_agreement():
    """Create a new agreement"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['location_id', 'agreement_name', 'start_date']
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
        
        # Parse dates
        start_date = date.fromisoformat(data['start_date'])
        end_date = None
        if 'end_date' in data and data['end_date']:
            end_date = date.fromisoformat(data['end_date'])
            
            # Validate dates
            if end_date <= start_date:
                return jsonify({
                    'success': False,
                    'error': 'End date must be after start date'
                }), 400
        
        # Create new agreement
        agreement = Agreement(
            location_id=data['location_id'],
            agreement_name=data['agreement_name'],
            start_date=start_date,
            end_date=end_date,
            status=data.get('status', 'Active')
        )
        
        db.session.add(agreement)
        db.session.flush()  # Get the agreement ID
        
        # Add materials if provided
        if 'material_ids' in data and data['material_ids']:
            for material_id in data['material_ids']:
                material = Material.query.get(material_id)
                if not material:
                    continue
                
                agreement_material = AgreementMaterial(
                    agreement_id=agreement.agreement_id,
                    material_id=material_id
                )
                db.session.add(agreement_material)
        
        # Add services if provided
        if 'service_ids' in data and data['service_ids']:
            for service_id in data['service_ids']:
                service = Service.query.get(service_id)
                if not service:
                    continue
                
                agreement_service = AgreementService(
                    agreement_id=agreement.agreement_id,
                    service_id=service_id
                )
                db.session.add(agreement_service)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': agreement.to_dict(),
            'message': 'Agreement created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@agreements_bp.route('/<int:agreement_id>', methods=['PUT'])
def update_agreement(agreement_id):
    """Update an existing agreement"""
    try:
        agreement = Agreement.query.get(agreement_id)
        
        if not agreement:
            return jsonify({
                'success': False,
                'error': 'Agreement not found'
            }), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'agreement_name' in data:
            agreement.agreement_name = data['agreement_name']
        
        if 'end_date' in data:
            if data['end_date']:
                end_date = date.fromisoformat(data['end_date'])
                if end_date <= agreement.start_date:
                    return jsonify({
                        'success': False,
                        'error': 'End date must be after start date'
                    }), 400
                agreement.end_date = end_date
            else:
                agreement.end_date = None
        
        if 'status' in data:
            valid_statuses = ['Active', 'Expired', 'Cancelled']
            if data['status'] not in valid_statuses:
                return jsonify({
                    'success': False,
                    'error': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'
                }), 400
            agreement.status = data['status']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': agreement.to_dict(),
            'message': 'Agreement updated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@agreements_bp.route('/<int:agreement_id>', methods=['DELETE'])
def delete_agreement(agreement_id):
    """Delete an agreement"""
    try:
        agreement = Agreement.query.get(agreement_id)
        
        if not agreement:
            return jsonify({
                'success': False,
                'error': 'Agreement not found'
            }), 404
        
        db.session.delete(agreement)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Agreement deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@agreements_bp.route('/<int:agreement_id>/materials', methods=['POST'])
def add_agreement_material(agreement_id):
    """Link a material to an agreement"""
    try:
        agreement = Agreement.query.get(agreement_id)
        if not agreement:
            return jsonify({
                'success': False,
                'error': 'Agreement not found'
            }), 404

        data = request.get_json()
        if not data or 'material_id' not in data:
            return jsonify({
                'success': False,
                'error': 'material_id is required'
            }), 400

        material = Material.query.get(data['material_id'])
        if not material:
            return jsonify({
                'success': False,
                'error': 'Material not found'
            }), 404

        existing_ids = [am.material_id for am in agreement.agreement_materials]
        if data['material_id'] in existing_ids:
            return jsonify({
                'success': False,
                'error': 'Material already linked to this agreement'
            }), 400

        agreement_material = AgreementMaterial(
            agreement_id=agreement_id,
            material_id=data['material_id']
        )
        db.session.add(agreement_material)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': agreement.to_dict(),
            'message': 'Material linked to agreement'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@agreements_bp.route('/<int:agreement_id>/materials/<int:material_id>', methods=['DELETE'])
def remove_agreement_material(agreement_id, material_id):
    """Unlink a material from an agreement"""
    try:
        agreement_material = AgreementMaterial.query.filter_by(
            agreement_id=agreement_id, material_id=material_id
        ).first()

        if not agreement_material:
            return jsonify({
                'success': False,
                'error': 'Material is not linked to this agreement'
            }), 404

        db.session.delete(agreement_material)
        db.session.commit()

        agreement = Agreement.query.get(agreement_id)
        return jsonify({
            'success': True,
            'data': agreement.to_dict(),
            'message': 'Material unlinked from agreement'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@agreements_bp.route('/<int:agreement_id>/services', methods=['POST'])
def add_agreement_service(agreement_id):
    """Link a service to an agreement"""
    try:
        agreement = Agreement.query.get(agreement_id)
        if not agreement:
            return jsonify({
                'success': False,
                'error': 'Agreement not found'
            }), 404

        data = request.get_json()
        if not data or 'service_id' not in data:
            return jsonify({
                'success': False,
                'error': 'service_id is required'
            }), 400

        service = Service.query.get(data['service_id'])
        if not service:
            return jsonify({
                'success': False,
                'error': 'Service not found'
            }), 404

        existing_ids = [as_.service_id for as_ in agreement.agreement_services]
        if data['service_id'] in existing_ids:
            return jsonify({
                'success': False,
                'error': 'Service already linked to this agreement'
            }), 400

        agreement_service = AgreementService(
            agreement_id=agreement_id,
            service_id=data['service_id']
        )
        db.session.add(agreement_service)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': agreement.to_dict(),
            'message': 'Service linked to agreement'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@agreements_bp.route('/<int:agreement_id>/services/<int:service_id>', methods=['DELETE'])
def remove_agreement_service(agreement_id, service_id):
    """Unlink a service from an agreement"""
    try:
        agreement_service = AgreementService.query.filter_by(
            agreement_id=agreement_id, service_id=service_id
        ).first()

        if not agreement_service:
            return jsonify({
                'success': False,
                'error': 'Service is not linked to this agreement'
            }), 404

        db.session.delete(agreement_service)
        db.session.commit()

        agreement = Agreement.query.get(agreement_id)
        return jsonify({
            'success': True,
            'data': agreement.to_dict(),
            'message': 'Service unlinked from agreement'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@agreements_bp.route('/active', methods=['GET'])
def get_active_agreements():
    """Get all active agreements"""
    try:
        location_id = request.args.get('location_id', type=int)
        
        query = Agreement.query.filter_by(status='Active')
        
        if location_id:
            query = query.filter_by(location_id=location_id)
        
        agreements = query.order_by(Agreement.start_date.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [agreement.to_dict() for agreement in agreements],
            'count': len(agreements)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Built by Sabo with the help of Bob 