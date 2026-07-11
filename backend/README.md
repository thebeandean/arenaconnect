# Arena Connect Backend

Python Flask backend for the Arena Connect esports gaming arena management system.

## Features

- **ggLeap API Integration**: Fetches real-time machine availability and user time data
- **RESTful API**: Clean REST endpoints for frontend consumption
- **Winston-Style Logging**: Comprehensive structured logging for monitoring and debugging
- **CORS Support**: Configured for React frontend integration
- **Operating Hours Control**: Automatic updates only during arena hours (12 PM - 11 PM)

## Setup

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

### Installation

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Create `.env` file from example:
```bash
cp .env.example .env
```

6. Edit `.env` and add your ggLeap API credentials

### Running the Server

Development mode:
```bash
python app.py
```

Production mode (with Gunicorn):
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Health Check
```
GET /api/health
```
Returns API status and timestamp.

### Get Lounge Machines
```
GET /api/machines/lounge
```
Returns array of machine objects in the Lounge area.

### Get Arena Machines
```
GET /api/machines/arena
```
Returns array of machine objects in the Arena area.

### Lookup User Time
```
GET /api/time/lookup/<user_id>
```
Returns remaining time for specified user ID.

## Project Structure

```
backend/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── services/
│   └── ggleap_service.py # ggLeap API integration
└── utils/
    └── logger.py         # Logging utility
```

## Configuration

All configuration is managed through environment variables in the `.env` file:

- `GGLEAP_API_KEY`: Your ggLeap API key (get from https://admin.ggleap.com Settings > API)
- `GGLEAP_API_URL`: ggLeap API base URL (default: https://admin.ggleap.com/api)
- `FLASK_PORT`: Port to run the server on (default: 5000)
- `LOG_LEVEL`: Logging verbosity (DEBUG, INFO, WARNING, ERROR)

**Note**: Your API key automatically determines your location - no separate location_id is needed!

## Logging

The backend uses a Winston-style logging system with:
- Colored console output for development
- JSON file output for production analysis
- Rotating log files (max 10MB, 5 backup files)
- Structured logging with metadata

Logs are stored in the `logs/` directory.

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black .
```

### Linting
```bash
flake8
```

## ggLeap API Integration

The backend is designed to integrate with the ggLeap API for:
- Real-time machine status monitoring
- User account time lookup
- Guest session management

Currently using mock data for development. Update `services/ggleap_service.py` with actual API calls once credentials are available.

## Notes

- API updates occur every 5 minutes during operating hours (12 PM - 11 PM)
- All timestamps are in UTC
- Logs include request tracking for debugging
- CORS is configured for the React frontend at `http://localhost:5173`

