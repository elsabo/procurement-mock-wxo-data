"""
Maintenance Order model - Represents maintenance work orders
"""
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import String, Integer, ForeignKey, DateTime, Date, Text, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


class MaintenanceOrder(db.Model):
    """Maintenance Order model for tracking maintenance work"""
    
    __tablename__ = 'maintenanceorders'
    
    maintenance_order_id: Mapped[int] = mapped_column(primary_key=True)
    order_name: Mapped[str] = mapped_column(String(100), nullable=False)
    short_description: Mapped[str] = mapped_column(String(200), nullable=False)
    long_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    equipment_name: Mapped[str] = mapped_column(String(100), nullable=False)
    requestor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('users.user_id', ondelete='RESTRICT'),
        nullable=False
    )
    assigned_to_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('users.user_id', ondelete='SET NULL'),
        nullable=True
    )
    location_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('location.location_id', ondelete='RESTRICT'),
        nullable=False
    )
    request_date: Mapped[date] = mapped_column(Date, nullable=False)
    execution_date: Mapped[date | None] = mapped_column(Date, nullable=True)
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
        back_populates="maintenance_orders_requested",
        foreign_keys=[requestor_id]
    )
    assigned_to: Mapped["User | None"] = relationship(
        "User",
        back_populates="maintenance_orders_assigned",
        foreign_keys=[assigned_to_id]
    )
    location: Mapped["Location"] = relationship(
        "Location",
        back_populates="maintenance_orders"
    )
    materials: Mapped[list["MaintenanceOrderMaterial"]] = relationship(
        "MaintenanceOrderMaterial",
        back_populates="maintenance_order",
        cascade="all, delete-orphan"
    )
    
    def to_dict(self, include_details=True):
        """Convert model to dictionary"""
        data = {
            'maintenance_order_id': self.maintenance_order_id,
            'order_name': self.order_name,
            'short_description': self.short_description,
            'long_description': self.long_description,
            'equipment_name': self.equipment_name,
            'requestor_id': self.requestor_id,
            'assigned_to_id': self.assigned_to_id,
            'location_id': self.location_id,
            'request_date': self.request_date.isoformat() if self.request_date else None,
            'execution_date': self.execution_date.isoformat() if self.execution_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_details:
            if self.requestor:
                data['requestor_name'] = self.requestor.name
            
            if self.assigned_to:
                data['assigned_to_name'] = self.assigned_to.name
            
            if self.location:
                data['location_name'] = self.location.name
            
            if self.materials:
                data['materials'] = [
                    {
                        'material_id': m.material_id,
                        'material_code': m.material.internal_code if m.material else None,
                        'short_description': m.material.short_description if m.material else None,
                        'quantity_used': float(m.quantity_used)
                    }
                    for m in self.materials
                ]
        
        return data
    
    def __repr__(self):
        return f'<MaintenanceOrder {self.order_name} - {self.status}>'


class MaintenanceOrderMaterial(db.Model):
    """Junction table for MaintenanceOrder-Material relationship"""
    
    __tablename__ = 'maintenanceordermaterials'
    
    mo_material_id: Mapped[int] = mapped_column(primary_key=True)
    maintenance_order_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('maintenanceorders.maintenance_order_id', ondelete='CASCADE'),
        nullable=False
    )
    material_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('materials.material_id', ondelete='RESTRICT'),
        nullable=False
    )
    quantity_used: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )
    
    # Relationships
    maintenance_order: Mapped["MaintenanceOrder"] = relationship(
        "MaintenanceOrder",
        back_populates="materials"
    )
    material: Mapped["Material"] = relationship(
        "Material",
        back_populates="maintenance_order_materials"
    )
    
    def __repr__(self):
        return f'<MaintenanceOrderMaterial MO:{self.maintenance_order_id} Material:{self.material_id}>'

# Made with Bob
