# Architecture Documentation

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        User Browser                         │
│                    http://localhost:8080                    │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ HTTP Requests
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                   Frontend (React + Vite)                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              App.tsx (Root)                          │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │  Header.tsx (Smooth Scroll Navigation)         │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │         Home.tsx (Single Page)                 │ │  │
│  │  │  ┌──────────────────────────────────────────┐ │ │  │
│  │  │  │ Section 1: Available Machines            │ │ │  │
│  │  │  │  - MachineMap.tsx (Lounge)               │ │ │  │
│  │  │  │  - MachineMap.tsx (Arena)                │ │ │  │
│  │  │  │  - StatusKey.tsx                         │ │ │  │
│  │  │  │  - Polling: Every 5 min (12PM-11PM)      │ │ │  │
│  │  │  └──────────────────────────────────────────┘ │ │  │
│  │  │  ┌──────────────────────────────────────────┐ │ │  │
│  │  │  │ Section 2: Calendar                      │ │ │  │
│  │  │  │  - Google Calendar iframe                │ │ │  │
│  │  │  └──────────────────────────────────────────┘ │ │  │
│  │  │  ┌──────────────────────────────────────────┐ │ │  │
│  │  │  │ Section 3: Time & Reservations           │ │ │  │
│  │  │  │  - User time lookup                      │ │ │  │
│  │  │  │  - External action buttons               │ │ │  │
│  │  │  └──────────────────────────────────────────┘ │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │  Footer.tsx                                    │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ REST API calls
                      │ http://localhost:5000/api/*
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                Backend (Flask + Python)                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  app.py (Flask Routes + CORS)                        │  │
│  │    /api/machines/lounge                              │  │
│  │    /api/machines/arena                               │  │
│  │    /api/time/lookup/<user_id>                        │  │
│  └───────────────────┬──────────────────────────────────┘  │
│                      │                                      │
│  ┌───────────────────▼──────────────────────────────────┐  │
│  │  ggleap_service.py (API Client)                      │  │
│  │    - JWT authentication with auto-retry              │  │
│  │    - Machine status fetching & mapping               │  │
│  │    - User time lookup (2-step process)               │  │
│  └───────────────────┬──────────────────────────────────┘  │
│                      │                                      │
│  ┌───────────────────▼──────────────────────────────────┐  │
│  │  logger.py (Winston-style logging)                   │  │
│  │    - Structured logs to files                        │  │
│  │    - Multiple log levels                             │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ HTTPS (JWT Bearer Token)
                      │
┌─────────────────────▼───────────────────────────────────────┐
│              ggLeap API (External Service)                  │
│              https://api.ggleap.com/beta                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  POST /authorization/public-api/auth                 │  │
│  │    → Returns JWT token                               │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │  GET /machines/get-all                               │  │
│  │    → Returns all machines with status                │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │  GET /users/user-details?username={id}               │  │
│  │    → Returns user info including UUID                │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │  GET /coins/balance?UserUuid={uuid}                  │  │
│  │    → Returns time balance in minutes                 │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### Machine Status Update (Every 5 Minutes)

```
1. Frontend Timer Triggers
   ↓
2. useEffect in Home.tsx
   ↓
3. fetch('http://localhost:5000/api/machines/lounge')
   fetch('http://localhost:5000/api/machines/arena')
   ↓
4. Flask Routes in app.py
   ↓
5. ggleap_service.get_lounge_machines()
   ggleap_service.get_arena_machines()
   ↓
6. JWT Token Check (refresh if expired)
   ↓
7. GET https://api.ggleap.com/beta/machines/get-all
   ↓
8. Parse response, map to fixed layout
   ↓
9. Return JSON with hasGuest status
   ↓
10. Frontend updates state → UI re-renders
```

### User Time Lookup

```
1. User enters ID → clicks "Look up time"
   ↓
2. fetch('http://localhost:5000/api/time/lookup/{user_id}')
   ↓
3. Flask route: time_lookup()
   ↓
4. ggleap_service.get_user_time(user_id)
   ↓
5. Step 1: GET /users/user-details?username={user_id}
   → Extract Uuid from response
   ↓
6. Step 2: GET /coins/balance?UserUuid={uuid}
   → Extract Balance (in minutes)
   ↓
7. Convert to hours/minutes
   ↓
8. Return JSON: {hours: X, minutes: Y, totalMinutes: Z}
   ↓
9. Frontend displays result
```

## State Management

### Frontend State (Home.tsx)

```typescript
// Machine status - updates every 5 minutes
const [loungeMachines, setLoungeMachines] = useState<Machine[]>()
const [arenaMachines, setArenaMachines] = useState<Machine[]>()
const [isLoading, setIsLoading] = useState<boolean>()
const [lastUpdate, setLastUpdate] = useState<Date | null>()

// User time lookup - on-demand
const [machineId, setMachineId] = useState<string>()
const [timeResult, setTimeResult] = useState<TimeResult | null>()
const [isLookingUp, setIsLookingUp] = useState<boolean>()
```

### Backend State

