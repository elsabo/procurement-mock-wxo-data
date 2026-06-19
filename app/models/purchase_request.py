"""
Purchase Request model - Represents purchase requests for quote gathering
"""
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import String, Integer, ForeignKey, DateTime, Date, Numeric, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


class PurchaseRequest(db.Model):
    """Purchase Request model for quote gathering from multiple vendors"""
    
    __tablename__ = 'purchaserequests'
    
    purchase_request_id: Mapped[int] = mapped_column(primary_key=True)
    requestor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('user.user_id', ondelete='RESTRICT'),
        nullable=False
    )
    location_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('location.location_id', ondelete='RESTRICT'),
        nullable=False
    )
    request_type: Mapped[str] = mapped_column(
        Enum('Material', 'Service', name='request_type_enum'),
        nullable=False
    )
    request_date: Mapped[date] = mapped_column(Date, nullable=False)
    required_by_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    justification: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        Enum('Draft', 'Pending Quotes', 'Quotes Received', 'Approved', 'Rejected', 'Converted', 
             name='pr_status_enum'),
        nullable=False,
        default='Draft'
    )
    approved_by_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('user.user_id', ondelete='SET NULL'),
        nullable=True
    )
    approval_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    converted_to_po_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('purchaseorders.purchase_order_id', ondelete='SET NULL'),
        nullable=True
    )
    total_estimated_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=0.00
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
    requestor: Mapped["User"] = relationship(
        "User",
        foreign_keys=[requestor_id],
        back_populates="purchase_requests"
    )
    location: Mapped["Location"] = relationship(
        "Location",
        back_populates="purchase_requests"
    )
    approved_by: Mapped["User | None"] = relationship(
        "User",
        foreign_keys=[approved_by_id]
    )
    converted_to_po: Mapped["PurchaseOrder | None"] = relationship(
        "PurchaseOrder",
        foreign_keys=[converted_to_po_id]
    )
    vendors: Mapped[list["PurchaseRequestVendor"]] = relationship(
        "PurchaseRequestVendor",
        back_populates="purchase_request",
        cascade="all, delete-orphan"
    )
    materials: Mapped[list["PurchaseRequestMaterial"]] = relationship(
        "PurchaseRequestMaterial",
        back_populates="purchase_request",
        cascade="all, delete-orphan"
    )
    services: Mapped[list["PurchaseRequestService"]] = relationship(
        "PurchaseRequestService",
        back_populates="purchase_request",
        cascade="all, delete-orphan"
    )
    
    def to_dict(self, include_details=True):
        """Convert model to dictionary"""
        data = {
            'purchase_request_id': self.purchase_request_id,
            'requestor_id': self.requestor_id,
            'location_id': self.location_id,
            'request_type': self.request_type,
            'request_date': self.request_date.isoformat() if self.request_date else None,
            'required_by_date': self.required_by_date.isoformat() if self.required_by_date else None,
            'justification': self.justification,
            'status': self.status,
            'approved_by_id': self.approved_by_id,
            'approval_date': self.approval_date.isoformat() if self.approval_date else None,
            'converted_to_po_id': self.converted_to_po_id,
            'total_estimated_cost': float(self.total_estimated_cost),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_details:
            if self.requestor:
                data['requestor_name'] = self.requestor.name
            
            if self.location:
                data['location_name'] = self.location.name
            
            if self.approved_by:
                data['approved_by_name'] = self.approved_by.name
            
            # Include vendor quotes
            if self.vendors:
                data['vendors'] = [
                    {
                        'vendor_id': v.vendor_id,
                        'vendor_name': v.vendor.vendor_name if v.vendor else None,
                        'quote_status': v.quote_status,
                        'quoted_amount': float(v.quoted_amount) if v.quoted_amount else None,
                        'quote_date': v.quote_date.isoformat() if v.quote_date else None,
                        'quote_notes': v.quote_notes
                    }
                    for v in self.vendors
                ]
                data['vendors_count'] = len(self.vendors)
            
            # Include materials if Material type
            if self.request_type == 'Material' and self.materials:
                data['items'] = [
                    {
                        'material_id': m.material_id,
                        'material_code': m.material.internal_code if m.material else None,
                        'material_name': m.material.short_description if m.material else None,
                        'quantity': float(m.quantity),
                        'estimated_unit_cost': float(m.estimated_unit_cost) if m.estimated_unit_cost else None
                    }
                    for m in self.materials
                ]
            # Include services if Service type
            elif self.request_type == 'Service' and self.services:
                data['items'] = [
                    {
                        'service_id': s.service_id,
                        'service_name': s.service.short_description if s.service else None,
                        'estimated_cost': float(s.estimated_cost) if s.estimated_cost else None
                    }
                    for s in self.services
                ]
        
        return data
    
    def __repr__(self):
        return f'<PurchaseRequest {self.purchase_request_id} - {self.request_type} - {self.status}>'


class PurchaseRequestVendor(db.Model):
    """Junction table for PurchaseRequest-Vendor relationship with quote tracking"""
    
    __tablename__ = 'purchaserequestvendors'
    
    pr_vendor_id: Mapped[int] = mapped_column(primary_key=True)
    purchase_request_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('purchaserequests.purchase_request_id', ondelete='CASCADE'),
        nullable=False
    )
    vendor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('vendor.vendor_id', ondelete='RESTRICT'),
        nullable=False
    )
    quote_status: Mapped[str] = mapped_column(
        Enum('Pending', 'Received', 'Declined', 'Selected', name='quote_status_enum'),
        nullable=False,
        default='Pending'
    )
    quoted_amount: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2),
        nullable=True
    )
    quote_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    quote_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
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
    purchase_request: Mapped["PurchaseRequest"] = relationship(
        "PurchaseRequest",
        back_populates="vendors"
    )
    vendor: Mapped["Vendor"] = relationship(
        "Vendor",
        back_populates="purchase_request_vendors"
    )
    
    def __repr__(self):
        return f'<PurchaseRequestVendor PR:{self.purchase_request_id} Vendor:{self.vendor_id}>'


