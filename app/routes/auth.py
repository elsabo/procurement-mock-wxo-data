"""
Auth routes - login issues a JWT (RS256) for use against /api/v2/*
"""
import jwt as pyjwt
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


@auth_bp.route('/chat-token', methods=['POST'])
def chat_token():
    """Issue a watsonx Orchestrate web-chat identity token for the caller.

    Requires the caller's own app JWT (Authorization: Bearer <token>, from
    /api/auth/login) — the chat token is derived from that already-verified
    identity, not a separate credential exchange.
    """
    from app.auth.jwt_utils import decode_token, encode_chat_token

    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return jsonify({
            'success': False,
            'error': 'Authorization required (Bearer token from /api/auth/login)'
        }), 401

    try:
        payload = decode_token(auth_header[len('Bearer '):].strip())
    except pyjwt.ExpiredSignatureError:
        return jsonify({'success': False, 'error': 'Token expired'}), 401
    except pyjwt.PyJWTError:
        return jsonify({'success': False, 'error': 'Invalid token'}), 401

    user = User.query.get(payload['user_id'])
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404

    try:
        token = encode_chat_token(user)
    except FileNotFoundError:
        return jsonify({
            'success': False,
            'error': 'Chat signing keys not configured (app/secrets/private.pem / public.pem)'
        }), 500

    return jsonify({'success': True, 'data': {'token': token}}), 200
