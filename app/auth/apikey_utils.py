"""
API key validation shared by the /api/apikeys/validate endpoint and the
/api/v2 authentication gate (called in-process, not over HTTP).
"""
from datetime import date

from app.models.apikey import ApiKey


def validate_api_key(key_value: str | None) -> tuple[bool, ApiKey | None]:
    """A key is valid if it exists and is not expired. A null/empty
    expiration_date means the key never expires."""
    if not key_value:
        return False, None

    row = ApiKey.query.filter_by(apikey=key_value).first()
    if not row:
        return False, None

    if row.expiration_date and row.expiration_date < date.today():
        return False, row

    return True, row
