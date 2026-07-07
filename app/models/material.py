"""
Material model - Represents materials catalog
"""
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


class Material(db.Model):
    """Material model for materials catalog"""
    
    __tablename__ = 'materials'
    
    material_id: Mapped[int] = mapped_column(primary_key=True)
    internal_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    short_description: Mapped[str] = mapped_column(String(100), nullable=False)
    long_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    picture_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    unit_of_measure: Mapped[str] = mapped_column(String(20), nullable=False)
    vendor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('vendor.vendor_id', ondelete='RESTRICT'),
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
    vendor: Mapped["Vendor"] = relationship(
        "Vendor",
        back_populates="materials"
    )
    inventory: Mapped[list["Inventory"]] = relationship(
        "Inventory",
        back_populates="material"
    )
    purchase_order_materials: Mapped[list["PurchaseOrderMaterial"]] = relationship(
        "PurchaseOrderMaterial",
        back_populates="material"
    )
    maintenance_order_materials: Mapped[list["MaintenanceOrderMaterial"]] = relationship(
        "MaintenanceOrderMaterial",
        back_populates="material"
    )
    agreement_materials: Mapped[list["AgreementMaterial"]] = relationship(
        "AgreementMaterial",
        back_populates="material"
    )
    purchase_request_materials: Mapped[list["PurchaseRequestMaterial"]] = relationship(
        "PurchaseRequestMaterial",
        back_populates="material"
    )
    
    def to_dict(self, include_vendor=True):
        """Convert model to dictionary"""
        data = {
            'material_id': self.material_id,
            'internal_code': self.internal_code,
            'short_description': self.short_description,
            'long_description': self.long_description,
            'picture_url': self.picture_url,
            'unit_of_measure': self.unit_of_measure,
            'vendor_id': self.vendor_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_vendor and self.vendor:
            data['vendor_name'] = self.vendor.vendor_name
            
        return data
    
    def __repr__(self):
        return f'<Material {self.internal_code}: {self.short_description}>'

# Built by Sabo with the help of Bob 
