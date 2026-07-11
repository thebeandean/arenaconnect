# Arena Connect

Real-time esports arena management dashboard with integrated ggLeap API. Single-page application displaying machine availability, event calendar, and user account management.

## Architecture

**Frontend**: React 18 + TypeScript + Vite  
**Backend**: Python Flask + ggLeap API integration  
**UI Framework**: shadcn/ui + Tailwind CSS  
**Theme**: UT Austin burnt orange (#bf5700) with light/dark mode

### Single-Page Design
- Continuous scroll navigation with smooth transitions
- Persistent machine status polling (no remounting)
- Reduced API calls through unified component lifecycle

## Features

### 1. Available Machines (Real-Time)
- Live machine status from ggLeap API
- Separate views for Lounge (11 stations) and Arena (48 stations)
- Auto-refresh every 5 minutes during operating hours (12 PM - 11 PM)
- Visual status indicators with hover tooltips

### 2. Calendar
- Embedded Google Calendar for events and tournaments
- Central timezone (America/Chicago)
- Responsive iframe container

### 3. Time & Reservations
- User account time lookup via ggLeap
- External links for purchasing time and making reservations
- Real-time validation and error handling

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- ggLeap API key ([get here](https://admin.ggleap.com/settings))

### Installation

```bash
# Backend setup
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env   # Configure API keys

# Frontend setup
cd arena-connect
npm install
```

### Configuration

**Backend** (`backend/.env`):
```env
GGLEAP_API_KEY=your_api_key_here
GGLEAP_API_URL=https://api.ggleap.com/beta
FLASK_PORT=5000
```

**Frontend** (hardcoded, modify if backend port changes):
- API calls point to `http://localhost:5000`
- Dev server runs on `http://localhost:8080`

### Running

**Option 1: Manual**
```bash
# Terminal 1 - Backend
cd backend
python app.py

# Terminal 2 - Frontend
cd arena-connect
npm run dev
```

**Option 2: Convenience Scripts**
```bash
.\start-backend.bat   # or .sh
.\start-frontend.bat  # or .sh
```

Access at: **http://localhost:8080**

## API Endpoints

### Backend (`http://localhost:5000`)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API health check |
| `/api/health` | GET | System status |
| `/api/machines/lounge` | GET | Lounge machine status |
| `/api/machines/arena` | GET | Arena machine status |
| `/api/time/lookup/<user_id>` | GET | User time balance |

### ggLeap Integration

**Authentication**: Two-step JWT process
1. POST `/authorization/public-api/auth` with API key → JWT token
2. Use JWT in `Authorization: Bearer <token>` header for requests

**Auto-Retry**: Backend automatically refreshes JWT on 401 errors

**Endpoints Used**:
- `/machines/get-all` - Machine status
- `/users/user-details` - User UUID lookup
- `/coins/balance` - User time balance

## Project Structure

```
ALEwebsite2/
├── arena-connect/          # Frontend (React + TypeScript)
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   │   ├── Header.tsx  # Navigation with smooth scrolling
│   │   │   ├── Footer.tsx  # Site footer
│   │   │   ├── MachineMap.tsx    # Machine status visualization
│   │   │   └── StatusKey.tsx     # Legend for machine status
│   │   ├── pages/
│   │   │   └── Home.tsx    # Main single-page component
│   │   ├── services/
│   │   │   └── api.ts      # Backend API client (unused currently)
│   │   └── App.tsx         # Root component
│   └── package.json
│
├── backend/                # Backend (Python Flask)
│   ├── app.py             # Flask application & routes
│   ├── config.py          # Environment configuration
│   ├── services/
│   │   └── ggleap_service.py  # ggLeap API client
│   ├── utils/
│   │   └── logger.py      # Winston-style logging
│   ├── logs/              # Application logs
│   └── requirements.txt
│
└── logs/                  # Shared log directory
```

## Key Components

### Frontend

**`Home.tsx`** - Main page component
- Combines all three sections with unique IDs (`#machines`, `#calendar`, `#reservations`)
- Machine polling lifecycle managed in single `useEffect`
- Handles user lookup state and validation

**`Header.tsx`** - Navigation bar
- Smooth scroll to sections with offset for sticky header
- Active section detection via scroll position
- Light/dark mode toggle

**`MachineMap.tsx`** - Machine visualization
- Fixed layout positions (x, y percentages)
- Supports PC (circle) and TV (rectangle) types
- Color-coded availability status

### Backend

**`ggleap_service.py`** - ggLeap API client
- JWT authentication with auto-refresh
- Machine status mapping to fixed frontend layout
- Two-step user time lookup (UUID → balance)
- Comprehensive error handling and logging

**`app.py`** - Flask routes
- CORS configuration for `localhost:8080` and `localhost:5173`
- RESTful endpoints for machine status and user lookup
- Winston-style logging for all requests

## Development

### Machine Mapping

Frontend IDs map to ggLeap machine names:
- **Lounge**: `LOUNGE-{id}` (1-10) + `tv1`
- **Arena**: `Aura-A-{id}` (1-48) + `tv2-tv5`

Pattern matching in `ggleap_service.py`:
```python
def _get_lounge_pattern(frontend_id):
    if frontend_id.startswith('tv'):
        return 'TV'  # Matches any ggLeap TV
    return f'LOUNGE-{frontend_id}'

def _get_arena_pattern(frontend_id):
    if frontend_id.startswith('tv'):
        return 'TV'
    return f'Aura-A-{int(frontend_id) - 10}'
```

### Operating Hours

Machine status updates only occur between **12 PM - 11 PM** daily.  
Outside these hours, polling is skipped (check console logs).

### User Time Lookup

**Two-step process**:
1. `GET /users/user-details?username={user_id}` → Extract `Uuid`
2. `GET /coins/balance?UserUuid={uuid}` → Get `Balance` (in minutes)

**Note**: The `TimeRemaining` field in user-details is unreliable (always 0).

## Logging

**Winston-style logging** with log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL).

**Backend logs**: `backend/logs/ggleap.log` and `backend/logs/app.log`  
**Frontend logs**: Browser console

Example log format:
```
2025-11-13 14:22:50,123 - INFO - ggleap_service - Looking up time for user: abc1234
2025-11-13 14:22:51,456 - INFO - ggleap_service - User abc1234 has 3h 45m remaining
```

## Troubleshooting

### Common Issues

**1. CORS Errors**
- Ensure backend allows frontend origin in `app.py`:
  ```python
  CORS(app, resources={r"/api/*": {"origins": ["http://localhost:8080", ...]}})
  ```

**2. 401 Unauthorized**
- Check `GGLEAP_API_KEY` in `.env`
- Verify API key at https://admin.ggleap.com/settings
- Check `backend/logs/ggleap.log` for JWT refresh attempts

**3. User Time Shows 0h 0m**
- ggLeap API sometimes has delays (up to 5 minutes)
- Check `ggleap.log` for raw API responses
- Verify user has actual balance in ggLeap admin panel

**4. Machines Always Green**
- Confirm within operating hours (12 PM - 11 PM)
- Check backend logs for API call success
- Verify machine name mapping in `ggleap_service.py`

**5. Frontend Not Loading**
- Clear browser cache
- Check console for errors
- Restart dev server: `npm run dev`

### Debug Commands

```bash
# Check running processes
Get-Process -Name "python*","node*"

# Test backend health
Invoke-RestMethod http://localhost:5000/api/health

# View recent logs
Get-Content backend/logs/ggleap.log -Tail 50

# Check frontend build
cd arena-connect && npm run build
```

## Production Deployment

### Environment Variables
- Set `FLASK_ENV=production` and `FLASK_DEBUG=False`
- Generate secure `SECRET_KEY`
- Configure proper CORS origins
- Set `LOG_LEVEL=WARNING`

### Build Frontend
```bash
cd arena-connect
npm run build
# Output: dist/
```

### Backend
Use a production WSGI server:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Serve Frontend
- Use Nginx/Apache to serve `arena-connect/dist/`
- Configure reverse proxy to backend
- Enable HTTPS with valid certificates

## External Links

- ggLeap Admin: https://admin.ggleap.com
- ggLeap API Docs: https://admin.ggleap.com/public-api-documentation
- Google Calendar: https://calendar.google.com

## License

Private project for arena management. All rights reserved.
