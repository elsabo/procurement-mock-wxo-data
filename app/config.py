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
    
    # Database settings - IBM DB2
    # Support both DB2_* and DB_* environment variable names for flexibility
    DB2_HOSTNAME = os.getenv('DB2_HOST', os.getenv('DB_HOST', 'localhost'))
    DB2_PORT = os.getenv('DB2_PORT', os.getenv('DB_PORT', '50000'))
    DB2_DATABASE = os.getenv('DB2_DATABASE', os.getenv('DB_NAME', 'cxprocdb'))
    DB2_USERNAME = os.getenv('DB2_USER', os.getenv('DB_USER', 'db2inst1'))
    DB2_PASSWORD = os.getenv('DB2_PASSWORD', os.getenv('DB_PASSWORD', ''))
    DB2_PROTOCOL = os.getenv('DB2_PROTOCOL', 'TCPIP')
    DB2_SECURITY = os.getenv('DB2_SECURITY', '')  # Set to 'SSL' for production
    
    # SQLAlchemy settings
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False

    # Connection pool tuning.
    # Db2 Lite (free tier) caps total concurrent connections at 15, and EACH
    # gunicorn worker process keeps its own pool. So the real budget is:
    #     gunicorn workers * (pool_size + max_overflow)  <  15
    # Defaults below (2+2 per worker) pair with 2 workers => max 8 connections,
    # leaving headroom for dev/admin sessions. Override via env to tune.
    #   pool_pre_ping: drop dead connections (the SaaS closes idle/SSL conns)
    #   pool_recycle:  proactively recycle before the server times them out
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': int(os.getenv('DB_POOL_SIZE', '2')),
        'max_overflow': int(os.getenv('DB_MAX_OVERFLOW', '2')),
        'pool_timeout': int(os.getenv('DB_POOL_TIMEOUT', '30')),
        'pool_recycle': int(os.getenv('DB_POOL_RECYCLE', '300')),
        'pool_pre_ping': True,
    }

    # Build DB2 connection string
    def __init__(self):
        """Initialize config and build database URI"""
        super().__init__()
        
        # Build connection string based on security setting
        if self.DB2_SECURITY == 'SSL':
            # Production DB2 SaaS with SSL
            self.SQLALCHEMY_DATABASE_URI = (
                f"db2+ibm_db://{self.DB2_USERNAME}:{self.DB2_PASSWORD}"
                f"@{self.DB2_HOSTNAME}:{self.DB2_PORT}/{self.DB2_DATABASE}"
                f";PROTOCOL={self.DB2_PROTOCOL};SECURITY={self.DB2_SECURITY};"
            )
        else:
            # Local DB2 container without SSL
            self.SQLALCHEMY_DATABASE_URI = (
                f"db2+ibm_db://{self.DB2_USERNAME}:{self.DB2_PASSWORD}"
                f"@{self.DB2_HOSTNAME}:{self.DB2_PORT}/{self.DB2_DATABASE}"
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

# Built by Sabo with the help of Bob 
