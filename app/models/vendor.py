"""
Vendor model - Represents suppliers and service providers
"""
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


# Junction table for Vendor-Location many-to-many relationship
vendor_location = Table(
    'vendorlocation',
    db.Model.metadata,
    Column('vendor_location_id', Integer, primary_key=True, autoincrement=True),
    Column('vendor_id', Integer, ForeignKey('vendor.vendor_id', ondelete='CASCADE'), nullable=False),
    Column('location_id', Integer, ForeignKey('location.location_id', ondelete='CASCADE'), nullable=False)
)


class Vendor(db.Model):
    """Vendor model for suppliers and service providers"""
    
    __tablename__ = 'vendor'
    
    vendor_id: Mapped[int] = mapped_column(primary_key=True)
    vendor_name: Mapped[str] = mapped_column(String(200), nullable=False)
    contact_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(100), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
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
    locations: Mapped[list["Location"]] = relationship(
        "Location",
        secondary=vendor_location,
        back_populates="vendors"
    )
    materials: Mapped[list["Material"]] = relationship(
        "Material",
        back_populates="vendor"
    )
    services: Mapped[list["Service"]] = relationship(
        "Service",
        secondary="servicevendor",
        back_populates="vendors"
    )
    purchase_request_vendors: Mapped[list["PurchaseRequestVendor"]] = relationship(
        "PurchaseRequestVendor",
        back_populates="vendor"
    )
    
    def to_dict(self, include_locations=False):
        """Convert model to dictionary"""
        data = {
            'vendor_id': self.vendor_id,
            'vendor_name': self.vendor_name,
            'contact_name': self.contact_name,
            'contact_email': self.contact_email,
            'contact_phone': self.contact_phone,
            'address': self.address,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_locations:
            data['locations'] = [loc.location_id for loc in self.locations]
            
        return data
    
    def __repr__(self):
        return f'<Vendor {self.vendor_name}>'

# Built by Sabo with the help of Bob 
