"""
Service model - Represents services catalog
"""
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime, Text, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


# Junction table for Service-Vendor many-to-many relationship
service_vendor = Table(
    'servicevendor',
    db.Model.metadata,
    Column('service_vendor_id', Integer, primary_key=True, autoincrement=True),
    Column('service_id', Integer, ForeignKey('services.service_id', ondelete='CASCADE'), nullable=False),
    Column('vendor_id', Integer, ForeignKey('vendor.vendor_id', ondelete='CASCADE'), nullable=False)
)


class Service(db.Model):
    """Service model for services catalog"""
    
    __tablename__ = 'services'
    
    service_id: Mapped[int] = mapped_column(primary_key=True)
    short_description: Mapped[str] = mapped_column(String(100), nullable=False)
    long_description: Mapped[str | None] = mapped_column(Text, nullable=True)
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
    vendors: Mapped[list["Vendor"]] = relationship(
        "Vendor",
        secondary=service_vendor,
        back_populates="services"
    )
    purchase_order_services: Mapped[list["PurchaseOrderService"]] = relationship(
        "PurchaseOrderService",
        back_populates="service"
    )
    agreement_services: Mapped[list["AgreementService"]] = relationship(
        "AgreementService",
        back_populates="service"
    )
    purchase_request_services: Mapped[list["PurchaseRequestService"]] = relationship(
        "PurchaseRequestService",
        back_populates="service"
    )
    
    def to_dict(self, include_vendors=False):
        """Convert model to dictionary"""
        data = {
            'service_id': self.service_id,
            'short_description': self.short_description,
            'long_description': self.long_description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_vendors:
            data['vendors'] = [v.vendor_id for v in self.vendors]
            data['vendor_names'] = [v.vendor_name for v in self.vendors]
            
        return data
    
    def __repr__(self):
        return f'<Service {self.short_description}>'

# Built by Sabo with the help of Bob 
