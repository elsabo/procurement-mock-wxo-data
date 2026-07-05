"""
Authentication gate for /api/v2/*. Accepts either:
  - Authorization: Bearer <jwt>   (signed by app/secrets/private.pem)
  - X-API-Key: <key>              (validated against the apikeys table)

Registered as a Flask before_request hook scoped to the /api/v2/ prefix in
app/__init__.py. Routes under plain /api/* are untouched by this.
"""
from flask import request, jsonify, g
import jwt as pyjwt

from app.auth.jwt_utils import decode_token
from app.auth.apikey_utils import validate_api_key

V2_PREFIX = '/api/v2/'


def _unauthorized(message: str):
    return jsonify({'success': False, 'error': message}), 401


def authenticate_request():
    """Flask before_request hook. Return None to let the request through,
    or a (response, status) tuple to short-circuit it."""
    if not request.path.startswith(V2_PREFIX):
        return None

    if request.method == 'OPTIONS':
        return None

    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        token = auth_header[len('Bearer '):].strip()
        try:
            payload = decode_token(token)
        except pyjwt.ExpiredSignatureError:
            return _unauthorized('Token expired')
        except pyjwt.PyJWTError:
            return _unauthorized('Invalid token')
        g.current_user = payload
        g.auth_type = 'jwt'
        return None

    api_key = request.headers.get('X-API-Key')
    if api_key:
        is_valid, _ = validate_api_key(api_key)
        if not is_valid:
            return _unauthorized('Invalid or expired API key')
        g.current_user = None
        g.auth_type = 'apikey'
        return None

    return _unauthorized('Authentication required (Bearer token or X-API-Key header)')
