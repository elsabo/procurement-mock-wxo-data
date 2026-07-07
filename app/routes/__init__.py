"""
Routes package - API endpoints for CEMEX Procurement System
"""

# Import only the route blueprints that exist
from app.routes.locations import locations_bp

__all__ = [
    'locations_bp',
]

# Built by Sabo with the help of Bob 
