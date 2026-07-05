"""
ApiKey model - Represents service-level API keys (no user/scope association)
"""
from datetime import date, datetime
from sqlalchemy import String, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.database import db


class ApiKey(db.Model):
    """ApiKey model for service-level authentication against /api/v2/*"""

    __tablename__ = 'apikeys'

    apikey_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    apikey: Mapped[str | None] = mapped_column(String(128), nullable=True)
    expiration_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    def to_dict(self, reveal_key=False):
        """Convert model to dictionary. The raw key is masked unless
        reveal_key=True (only used right after creation, once)."""
        if reveal_key or not self.apikey:
            masked_key = self.apikey
        else:
            masked_key = f'{"*" * max(len(self.apikey) - 4, 0)}{self.apikey[-4:]}'

        return {
            'apikey_id': self.apikey_id,
            'name': self.name,
            'apikey': masked_key,
            'expiration_date': self.expiration_date.isoformat() if self.expiration_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<ApiKey {self.name}>'
