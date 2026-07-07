"""
JWT issuance and verification (RS256), keyed off app/secrets/{private,public}.pem.
"""
import json
import os
import time
from datetime import datetime, timedelta

import jwt
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

ALGORITHM = 'RS256'
DEFAULT_EXPIRES_SECONDS = 8 * 60 * 60  # 8 hours
CHAT_TOKEN_EXPIRES_MINUTES = 60

_SECRETS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'secrets'))
_PRIVATE_KEY_PATH = os.path.join(_SECRETS_DIR, 'private.pem')
_PUBLIC_KEY_PATH = os.path.join(_SECRETS_DIR, 'public.pem')

_private_key_cache = None
_public_key_cache = None
_public_key_obj_cache = None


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


def _public_key_object():
    """The public key as a cryptography key object, for RSA-OAEP encryption
    (as opposed to _public_key()'s raw PEM string, which is what PyJWT wants
    for signature verification)."""
    global _public_key_obj_cache
    if _public_key_obj_cache is None:
        _public_key_obj_cache = serialization.load_pem_public_key(_public_key().encode('utf-8'))
    return _public_key_obj_cache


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


def encode_chat_token(user) -> str:
    """Issue a watsonx Orchestrate web-chat identity token for an already
    logged-in user.

    Structure matches IBM's own sample (sub/context/user_payload/exp) rather
    than our own encode_token() shape — this is a separate contract with
    Orchestrate's chat widget, not our app's API auth. user_payload is
    RSA-OAEP encrypted with the same public key registered in the
    watsonx Orchestrate chat integration's Settings/Embed tab; the whole JWT
    is then signed RS256 with the matching private key, same as encode_token.
    """
    user_payload = {
        'name': user.name,
        'email': user.email,
        'role': user.role,
    }
    encrypted_payload = _public_key_object().encrypt(
        json.dumps(user_payload).encode('utf-8'),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    context = {'user_id': str(user.user_id)}
    jwt_content = {
        'sub': context['user_id'],
        'user_payload': encrypted_payload.hex(),
        'context': context,
        # datetime (not epoch int) to mirror the IBM sample; PyJWT accepts both.
        # Using utcnow() rather than the sample's naive now() — exp must be UTC.
        'exp': datetime.utcnow() + timedelta(minutes=CHAT_TOKEN_EXPIRES_MINUTES),
    }
    return jwt.encode(jwt_content, _private_key(), algorithm=ALGORITHM)
