"""
Main Flask application for Arena Connect backend.

This module handles all API endpoints for:
- Machine availability status (from ggLeap API)
- User time lookup (from ggLeap API)
- Real-time status updates during arena operating hours

Author: Arena Connect Team
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import logging
from config import Config
from services.ggleap_service import GGLeapService
from utils.logger import setup_logger

# Initialize Flask application
app = Flask(__name__)
app.config.from_object(Config)

# Enable CORS for React frontend
# Allow both development ports (5173 for standard Vite, 8080 for this project)
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:5173", "http://localhost:8080", "http://127.0.0.1:8080"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }
})

# Setup Winston-style logging
logger = setup_logger('arena_connect', 'logs/app.log')

# Initialize ggLeap service
ggleap_service = GGLeapService()


@app.before_request
def log_request_info():
    """Log incoming request details for debugging and monitoring."""
    logger.info(f'Request: {request.method} {request.path}', extra={
        'endpoint': request.endpoint,
        'method': request.method,
        'path': request.path,
        'remote_addr': request.remote_addr
    })


@app.after_request
def log_response_info(response):
    """Log outgoing response details for monitoring."""
    logger.info(f'Response: {response.status_code}', extra={
        'status_code': response.status_code,
        'content_type': response.content_type
    })
    return response


@app.route('/', methods=['GET'])
def root():
    """
    Root endpoint - provides API information.
    
    This is NOT the website! The website runs on port 5173.
    This is just the backend API server.
    """
    return jsonify({
        'message': 'Arena Connect API Server',
        'status': 'running',
        'version': '1.0.0',
        'note': 'This is the backend API. To access the website, go to http://localhost:5173',
        'available_endpoints': {
            'health': '/api/health',
            'lounge_machines': '/api/machines/lounge',
            'arena_machines': '/api/machines/arena',
            'user_time_lookup': '/api/time/lookup/{userId}'
        },
        'documentation': 'https://admin.ggleap.com/public-api-documentation'
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint to verify API is running.
    
    Returns:
        JSON response with status and timestamp
    """
    logger.debug('Health check endpoint accessed')
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'Arena Connect API'
    })


@app.route('/api/machines/lounge', methods=['GET'])
def get_lounge_machines():
    """
    Fetch all machine statuses in the Lounge area.
    
    This endpoint queries the ggLeap API for current machine availability
    and returns formatted data for frontend display.
    
    Returns:
        JSON array of machine objects with id, type, position, and hasGuest status
    """
    try:
        logger.info('Fetching lounge machine statuses')
        
        # Check if within operating hours (12 PM - 11 PM)
        current_hour = datetime.now().hour
        if current_hour < 12 or current_hour >= 23:
            logger.warning(f'Request outside operating hours: {current_hour}:00')
        
        # Get machine data from ggLeap API
        machines = ggleap_service.get_lounge_machines()
        
        logger.info(f'Successfully retrieved {len(machines)} lounge machines')
        return jsonify(machines)
        
    except Exception as e:
        logger.error(f'Error fetching lounge machines: {str(e)}', exc_info=True)
        return jsonify({'error': 'Failed to fetch machine data'}), 500


@app.route('/api/machines/arena', methods=['GET'])
def get_arena_machines():
    """
    Fetch all machine statuses in the Arena area.
    
    This endpoint queries the ggLeap API for current machine availability
    and returns formatted data for frontend display.
    
    Returns:
        JSON array of machine objects with id, type, position, and hasGuest status
    """
    try:
        logger.info('Fetching arena machine statuses')
        
        # Check if within operating hours (12 PM - 11 PM)
        current_hour = datetime.now().hour
        if current_hour < 12 or current_hour >= 23:
            logger.warning(f'Request outside operating hours: {current_hour}:00')
        
        # Get machine data from ggLeap API
        machines = ggleap_service.get_arena_machines()
        
        logger.info(f'Successfully retrieved {len(machines)} arena machines')
        return jsonify(machines)
        
    except Exception as e:
        logger.error(f'Error fetching arena machines: {str(e)}', exc_info=True)
        return jsonify({'error': 'Failed to fetch machine data'}), 500


@app.route('/api/time/lookup/<user_id>', methods=['GET'])
def lookup_time(user_id):
    """
    Look up remaining time for a specific user ID.
    
    This endpoint queries the ggLeap API to retrieve the amount of
    time remaining on a user's account.
    
    Args:
        user_id (str): The user's unique identifier
        
    Returns:
        JSON object with hours and minutes remaining
    """
    try:
        logger.info(f'Looking up time for user ID: {user_id}')
        
        # Validate user ID format
        if not user_id or len(user_id) < 3:
            logger.warning(f'Invalid user ID format: {user_id}')
            return jsonify({'error': 'Invalid user ID format'}), 400
        
        # Query ggLeap API for user time
        time_data = ggleap_service.get_user_time(user_id)
        
        if time_data is None:
            logger.warning(f'User ID not found: {user_id}')
            return jsonify({'error': 'User ID not found'}), 404
        
        logger.info(f'Successfully retrieved time for user {user_id}: {time_data["hours"]}h {time_data["minutes"]}m')
        return jsonify(time_data)
        
    except Exception as e:
        logger.error(f'Error looking up time for user {user_id}: {str(e)}', exc_info=True)
        return jsonify({'error': 'Failed to lookup user time'}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors with JSON response."""
    logger.warning(f'404 error: {request.path}')
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors with JSON response."""
    logger.error(f'500 error: {str(error)}', exc_info=True)
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info('Starting Arena Connect API server')
    logger.info(f'Environment: {Config.ENV}')
    logger.info(f'Debug mode: {Config.DEBUG}')
    
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )

