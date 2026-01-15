"""
Configuration settings for Image Upload API
Optimized for AI Training Data Storage - Maximum Data Integrity
"""
import os
from pathlib import Path


class Config:
    """Base configuration - AI Training Data Storage"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'True') == 'True'
    HOST = os.environ.get('FLASK_HOST', '0.0.0.0')
    PORT = int(os.environ.get('FLASK_PORT', 5000))
    
    # File upload settings - Increased for high-resolution AI training images
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max upload size for high-quality images
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or os.path.join(os.getcwd(), 'uploads')
    
    # Base URL for serving images
    # In production, this should be your CDN or server URL
    BASE_URL = os.environ.get('BASE_URL') or f'http://localhost:{PORT}/uploads'
    
    # Image processing settings - AI Training optimization
    # Only resize if dimension exceeds this value (preserve quality)
    IMAGE_MAX_DIMENSION = int(os.environ.get('IMAGE_MAX_DIMENSION', 2048))
    
    # Lossless storage format: 'PNG' or 'WEBP_LOSSLESS'
    IMAGE_OUTPUT_FORMAT = os.environ.get('IMAGE_OUTPUT_FORMAT', 'PNG')
    
    # PNG compression level (0-9): 6 is good balance between size and speed
    # Higher = smaller file but slower processing
    PNG_COMPRESSION_LEVEL = int(os.environ.get('PNG_COMPRESSION_LEVEL', 6))
    
    # WebP lossless quality (always 100 for lossless mode)
    WEBP_LOSSLESS_QUALITY = 100
    
    # Allowed file extensions
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp', 'bmp', 'tiff', 'tif'}
    ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png', 'image/webp', 'image/bmp', 'image/tiff'}
    
    # CORS settings
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')


class DevelopmentConfig(Config):
    """Development environment configuration - AI Training"""
    DEBUG = True
    TESTING = False
    # Use PNG in development for consistency
    IMAGE_OUTPUT_FORMAT = 'PNG'


class ProductionConfig(Config):
    """Production environment configuration - AI Training"""
    DEBUG = False
    TESTING = False
    
    # In production, use environment variables for sensitive data
    SECRET_KEY = os.environ.get('SECRET_KEY')
    
    # Production should use HTTPS
    BASE_URL = os.environ.get('BASE_URL') or 'https://api.yourdomain.com/uploads'
    
    # Tighter CORS in production
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '').split(',')
    
    # Production logging
    LOG_LEVEL = 'WARNING'
    
    # Consider WebP lossless for better compression in production
    # while maintaining 100% data integrity
    IMAGE_OUTPUT_FORMAT = os.environ.get('IMAGE_OUTPUT_FORMAT', 'WEBP_LOSSLESS')


class TestingConfig(Config):
    """Testing environment configuration"""
    TESTING = True
    DEBUG = True
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'test_uploads')


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(env=None):
    """Get configuration based on environment"""
    if env is None:
        env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