- **Stateless**: No session storage
- **JWT Token**: Cached in `GGLeapService` instance (refreshed on 401)
- **Singleton Service**: One instance per Flask app lifecycle

## Machine Layout Mapping

Frontend stores **fixed positions** (x, y percentages). Backend fetches **real-time status** from ggLeap and maps by ID.

### Lounge (11 machines)
```
Frontend ID → ggLeap Name
1-10        → LOUNGE-1 to LOUNGE-10
tv1         → Any machine with "TV" in name
```

### Arena (48 machines + 4 TVs)
```
Frontend ID → ggLeap Name
11-58       → Aura-A-1 to Aura-A-48
tv2-tv5     → Any machine with "TV" in name
```

**Matching Logic** (case-insensitive):
```python
ggleap_name.replace(' ', '-') == pattern
```

## Authentication Flow

```
┌──────────────────────────────────────────────────────────┐
│ Backend starts → GGLeapService initialized               │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────┐
│ First API call → JWT token is None                      │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────┐
│ _refresh_jwt_token()                                     │
│   POST /authorization/public-api/auth                    │
│   Body: {"apiKey": "xxx"}                                │
│   Response: {"AccessToken": "eyJhb..."}                  │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────┐
│ JWT token stored → subsequent requests use it            │
│ Header: Authorization: Bearer eyJhb...                   │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────┐
│ If 401 Unauthorized → auto-refresh token, retry once     │
└──────────────────────────────────────────────────────────┘
```

## Component Hierarchy

```
App.tsx
├── Header.tsx (sticky, always visible)
│   ├── Navigation buttons (smooth scroll)
│   └── Dark mode toggle
├── Home.tsx (single page, three sections)
│   ├── Section 1: Available Machines (#machines)
│   │   ├── MachineMap (Lounge)
│   │   │   └── PC/TV elements with status
│   │   ├── MachineMap (Arena)
│   │   │   └── PC/TV elements with status
│   │   └── StatusKey (legend)
│   ├── Section 2: Calendar (#calendar)
│   │   └── Google Calendar iframe
│   └── Section 3: Time & Reservations (#reservations)
│       ├── User lookup form
│       ├── Time result display
│       └── External action buttons
└── Footer.tsx (static, always at bottom)
```

## Technology Stack

### Frontend
- **Framework**: React 18 (functional components, hooks)
- **Language**: TypeScript 5
- **Build Tool**: Vite 5
- **UI Library**: shadcn/ui (Radix UI primitives)
- **Styling**: Tailwind CSS 3
- **Icons**: Lucide React
- **Notifications**: Sonner (toast library)

### Backend
- **Framework**: Flask 3.0
- **Language**: Python 3.11+
- **HTTP Client**: requests
- **CORS**: flask-cors
- **Logging**: Custom Winston-style logger

### External Services
- **ggLeap API**: Machine status & user management
- **Google Calendar**: Event scheduling (embedded iframe)

## Security Considerations

### Current Implementation (Development)
- ✅ CORS restricted to localhost origins
- ✅ Environment variables for sensitive data
- ✅ JWT token auto-refresh
- ✅ Input validation on user lookups
- ❌ No rate limiting
- ❌ No request authentication (public API)
- ❌ No HTTPS (local development)

### Production Requirements
- [ ] Implement rate limiting (Flask-Limiter)
- [ ] Add API key authentication for frontend
- [ ] Use HTTPS/TLS certificates
- [ ] Implement request signing
- [ ] Add input sanitization
- [ ] Enable CSRF protection
- [ ] Use secure session management
- [ ] Implement proper secrets management (AWS Secrets Manager, Azure Key Vault)

## Monitoring & Logging

### Log Files
- `backend/logs/app.log` - Flask application logs
- `backend/logs/ggleap.log` - ggLeap API interaction logs

### Log Levels
- **DEBUG**: Detailed diagnostic information
- **INFO**: General informational messages
- **WARNING**: Warning messages (e.g., API slowness)
- **ERROR**: Error messages (e.g., API failures)
- **CRITICAL**: Critical system failures

### Metrics to Monitor
- ggLeap API response time
- JWT token refresh frequency
- Machine status update success rate
- User lookup success rate
- Frontend render performance

## Scalability Considerations

### Current Limitations
- Single-threaded Flask (dev server)
- No caching layer
- Direct API calls (no queue)
- No database (stateless)

### Scaling Strategies
1. **Backend**: Use Gunicorn with multiple workers
2. **Caching**: Add Redis for machine status (reduce ggLeap calls)
3. **CDN**: Serve static frontend assets
4. **Database**: Store historical machine usage
5. **WebSockets**: Real-time updates instead of polling
6. **Load Balancer**: Distribute traffic across instances

## Future Enhancements

- [ ] WebSocket connection for real-time updates
- [ ] Historical machine usage analytics
- [ ] User authentication/authorization
- [ ] Admin panel for configuration
- [ ] Mobile responsive improvements
- [ ] Progressive Web App (PWA) support
- [ ] Email notifications for reservations
- [ ] Integration with payment systems

