"""
CEMEX Procurement Management System - Flask Application Factory
"""
from flask import Flask, jsonify
from flask_cors import CORS
from app.database import db, init_db
from app.config import config
import os


def create_app(config_name=None):
    """
    Create and configure the Flask application
    
    Args:
        config_name: Configuration name (development, production, testing)
        
    Returns:
        Flask application instance
    """
    # Create Flask app
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    # Instantiate the config class and load it
    config_instance = config[config_name]()
    app.config.from_object(config_instance)
    
    # Initialize extensions
    CORS(app)
    
    # Initialize database
    init_db(app)
    
    # Register blueprints (routes will be added here)
    # TODO: Import and register route blueprints when they are created
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'service': 'CEMEX Procurement System',
            'version': '1.0.0'
        })
    
    # Root endpoint
    @app.route('/')
    def index():
        """Root endpoint with API information"""
        return jsonify({
            'service': 'CEMEX Procurement Management System',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'health': '/health',
                'api': '/api'
            },
            'documentation': 'See README.md for API documentation'
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors"""
        return jsonify({
            'success': False,
            'error': 'Resource not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors"""
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500
    
    return app

# Made with Bob