class PurchaseRequestMaterial(db.Model):
    """Junction table for PurchaseRequest-Material relationship"""
    
    __tablename__ = 'purchaserequestmaterials'
    
    pr_material_id: Mapped[int] = mapped_column(primary_key=True)
    purchase_request_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('purchaserequests.purchase_request_id', ondelete='CASCADE'),
        nullable=False
    )
    material_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('materials.material_id', ondelete='RESTRICT'),
        nullable=False
    )
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )
    estimated_unit_cost: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True
    )
    
    # Relationships
    purchase_request: Mapped["PurchaseRequest"] = relationship(
        "PurchaseRequest",
        back_populates="materials"
    )
    material: Mapped["Material"] = relationship(
        "Material",
        back_populates="purchase_request_materials"
    )
    
    def __repr__(self):
        return f'<PurchaseRequestMaterial PR:{self.purchase_request_id} Material:{self.material_id}>'


class PurchaseRequestService(db.Model):
    """Junction table for PurchaseRequest-Service relationship"""
    
    __tablename__ = 'purchaserequestservices'
    
    pr_service_id: Mapped[int] = mapped_column(primary_key=True)
    purchase_request_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('purchaserequests.purchase_request_id', ondelete='CASCADE'),
        nullable=False
    )
    service_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('services.service_id', ondelete='RESTRICT'),
        nullable=False
    )
    estimated_cost: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True
    )
    
    # Relationships
    purchase_request: Mapped["PurchaseRequest"] = relationship(
        "PurchaseRequest",
        back_populates="services"
    )
    service: Mapped["Service"] = relationship(
        "Service",
        back_populates="purchase_request_services"
    )
    
    def __repr__(self):
        return f'<PurchaseRequestService PR:{self.purchase_request_id} Service:{self.service_id}>'

# Made with Bob