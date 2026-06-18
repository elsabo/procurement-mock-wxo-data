"""
Configuration settings for CEMEX Procurement Management System
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # Database settings - MySQL
    # Support both MYSQL_* and DB_* environment variable names
    MYSQL_HOSTNAME = os.getenv('DB_HOST', os.getenv('MYSQL_HOSTNAME', 'localhost'))
    MYSQL_PORT = os.getenv('DB_PORT', os.getenv('MYSQL_PORT', '3306'))
    MYSQL_DATABASE = os.getenv('DB_NAME', os.getenv('MYSQL_DATABASE', 'cx_procurement'))
    MYSQL_USERNAME = os.getenv('DB_USER', os.getenv('MYSQL_USERNAME', 'root'))
    MYSQL_PASSWORD = os.getenv('DB_PASSWORD', os.getenv('MYSQL_PASSWORD', ''))
    
    # SQLAlchemy settings
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # Build MySQL connection string
    def __init__(self):
        """Initialize config and build database URI"""
        super().__init__()
        self.SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{self.MYSQL_USERNAME}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOSTNAME}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
            f"?charset=utf8mb4"
        )
    
    # CORS settings
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    
    # Pagination
    DEFAULT_PAGE_SIZE = 50
    MAX_PAGE_SIZE = 100
    
    # QR Code settings
    QR_CODE_VERSION = 1
    QR_CODE_BOX_SIZE = 10
    QR_CODE_BORDER = 4


class DevelopmentConfig(Config):
    """Development configuration"""
    def __init__(self):
        super().__init__()
        self.DEBUG = True
        self.SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    """Production configuration"""
    def __init__(self):
        super().__init__()
        self.DEBUG = False
        self.SQLALCHEMY_ECHO = False


class TestingConfig(Config):
    """Testing configuration"""
    def __init__(self):
        super().__init__()
        self.TESTING = True
        self.DEBUG = True


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config():
    """Get configuration based on environment"""
    env = os.getenv('FLASK_ENV', 'development')
    return config.get(env, config['default'])

# Made with Bob
