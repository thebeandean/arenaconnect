# Backend API Documentation

Base URL: `http://localhost:5000`

## Endpoints

### Health Check
```http
GET /
```

**Response**: `200 OK`
```json
{
  "message": "Arena Connect Backend API",
  "version": "1.0",
  "endpoints": [
    "/api/health",
    "/api/machines/lounge",
    "/api/machines/arena",
    "/api/time/lookup/<user_id>"
  ]
}
```

---

### System Health
```http
GET /api/health
```

**Response**: `200 OK`
```json
{
  "status": "healthy",
  "timestamp": "2025-11-13T14:22:50.123Z"
}
```

---

### Lounge Machines
```http
GET /api/machines/lounge
```

Fetches current status of all Lounge machines (11 stations).

**Response**: `200 OK`
```json
[
  {
    "id": "1",
    "type": "pc",
    "x": 20,
    "y": 20,
    "hasGuest": false
  },
  {
    "id": "2",
    "type": "pc",
    "x": 35,
    "y": 20,
    "hasGuest": true
  },
  ...
  {
    "id": "tv1",
    "type": "tv",
    "x": 10,
    "y": 40,
    "hasGuest": false
  }
]
```

**Response Fields**:
- `id` (string): Frontend machine identifier
- `type` (string): `"pc"` or `"tv"`
- `x` (number): Horizontal position percentage (0-100)
- `y` (number): Vertical position percentage (0-100)
- `hasGuest` (boolean): `true` if occupied, `false` if available

**Error Response**: `500 Internal Server Error`
```json
{
  "error": "Failed to fetch lounge machines"
}
```

---

### Arena Machines
```http
GET /api/machines/arena
```

Fetches current status of all Arena machines (48 PCs + 4 TVs).

**Response**: `200 OK` (same structure as Lounge)
```json
[
  {
    "id": "11",
    "type": "pc",
    "x": 10,
    "y": 12,
    "hasGuest": true
  },
  ...
]
```

---

### User Time Lookup
```http
GET /api/time/lookup/{user_id}
```

Fetches remaining time balance for a user account.

**Path Parameters**:
- `user_id` (string, required): User identifier (UT EID or username)

**Example Request**:
```http
GET /api/time/lookup/abc1234
```

**Response**: `200 OK`
```json
{
  "userId": "abc1234",
  "hours": 3,
  "minutes": 45,
  "totalMinutes": 225
}
```

**Response Fields**:
- `userId` (string): The queried user ID
- `hours` (number): Hours remaining
- `minutes` (number): Additional minutes (0-59)
- `totalMinutes` (number): Total time in minutes

**Error Responses**:

`404 Not Found` - User not found
```json
{
  "error": "User not found"
}
```

`500 Internal Server Error` - API error
```json
{
  "error": "Failed to fetch user time"
}
```

---

## ggLeap API Integration

### Authentication
The backend uses **JWT Bearer token** authentication with ggLeap API:

1. **Initial Authentication**:
   ```http
   POST https://api.ggleap.com/beta/authorization/public-api/auth
   Content-Type: application/json
   
   {"apiKey": "your_api_key"}
   ```
   
   Response:
   ```json
   {"AccessToken": "eyJhbGc..."}
   ```

2. **Subsequent Requests**:
   ```http
   GET https://api.ggleap.com/beta/machines/get-all
   Authorization: Bearer eyJhbGc...
   ```

3. **Auto-Retry on 401**: If JWT expires, backend automatically refreshes and retries once.

### ggLeap Endpoints Used

#### Get All Machines
```http
GET /machines/get-all
Authorization: Bearer {jwt_token}
```

**Response**:
```json
{
  "Machines": [
    {
      "Id": "uuid",
      "Name": "LOUNGE-1",
      "State": "UserLoggedIn",
      "HasGuest": true,
      ...
    }
  ]
}
```

**State Values**:
- `"Offline"` - Machine is off
- `"Online"` - Machine is on, no user
- `"UserLoggedIn"` - User actively using
- `"Locked"` - Machine locked/reserved

#### Get User Details
```http
GET /users/user-details?username={user_id}
Authorization: Bearer {jwt_token}
```

**Response**:
```json
{
  "User": {
    "Uuid": "user-uuid",
    "Username": "abc1234",
    "Email": "user@example.com",
    "TimeRemaining": 0,  // ⚠️ Unreliable, always 0
    "Balance": 0.0       // ⚠️ Unreliable, use coins/balance instead
  }
}
```

#### Get User Balance
```http
GET /coins/balance?UserUuid={user_uuid}
Authorization: Bearer {jwt_token}
```

**Response**:
```json
{
  "Balance": 225  // Time in minutes
}
```

---

## Machine Name Mapping

### Lounge Mapping
| Frontend ID | ggLeap Name | Type |
|-------------|-------------|------|
| 1-10        | LOUNGE-1 to LOUNGE-10 | PC |
| tv1         | Any name containing "TV" | TV |

