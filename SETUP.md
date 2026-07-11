# Quick Setup Guide

## Prerequisites

- **Python 3.8+** (check: `python --version`)
- **Node.js 16+** (check: `node --version`)
- **ggLeap API Key** from https://admin.ggleap.com/settings

## Installation (5 minutes)

### 1. Clone & Navigate
```bash
cd ALEwebsite2
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GGLEAP_API_KEY
```

### 3. Frontend Setup
```bash
cd ../arena-connect
npm install
```

## Configuration

### Backend `.env` (Required)
```env
GGLEAP_API_KEY=your_actual_api_key_here
GGLEAP_API_URL=https://api.ggleap.com/beta
FLASK_PORT=5000
```

### Get Your API Key
1. Go to https://admin.ggleap.com/settings
2. Navigate to **Settings > API**
3. Copy your API key
4. Paste into `backend/.env`

### Google Calendar (Optional)
Update calendar ID in `arena-connect/src/pages/Home.tsx`:
```typescript
const calendarEmbedUrl = "https://calendar.google.com/calendar/embed?src=YOUR_CALENDAR_ID";
```

## Running the Application

### Option 1: Convenience Scripts (Recommended)
```bash
# From project root
.\start-backend.bat    # Windows
.\start-backend.sh     # macOS/Linux

# In a new terminal
.\start-frontend.bat   # Windows
.\start-frontend.sh    # macOS/Linux
```

### Option 2: Manual
```bash
# Terminal 1 - Backend
cd backend
venv\Scripts\activate  # Windows: venv\Scripts\activate
python app.py

# Terminal 2 - Frontend
cd arena-connect
npm run dev
```

## Verify Installation

### Check Both Servers Running
```bash
# Backend health check
curl http://localhost:5000/api/health

# Frontend check (should see HTML)
curl http://localhost:8080
```

### Access the Website
Open browser: **http://localhost:8080**

## First-Time Usage

1. **View Machines**: Should see Lounge and Arena maps (may be all green if outside operating hours)
2. **Check Console**: Open DevTools (F12) → Console tab → should see "Fetching machine status" logs
3. **Test User Lookup**: Scroll to "Time & Reservations" → enter a test user ID → click "Look up time"
4. **Calendar**: Should display embedded Google Calendar

## Troubleshooting

### Backend Won't Start
```bash
# Check if port 5000 is in use
netstat -ano | findstr :5000  # Windows
lsof -i :5000                 # macOS/Linux

# Kill process if needed
taskkill /PID <PID> /F        # Windows
kill -9 <PID>                 # macOS/Linux
```

### Frontend Won't Start
```bash
# Clear node_modules and reinstall
cd arena-connect
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### API Key Invalid
- Verify key in `.env` has no quotes or extra spaces
- Check key is active at https://admin.ggleap.com/settings
- Restart backend after updating `.env`

### CORS Errors
- Ensure backend is running first
- Check backend logs: `cat backend/logs/app.log`
- Verify frontend URL in browser matches expected port (8080)

### User Time Shows 0h 0m
- ggLeap may have data sync delays (up to 5 minutes)
- Check `backend/logs/ggleap.log` for raw API responses
- Verify user exists in ggLeap admin panel

## Development Workflow

### Make Code Changes
1. **Frontend**: Vite hot-reloads automatically (save file → instant update)
2. **Backend**: Restart `python app.py` to see changes

### View Logs
```bash
# Real-time backend logs
tail -f backend/logs/ggleap.log  # macOS/Linux
Get-Content backend/logs/ggleap.log -Wait  # Windows PowerShell

# Frontend logs: Browser DevTools Console (F12)
```

### Test API Directly
```bash
# Machine status
curl http://localhost:5000/api/machines/lounge

# User lookup
curl http://localhost:5000/api/time/lookup/abc1234
```

## Operating Hours

Machine status updates **only between 12 PM - 11 PM** daily.  
Outside these hours, API calls are skipped to reduce load.

## Next Steps

- Read `README.md` for full documentation
- Review `ARCHITECTURE.md` for system design
- Check `backend/logs/` for detailed debugging
- Customize machine layouts in `Home.tsx` if needed

## Support

**ggLeap Issues**: https://admin.ggleap.com/support  
**Project Issues**: Check logs in `backend/logs/`

