"""
User model - Represents system users
"""
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db
from app.auth.security import hash_password, verify_password


class User(db.Model):
    """User model for system users"""

    __tablename__ = 'users'

    user_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(100), nullable=True)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    salt: Mapped[str | None] = mapped_column(String(128), nullable=True)
    upassword: Mapped[str | None] = mapped_column(String(512), nullable=True)
    manager_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('users.user_id', ondelete='SET NULL'),
        nullable=True
    )
    location_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('location.location_id', ondelete='RESTRICT'),
        nullable=False
    )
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
    
    # Relationships
    location: Mapped["Location"] = relationship(
        "Location",
        back_populates="users",
        foreign_keys=[location_id]
    )
    manager: Mapped["User | None"] = relationship(
        "User",
        remote_side=[user_id],
        foreign_keys=[manager_id]
    )
    subordinates: Mapped[list["User"]] = relationship(
        "User",
        back_populates="manager",
        foreign_keys=[manager_id]
    )
    maintenance_orders_requested: Mapped[list["MaintenanceOrder"]] = relationship(
        "MaintenanceOrder",
        back_populates="requestor",
        foreign_keys="MaintenanceOrder.requestor_id"
    )
    maintenance_orders_assigned: Mapped[list["MaintenanceOrder"]] = relationship(
        "MaintenanceOrder",
        back_populates="assigned_to",
        foreign_keys="MaintenanceOrder.assigned_to_id"
    )
    purchase_orders: Mapped[list["PurchaseOrder"]] = relationship(
        "PurchaseOrder",
        back_populates="requestor"
    )
    vouchers: Mapped[list["Voucher"]] = relationship(
        "Voucher",
        back_populates="user"
    )
    purchase_requests: Mapped[list["PurchaseRequest"]] = relationship(
        "PurchaseRequest",
        back_populates="requestor",
        foreign_keys="PurchaseRequest.requestor_id"
    )
    
    def set_password(self, raw_password: str) -> None:
        """Hash and store a new password, generating a fresh salt."""
        self.upassword, self.salt = hash_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        """Verify a plaintext password against the stored salt + hash."""
        if not self.salt or not self.upassword:
            return False
        return verify_password(raw_password, self.salt, self.upassword)

    def to_dict(self, include_location=True):
        """Convert model to dictionary"""
        data = {
            'user_id': self.user_id,
            'name': self.name,
            'role': self.role,
            'email': self.email,
            'manager_id': self.manager_id,
            'location_id': self.location_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_location and self.location:
            data['location_name'] = self.location.name
            
        if self.manager:
            data['manager_name'] = self.manager.name
            
        return data
    
    def __repr__(self):
        return f'<User {self.name} ({self.role})>'

# Built by Sabo with the help of Bob 
