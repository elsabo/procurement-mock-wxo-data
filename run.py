"""
CEMEX Procurement Management System - Application Entry Point
"""
from app import create_app
import os

# Create Flask application
app = create_app()

if __name__ == '__main__':
    # Get port from environment or use default
    port = int(os.getenv('PORT', 8080))
    
    # Run the application
    app.run(
        host='0.0.0.0',
        port=port,
        debug=True
    )

# Made with Bob
