"""
Configuration settings for Arena Connect backend.

Contains all environment variables, API keys, and configuration
parameters needed for the application to run.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Main configuration class for Flask application."""
    
    # Flask Configuration
    ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'
    HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    PORT = int(os.getenv('FLASK_PORT', 5000))
    
    # Frontend Configuration
    FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:5173')
    
    # ggLeap API Configuration
    # API URL - actual ggLeap API base URL (https://api.ggleap.com/beta)
    GGLEAP_API_URL = os.getenv('GGLEAP_API_URL', 'https://api.ggleap.com/beta')
    # API Key - get this from https://admin.ggleap.com Settings > API
    GGLEAP_API_KEY = os.getenv('GGLEAP_API_KEY', '')
    # Note: Location is determined by your API key, no separate location_id needed
    
    # Operating Hours (24-hour format)
    OPERATING_HOUR_START = 12  # 12 PM
    OPERATING_HOUR_END = 23    # 11 PM
    
    # Update Interval (in seconds)
    UPDATE_INTERVAL = 300  # 5 minutes
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/app.log')
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

