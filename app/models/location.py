"""
Location model - Represents offices and plants
"""
from datetime import datetime
from sqlalchemy import String, DateTime, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


class Location(db.Model):
    """Location model for offices and plants"""
    
    __tablename__ = 'location'
    
    location_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    country: Mapped[str] = mapped_column(String(100), nullable=False, default='Mexico')
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    location_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        info={'check': "location_type IN ('Office', 'Plant')"}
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
    users: Mapped[list["User"]] = relationship(
        "User",
        back_populates="location",
        foreign_keys="User.location_id"
    )
    vendors: Mapped[list["Vendor"]] = relationship(
        "Vendor",
        secondary="vendorlocation",
        back_populates="locations"
    )
    inventory: Mapped[list["Inventory"]] = relationship(
        "Inventory",
        back_populates="location"
    )
    maintenance_orders: Mapped[list["MaintenanceOrder"]] = relationship(
        "MaintenanceOrder",
        back_populates="location"
    )
    purchase_orders: Mapped[list["PurchaseOrder"]] = relationship(
        "PurchaseOrder",
        back_populates="location"
    )
    agreements: Mapped[list["Agreement"]] = relationship(
        "Agreement",
        back_populates="location"
    )
    purchase_requests: Mapped[list["PurchaseRequest"]] = relationship(
        "PurchaseRequest",
        back_populates="location"
    )
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'location_id': self.location_id,
            'name': self.name,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'country': self.country,
            'postal_code': self.postal_code,
            'location_type': self.location_type,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Location {self.name} ({self.location_type})>'

# Built by Sabo with the help of Bob 
