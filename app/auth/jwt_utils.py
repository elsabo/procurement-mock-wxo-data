"""
JWT issuance and verification (RS256), keyed off app/secrets/{private,public}.pem.
"""
import os
import time

import jwt

ALGORITHM = 'RS256'
DEFAULT_EXPIRES_SECONDS = 8 * 60 * 60  # 8 hours

_SECRETS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'secrets'))
_PRIVATE_KEY_PATH = os.path.join(_SECRETS_DIR, 'private.pem')
_PUBLIC_KEY_PATH = os.path.join(_SECRETS_DIR, 'public.pem')

_private_key_cache = None
_public_key_cache = None


def _load_key(path: str) -> str:
    with open(path, 'r') as f:
        return f.read()


def _private_key() -> str:
    global _private_key_cache
    if _private_key_cache is None:
        _private_key_cache = _load_key(_PRIVATE_KEY_PATH)
    return _private_key_cache


def _public_key() -> str:
    global _public_key_cache
    if _public_key_cache is None:
        _public_key_cache = _load_key(_PUBLIC_KEY_PATH)
    return _public_key_cache


def encode_token(user, expires_in: int | None = None) -> tuple[str, int]:
    """Issue a JWT carrying the user's profile. Returns (token, expires_in_seconds)."""
    expires_in = expires_in or int(os.getenv('JWT_EXPIRES_SECONDS', DEFAULT_EXPIRES_SECONDS))
    now = int(time.time())
    payload = {
        'sub': str(user.user_id),
        'user_id': user.user_id,
        'name': user.name,
        'email': user.email,
        'role': user.role,
        'location_id': user.location_id,
        'manager_id': user.manager_id,
        'iat': now,
        'exp': now + expires_in,
    }
    token = jwt.encode(payload, _private_key(), algorithm=ALGORITHM)
    return token, expires_in


def decode_token(token: str) -> dict:
    """Verify and decode a JWT. Raises jwt.PyJWTError subclasses on failure."""
    return jwt.decode(token, _public_key(), algorithms=[ALGORITHM])
