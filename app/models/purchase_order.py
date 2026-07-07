"""
Purchase Order model - Represents purchase orders for materials and services
"""
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import String, Integer, ForeignKey, DateTime, Date, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


class PurchaseOrder(db.Model):
    """Purchase Order model for materials and services"""
    
    __tablename__ = 'purchaseorders'
    
    purchase_order_id: Mapped[int] = mapped_column(primary_key=True)
    requestor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('users.user_id', ondelete='RESTRICT'),
        nullable=False
    )
    location_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('location.location_id', ondelete='RESTRICT'),
        nullable=False
    )
    order_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )
    request_date: Mapped[date] = mapped_column(Date, nullable=False)
    fulfillment_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    total_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default='Pending'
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
        back_populates="purchase_orders"
    )
    location: Mapped["Location"] = relationship(
        "Location",
        back_populates="purchase_orders"
    )
    materials: Mapped[list["PurchaseOrderMaterial"]] = relationship(
        "PurchaseOrderMaterial",
        back_populates="purchase_order",
        cascade="all, delete-orphan"
    )
    services: Mapped[list["PurchaseOrderService"]] = relationship(
        "PurchaseOrderService",
        back_populates="purchase_order",
        cascade="all, delete-orphan"
    )
    
    def to_dict(self, include_details=True):
        """Convert model to dictionary"""
        data = {
            'purchase_order_id': self.purchase_order_id,
            'requestor_id': self.requestor_id,
            'location_id': self.location_id,
            'order_type': self.order_type,
            'request_date': self.request_date.isoformat() if self.request_date else None,
            'fulfillment_date': self.fulfillment_date.isoformat() if self.fulfillment_date else None,
            'total_cost': float(self.total_cost),
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_details:
            if self.requestor:
                data['requestor_name'] = self.requestor.name
            
            if self.location:
                data['location_name'] = self.location.name
            
            if self.order_type == 'Material':
                data['items'] = [
                    {
                        'material_id': m.material_id,
                        'material_code': m.material.internal_code if m.material else None,
                        'material_name': m.material.short_description if m.material else None,
                        'quantity': float(m.quantity),
                        'unit_cost': float(m.unit_cost)
                    }
                    for m in self.materials
                ] if self.materials else []
            elif self.order_type == 'Service':
                data['items'] = [
                    {
                        'service_id': s.service_id,
                        'service_name': s.service.short_description if s.service else None,
                        'cost': float(s.cost)
                    }
                    for s in self.services
                ] if self.services else []
        
        return data
    
    def __repr__(self):
        return f'<PurchaseOrder {self.purchase_order_id} - {self.order_type} - {self.status}>'


class PurchaseOrderMaterial(db.Model):
    """Junction table for PurchaseOrder-Material relationship"""
    
    __tablename__ = 'purchaseordermaterials'
    
    po_material_id: Mapped[int] = mapped_column(primary_key=True)
    purchase_order_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('purchaseorders.purchase_order_id', ondelete='CASCADE'),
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
    unit_cost: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )
    
    # Relationships
    purchase_order: Mapped["PurchaseOrder"] = relationship(
        "PurchaseOrder",
        back_populates="materials"
    )
    material: Mapped["Material"] = relationship(
        "Material",
        back_populates="purchase_order_materials"
    )
    
    def __repr__(self):
        return f'<PurchaseOrderMaterial PO:{self.purchase_order_id} Material:{self.material_id}>'


class PurchaseOrderService(db.Model):
    """Junction table for PurchaseOrder-Service relationship"""
    
    __tablename__ = 'purchaseorderservices'
    
    po_service_id: Mapped[int] = mapped_column(primary_key=True)
    purchase_order_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('purchaseorders.purchase_order_id', ondelete='CASCADE'),
        nullable=False
    )
    service_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('services.service_id', ondelete='RESTRICT'),
        nullable=False
    )
    cost: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )
    
    # Relationships
    purchase_order: Mapped["PurchaseOrder"] = relationship(
        "PurchaseOrder",
        back_populates="services"
    )
    service: Mapped["Service"] = relationship(
        "Service",
        back_populates="purchase_order_services"
    )
    
    def __repr__(self):
        return f'<PurchaseOrderService PO:{self.purchase_order_id} Service:{self.service_id}>'

# Built by Sabo with the help of Bob 
