"""
Voucher model - Represents vouchers for inventory items
"""
from datetime import datetime, date
from sqlalchemy import String, Integer, ForeignKey, DateTime, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


class Voucher(db.Model):
    """Voucher model for inventory vouchers with QR codes"""
    
    __tablename__ = 'vouchers'
    
    voucher_id: Mapped[int] = mapped_column(primary_key=True)
    inventory_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('inventory.inventory_id', ondelete='RESTRICT'),
        nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('users.user_id', ondelete='RESTRICT'),
        nullable=False
    )
    qr_code: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )
    issue_date: Mapped[date] = mapped_column(Date, nullable=False)
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default='Active'
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    inventory: Mapped["Inventory"] = relationship(
        "Inventory",
        back_populates="vouchers"
    )
    user: Mapped["User"] = relationship(
        "User",
        back_populates="vouchers"
    )
    
    def to_dict(self, include_details=True):
        """Convert model to dictionary"""
        data = {
            'voucher_id': self.voucher_id,
            'inventory_id': self.inventory_id,
            'user_id': self.user_id,
            'qr_code': self.qr_code,
            'issue_date': self.issue_date.isoformat() if self.issue_date else None,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        
        if include_details:
            if self.inventory and self.inventory.material:
                data['material_code'] = self.inventory.material.internal_code
                data['material_name'] = self.inventory.material.short_description
            
            if self.user:
                data['user_name'] = self.user.name
            
            # Check if expired
            if self.expiry_date and self.expiry_date < date.today():
                data['is_expired'] = True
            else:
                data['is_expired'] = False
        
        return data
    
    def __repr__(self):
        return f'<Voucher {self.qr_code} - {self.status}>'

# Built by Sabo with the help of Bob 
