"""
Password hashing helpers.

Scheme: PBKDF2-HMAC-SHA256, 200k iterations. A random 64-hex-char salt is
generated per user (fits users.salt VARCHAR(128)) and the resulting digest
is stored hex-encoded (64 chars, fits users.upassword VARCHAR(512)).
"""
import hashlib
import hmac
import secrets

PBKDF2_ITERATIONS = 200_000


def generate_salt() -> str:
    """Generate a new random salt (64 hex chars)."""
    return secrets.token_hex(32)


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    """Hash a password against a salt, generating one if not provided.

    Returns (password_hash_hex, salt_hex).
    """
    if not salt:
        salt = generate_salt()
    digest = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        PBKDF2_ITERATIONS,
    )
    return digest.hex(), salt


def verify_password(password: str, salt: str, password_hash: str) -> bool:
    """Check a plaintext password against a stored salt + hash."""
    candidate, _ = hash_password(password, salt=salt)
    return hmac.compare_digest(candidate, password_hash)
