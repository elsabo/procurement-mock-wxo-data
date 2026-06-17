"""
Database connection and session management for CEMEX Procurement System
"""
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all models"""
    pass


# Initialize SQLAlchemy with custom base
db = SQLAlchemy(model_class=Base)


def init_db(app):
    """
    Initialize database with Flask app
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    
    with app.app_context():
        # Import all models to ensure they are registered
        from app.models import (
            user, vendor, material, service, inventory,
            location, maintenance_order, purchase_order,
            voucher, agreement
        )
        
        # Create all tables (if they don't exist)
        # Note: In production, use migrations instead
        db.create_all()


def get_db():
    """Get database instance"""
    return db

# Made with Bob
