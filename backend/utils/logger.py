"""
Logging utility module for Arena Connect backend.

Provides Winston-style structured logging with multiple output formats
and log levels for comprehensive application monitoring.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
import json
from datetime import datetime
import os


class JSONFormatter(logging.Formatter):
    """
    Custom formatter that outputs logs in JSON format.
    
    Provides structured logging similar to Winston's JSON transport,
    making logs easier to parse and analyze programmatically.
    """
    
    def format(self, record):
        """
        Format log record as JSON string.
        
        Args:
            record: LogRecord instance containing log information
            
        Returns:
            str: JSON-formatted log entry
        """
        log_data = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        # Add custom fields if present
        if hasattr(record, 'extra_fields'):
            log_data.update(record.extra_fields)
        
        return json.dumps(log_data)


class ColoredConsoleFormatter(logging.Formatter):
    """
    Formatter that adds colors to console output for better readability.
    
    Uses ANSI color codes to differentiate log levels visually.
    """
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset color
    }
    
    def format(self, record):
        """
        Format log record with color coding.
        
        Args:
            record: LogRecord instance containing log information
            
        Returns:
            str: Colored log entry
        """
        color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']
        
        # Format timestamp
        timestamp = datetime.fromtimestamp(record.created).strftime('%Y-%m-%d %H:%M:%S')
        
        # Build colored log message
        log_msg = f"{color}[{record.levelname}]{reset} {timestamp} - {record.name} - {record.getMessage()}"
        
        # Add exception info if present
        if record.exc_info:
            log_msg += f"\n{self.formatException(record.exc_info)}"
        
        return log_msg


def setup_logger(name: str, log_file: str = None, level: str = 'INFO') -> logging.Logger:
    """
    Set up a logger with both file and console handlers.
    
    Creates a Winston-style logger with:
    - JSON file output for structured logging
    - Colored console output for development
    - Rotating file handler to prevent log files from growing too large
    
    Args:
        name (str): Name of the logger (typically module name)
        log_file (str): Path to log file (optional)
        level (str): Minimum log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        logging.Logger: Configured logger instance
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    
    # Prevent duplicate handlers if logger already exists
    if logger.handlers:
        return logger
    
    # Console handler with colored output
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(ColoredConsoleFormatter())
    logger.addHandler(console_handler)
    
    # File handler with JSON output (if log file specified)
    if log_file:
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Rotating file handler to prevent huge log files
        # Max size: 10MB, Keep 5 backup files
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=5
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(JSONFormatter())
        logger.addHandler(file_handler)
    
    return logger


def log_api_call(logger: logging.Logger, endpoint: str, method: str, status_code: int, duration_ms: float):
    """
    Log API call details in a structured format.
    
    Helper function to log API requests with consistent formatting
    across the application.
    
    Args:
        logger: Logger instance to use
        endpoint: API endpoint path
        method: HTTP method
        status_code: Response status code
        duration_ms: Request duration in milliseconds
    """
    logger.info(f'API call: {method} {endpoint}', extra={
        'extra_fields': {
            'api_endpoint': endpoint,
            'http_method': method,
            'status_code': status_code,
            'duration_ms': round(duration_ms, 2),
            'type': 'api_call'
        }
    })

