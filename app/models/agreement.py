"""
Agreement model - Represents agreements between locations and materials/services
"""
from datetime import datetime, date
from sqlalchemy import String, Integer, ForeignKey, DateTime, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import db


class Agreement(db.Model):
    """Agreement model for location-material-service agreements"""
    
    __tablename__ = 'agreements'
    
    agreement_id: Mapped[int] = mapped_column(primary_key=True)
    location_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('location.location_id', ondelete='RESTRICT'),
        nullable=False
    )
    agreement_name: Mapped[str] = mapped_column(String(100), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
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
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    location: Mapped["Location"] = relationship(
        "Location",
        back_populates="agreements"
    )
    agreement_materials: Mapped[list["AgreementMaterial"]] = relationship(
        "AgreementMaterial",
        back_populates="agreement",
        cascade="all, delete-orphan"
    )
    agreement_services: Mapped[list["AgreementService"]] = relationship(
        "AgreementService",
        back_populates="agreement",
        cascade="all, delete-orphan"
    )
    
    def to_dict(self, include_details=True):
        """Convert model to dictionary"""
        data = {
            'agreement_id': self.agreement_id,
            'location_id': self.location_id,
            'agreement_name': self.agreement_name,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_details:
            if self.location:
                data['location_name'] = self.location.name
            
            if self.agreement_materials:
                data['materials'] = [am.material_id for am in self.agreement_materials]
            
            if self.agreement_services:
                data['services'] = [as_.service_id for as_ in self.agreement_services]
        
        return data
    
    def __repr__(self):
        return f'<Agreement {self.agreement_name} - {self.status}>'


class AgreementMaterial(db.Model):
    """Junction table for Agreement-Material relationship"""
    
    __tablename__ = 'agreementmaterials'
    
    agreement_material_id: Mapped[int] = mapped_column(primary_key=True)
    agreement_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('agreements.agreement_id', ondelete='CASCADE'),
        nullable=False
    )
    material_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('materials.material_id', ondelete='CASCADE'),
        nullable=False
    )
    
    # Relationships
    agreement: Mapped["Agreement"] = relationship(
        "Agreement",
        back_populates="agreement_materials"
    )
    material: Mapped["Material"] = relationship(
        "Material",
        back_populates="agreement_materials"
    )
    
    def __repr__(self):
        return f'<AgreementMaterial Agreement:{self.agreement_id} Material:{self.material_id}>'


class AgreementService(db.Model):
    """Junction table for Agreement-Service relationship"""
    
    __tablename__ = 'agreementservices'
    
    agreement_service_id: Mapped[int] = mapped_column(primary_key=True)
    agreement_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('agreements.agreement_id', ondelete='CASCADE'),
        nullable=False
    )
    service_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('services.service_id', ondelete='CASCADE'),
        nullable=False
    )
    
    # Relationships
    agreement: Mapped["Agreement"] = relationship(
        "Agreement",
        back_populates="agreement_services"
    )
    service: Mapped["Service"] = relationship(
        "Service",
        back_populates="agreement_services"
    )
    
    def __repr__(self):
        return f'<AgreementService Agreement:{self.agreement_id} Service:{self.service_id}>'

# Made with Bob
