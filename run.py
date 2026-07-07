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
    
    # Determine if we're in development or production
    flask_env = os.getenv('FLASK_ENV', 'production')
    debug_mode = flask_env == 'development'
    
    # Run the application
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug_mode
    )

# Built by Sabo with the help of Bob 
