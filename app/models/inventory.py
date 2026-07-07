"""
Inventory model - Represents material inventory at locations
"""
from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, Integer, ForeignKey, DateTime, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


class Inventory(db.Model):
    """Inventory model for tracking materials at locations"""
    
    __tablename__ = 'inventory'
    
    inventory_id: Mapped[int] = mapped_column(primary_key=True)
    material_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('materials.material_id', ondelete='RESTRICT'),
        nullable=False
    )
    location_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('location.location_id', ondelete='RESTRICT'),
        nullable=False
    )
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=0
    )
    reorder_point: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )
    last_updated: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    material: Mapped["Material"] = relationship(
        "Material",
        back_populates="inventory"
    )
    location: Mapped["Location"] = relationship(
        "Location",
        back_populates="inventory"
    )
    vouchers: Mapped[list["Voucher"]] = relationship(
        "Voucher",
        back_populates="inventory"
    )
    
    def to_dict(self, include_details=True):
        """Convert model to dictionary"""
        data = {
            'inventory_id': self.inventory_id,
            'material_id': self.material_id,
            'location_id': self.location_id,
            'quantity': float(self.quantity),
            'reorder_point': float(self.reorder_point),
            'last_updated': self.last_updated.isoformat() if self.last_updated else None
        }
        
        if include_details:
            if self.material:
                data['material_code'] = self.material.internal_code
                data['material_name'] = self.material.short_description
                data['unit_of_measure'] = self.material.unit_of_measure
            
            if self.location:
                data['location_name'] = self.location.name
            
            # Add status indicator
            data['status'] = 'Low Stock' if self.quantity <= self.reorder_point else 'OK'
            
        return data
    
    def __repr__(self):
        return f'<Inventory Material:{self.material_id} Location:{self.location_id} Qty:{self.quantity}>'

# Built by Sabo with the help of Bob 
