"""
Auth routes - login issues a JWT (RS256) for use against /api/v2/*
"""
from flask import Blueprint, request, jsonify
from app.database import db
from app.models.user import User

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/login', methods=['POST'])
def login():
    """Log in with email + password.

    If the matched user has no salt/password set yet, the submitted
    password is adopted as their password (first-login bootstrap).
    """
    try:
        from app.auth.jwt_utils import encode_token

        data = request.get_json(silent=True) or {}
        email = (data.get('email') or '').strip()
        password = data.get('password') or ''

        if not email or not password:
            return jsonify({
                'success': False,
                'error': 'email and password are required'
            }), 400

        user = User.query.filter(db.func.lower(User.email) == email.lower()).first()

        if not user:
            return jsonify({
                'success': False,
                'error': 'Invalid credentials'
            }), 401

        if not user.salt or not user.upassword:
            # First login: adopt the submitted password
            user.set_password(password)
            db.session.commit()
        elif not user.check_password(password):
            return jsonify({
                'success': False,
                'error': 'Invalid credentials'
            }), 401

        token, expires_in = encode_token(user)

        return jsonify({
            'success': True,
            'data': {
                'token': token,
                'token_type': 'Bearer',
                'expires_in': expires_in,
                'user': user.to_dict()
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