### Arena Mapping
| Frontend ID | ggLeap Name | Type |
|-------------|-------------|------|
| 11-58       | Aura-A-1 to Aura-A-48 | PC |
| tv2-tv5     | Any name containing "TV" | TV |

**Matching Algorithm**:
```python
# Case-insensitive, space-normalized matching
normalized_name = ggleap_name.replace(' ', '-').lower()
if normalized_name == expected_pattern.lower():
    # Match found
```

---

## Error Handling

### Common HTTP Status Codes
- `200 OK` - Success
- `404 Not Found` - Resource not found (e.g., user doesn't exist)
- `500 Internal Server Error` - Backend or ggLeap API failure
- `503 Service Unavailable` - ggLeap API is down

### Error Response Format
```json
{
  "error": "Human-readable error message"
}
```

---

## Logging

All API requests and responses are logged to:
- `backend/logs/app.log` - Flask application logs
- `backend/logs/ggleap.log` - ggLeap API interaction logs

**Log Format**:
```
YYYY-MM-DD HH:MM:SS,mmm - LEVEL - module - message
```

**Example**:
```
2025-11-13 14:22:50,123 - INFO - ggleap_service - Looking up time for user: abc1234
2025-11-13 14:22:51,456 - INFO - ggleap_service - User abc1234 has 3h 45m remaining
```

---

## CORS Configuration

Allowed origins:
- `http://localhost:5173` (Vite default)
- `http://localhost:8080` (Actual frontend port)
- `http://127.0.0.1:8080` (Alternative localhost)

**Allowed Methods**: `GET`, `POST`, `OPTIONS`  
**Allowed Headers**: `Content-Type`

---

## Rate Limiting

⚠️ **Not currently implemented**

Production deployment should add:
- Rate limiting per IP (e.g., 100 requests/minute)
- Rate limiting per user ID (for time lookups)
- Exponential backoff for ggLeap API calls

---

## Testing

### cURL Examples

**Machine Status**:
```bash
curl http://localhost:5000/api/machines/lounge
curl http://localhost:5000/api/machines/arena
```

**User Lookup**:
```bash
curl http://localhost:5000/api/time/lookup/abc1234
```

**Health Check**:
```bash
curl http://localhost:5000/api/health
```

### Python Example
```python
import requests

# Get machine status
response = requests.get('http://localhost:5000/api/machines/lounge')
machines = response.json()
occupied = [m for m in machines if m['hasGuest']]
print(f"{len(occupied)} machines occupied")

# Lookup user time
response = requests.get('http://localhost:5000/api/time/lookup/abc1234')
if response.status_code == 200:
    data = response.json()
    print(f"{data['hours']}h {data['minutes']}m remaining")
elif response.status_code == 404:
    print("User not found")
```

### JavaScript/TypeScript Example
```typescript
// Machine status
const response = await fetch('http://localhost:5000/api/machines/lounge');
const machines = await response.json();
console.log(`${machines.length} total machines`);

// User lookup
const userResponse = await fetch('http://localhost:5000/api/time/lookup/abc1234');
if (userResponse.ok) {
  const data = await userResponse.json();
  console.log(`${data.hours}h ${data.minutes}m remaining`);
} else if (userResponse.status === 404) {
  console.log('User not found');
}
```

---

## Performance

### Expected Response Times
- Health check: < 10ms
- Machine status: 500-2000ms (depends on ggLeap API)
- User lookup: 1000-3000ms (two API calls to ggLeap)

### Caching Strategy (Not Implemented)
Consider implementing Redis caching:
- Machine status: Cache for 30 seconds
- User time: No caching (real-time required)
- JWT token: Cache until expiry

---

## Security Notes

### Current State (Development)
- ✅ CORS restricted to localhost
- ✅ Environment variables for secrets
- ✅ JWT token auto-refresh
- ❌ No API authentication required from frontend
- ❌ No rate limiting
- ❌ No input sanitization
- ❌ HTTP only (no HTTPS)

### Production Requirements
- [ ] Require API key from frontend
- [ ] Implement rate limiting
- [ ] Add input validation/sanitization
- [ ] Use HTTPS/TLS
- [ ] Implement request signing
- [ ] Add CSRF protection
- [ ] Use secure secrets management

---

## Troubleshooting

### 401 Unauthorized from ggLeap
**Cause**: Invalid or expired API key  
**Fix**: Check `GGLEAP_API_KEY` in `.env`, verify at https://admin.ggleap.com/settings

### 500 Error on Machine Endpoints
**Cause**: ggLeap API down or network issue  
**Fix**: Check `backend/logs/ggleap.log` for details

### User Time Returns 0h 0m
**Cause**: User has no balance, or ggLeap data not synced  
**Fix**: Verify user balance in ggLeap admin panel, wait up to 5 minutes for sync

### CORS Errors
**Cause**: Frontend origin not allowed  
**Fix**: Add origin to CORS config in `app.py`

