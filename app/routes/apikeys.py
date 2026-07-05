"""
ApiKey routes - CRUD for service-level API keys, plus a validation endpoint
"""
import secrets
from datetime import date

from flask import Blueprint, request, jsonify
from app.database import db
from app.models.apikey import ApiKey
from app.auth.apikey_utils import validate_api_key

apikeys_bp = Blueprint('apikeys', __name__, url_prefix='/api/apikeys')


@apikeys_bp.route('', methods=['GET'])
def get_apikeys():
    """Get all API keys (values masked)"""
    try:
        keys = ApiKey.query.order_by(ApiKey.created_at.desc()).all()
        return jsonify({
            'success': True,
            'data': [k.to_dict() for k in keys],
            'count': len(keys)
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@apikeys_bp.route('/<int:apikey_id>', methods=['GET'])
def get_apikey(apikey_id):
    """Get a specific API key by ID (value masked)"""
    try:
        key = ApiKey.query.get(apikey_id)
        if not key:
            return jsonify({'success': False, 'error': 'API key not found'}), 404
        return jsonify({'success': True, 'data': key.to_dict()}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@apikeys_bp.route('', methods=['POST'])
def create_apikey():
    """Create a new API key. The raw key is only ever returned here, once."""
    try:
        data = request.get_json(silent=True) or {}

        if 'name' not in data or not data['name']:
            return jsonify({
                'success': False,
                'error': 'Missing required field: name'
            }), 400

        expiration_date = None
        if data.get('expiration_date'):
            expiration_date = date.fromisoformat(data['expiration_date'])

        key = ApiKey(
            name=data['name'],
            apikey=secrets.token_urlsafe(48),
            expiration_date=expiration_date
        )
        db.session.add(key)
        db.session.commit()

        return jsonify({
            'success': True,
            'data': key.to_dict(reveal_key=True),
            'message': 'API key created successfully. Save this key now — it will not be shown again.'
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@apikeys_bp.route('/<int:apikey_id>', methods=['PUT'])
def update_apikey(apikey_id):
    """Update an API key's name or expiration date (the key value itself cannot be changed)"""
    try:
        key = ApiKey.query.get(apikey_id)
        if not key:
            return jsonify({'success': False, 'error': 'API key not found'}), 404

        data = request.get_json(silent=True) or {}

        if 'name' in data:
            key.name = data['name']

        if 'expiration_date' in data:
            key.expiration_date = date.fromisoformat(data['expiration_date']) if data['expiration_date'] else None

        db.session.commit()

        return jsonify({
            'success': True,
            'data': key.to_dict(),
            'message': 'API key updated successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@apikeys_bp.route('/<int:apikey_id>', methods=['DELETE'])
def delete_apikey(apikey_id):
    """Delete an API key"""
    try:
        key = ApiKey.query.get(apikey_id)
        if not key:
            return jsonify({'success': False, 'error': 'API key not found'}), 404

        db.session.delete(key)
        db.session.commit()

        return jsonify({'success': True, 'message': 'API key deleted successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@apikeys_bp.route('/validate', methods=['POST'])
def validate_apikey():
    """Check whether an API key is valid (exists and not expired).

    Accepts the key either as {"apikey": "..."} in the JSON body or via the
    X-API-Key header. Always responds 200 — the point of this endpoint is
    to answer the yes/no question, not to gate access itself.
    """
    try:
        data = request.get_json(silent=True) or {}
        key_value = data.get('apikey') or request.headers.get('X-API-Key')

        is_valid, row = validate_api_key(key_value)

        response = {'valid': is_valid}
        if row:
            response['name'] = row.name
            response['expiration_date'] = row.expiration_date.isoformat() if row.expiration_date else None

        return jsonify({'success': True, 'data': response}), 200

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
