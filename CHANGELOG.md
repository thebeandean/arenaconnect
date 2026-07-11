# Changelog

All notable changes to Arena Connect.

## [1.0.0] - 2025-11-13

### Major Features
- **Single-Page Application**: Converted from multi-page to continuous scroll design
  - Smooth scrolling navigation between sections
  - Active section highlighting
  - Persistent machine status polling across navigation
  - Reduced API calls by eliminating component remounting

- **Real-Time Machine Status**: Live integration with ggLeap API
  - Lounge view (11 stations)
  - Arena view (48 PCs + 4 TVs)
  - Auto-refresh every 5 minutes during operating hours (12 PM - 11 PM)
  - Visual status indicators with hover tooltips

- **User Time Lookup**: Check account balance via ggLeap API
  - Two-step UUID-based lookup for accuracy
  - Input validation and error handling
  - Real-time results display

- **Event Calendar**: Embedded Google Calendar integration
  - Responsive iframe container
  - Central timezone (America/Chicago)

### Frontend
- React 18 with TypeScript
- Vite 5 for fast development and optimized builds
- shadcn/ui component library (Radix UI primitives)
- Tailwind CSS for styling
- Light/dark mode toggle
- UT Austin burnt orange theme (#bf5700)

### Backend
- Flask 3.0 Python backend
- ggLeap API client with JWT authentication
- Winston-style structured logging
- Automatic JWT token refresh with retry logic
- CORS support for local development
- Health check endpoints

### Authentication
- Two-step JWT authentication with ggLeap API
- Automatic token refresh on 401 errors
- Single retry logic for resilience

### Machine Mapping
- Fixed layout positions for consistent display
- Dynamic status updates from ggLeap
- Pattern-based machine name matching
- Support for both PC and TV display types

### Logging
- Comprehensive Winston-style logging
- Separate logs for application and API interactions
- Multiple log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Request/response logging for debugging

### Documentation
- Comprehensive README with quick start guide
- Architecture documentation with system diagrams
- API documentation for backend endpoints
- Setup guide for new developers
- Deployment guide for production
- Troubleshooting guides

### Operating Hours
- Machine status updates only during 12 PM - 11 PM
- Automatic polling skip outside operating hours
- Configurable time windows

### Developer Experience
- Convenience scripts for starting frontend/backend
- Environment variable configuration
- Hot reload for frontend development
- Detailed error messages and logging
- Health check utilities

### Security
- Environment-based configuration
- CORS restrictions
- JWT token management
- Input validation on user lookups
- Secure credential handling

### Known Issues
- ggLeap API `TimeRemaining` field unreliable (workaround implemented)
- ggLeap API `HasGuest` field sometimes incorrect (backup state check added)
- Machine status may have up to 5-minute delay
- No rate limiting (development only)
- No frontend API authentication (development only)

### Technical Debt
- [ ] Implement Redis caching for machine status
- [ ] Add rate limiting to backend
- [ ] Add frontend API authentication
- [ ] Implement WebSocket for real-time updates
- [ ] Add comprehensive test suite
- [ ] Set up CI/CD pipeline
- [ ] Add database for historical data
- [ ] Implement user authentication

---

## Development History

### Phase 1: Initial Setup
- Loveable-generated base application
- Multi-page routing structure
- Basic UI components

### Phase 2: Backend Integration
- Flask backend setup
- ggLeap API authentication (initially incorrect)
- Mock data endpoints

### Phase 3: ggLeap API Fix
- Discovered correct API endpoint (`/beta`)
- Implemented JWT authentication
- Fixed machine status endpoints
- Resolved user time lookup issues

### Phase 4: Frontend Refinement
- Fixed machine mapping to match arena layout
- Updated status indicators
- Added polling logic
- Improved error handling

### Phase 5: User Time Lookup
- Initial implementation with direct TimeRemaining field
- Discovered field unreliability
- Implemented two-step UUID-based lookup
- Added extensive logging for debugging

### Phase 6: CORS Resolution
- Identified frontend running on port 8080
- Updated backend CORS configuration
- Verified frontend-backend communication

### Phase 7: Single-Page Conversion
- Created unified Home page component
- Updated Header with smooth scrolling
- Removed React Router dependency
- Optimized API polling persistence

### Phase 8: Documentation
- Comprehensive README
- Architecture diagrams
- API documentation
- Setup and deployment guides
- Troubleshooting documentation

---

## Migration Notes

### From Multi-Page to Single-Page

**Breaking Changes**: None for end users

**Developer Impact**:
- Old page components (`AvailableMachines.tsx`, `Calendar.tsx`, `Reservations.tsx`) no longer used
- React Router removed from routing (still installed as dependency)
- Navigation now uses smooth scrolling to section IDs
- Machine polling persists across navigation (no remounting)

**Migration Steps**:
1. Pull latest code
2. Restart frontend: `npm run dev`
3. No configuration changes needed

---

## Future Roadmap

### v1.1.0 (Planned)
- [ ] Redis caching for machine status
- [ ] Rate limiting on API endpoints
- [ ] Enhanced error reporting
- [ ] Admin dashboard for configuration

### v1.2.0 (Planned)
- [ ] WebSocket real-time updates
- [ ] User authentication system
- [ ] Historical machine usage analytics
- [ ] Mobile app (React Native)

### v2.0.0 (Planned)
- [ ] Database integration (PostgreSQL)
- [ ] Payment system integration
- [ ] Reservation system with email notifications
- [ ] Multi-location support
- [ ] Advanced reporting and analytics

---

## Contributors

- Initial development team
- ggLeap API integration specialist
- UI/UX design based on UT Austin branding

---

## Dependencies

### Frontend
- react: ^18.3.1
- typescript: ^5.6.2
- vite: ^5.4.2
- tailwindcss: ^3.4.1
- @radix-ui primitives: Latest
- lucide-react: ^0.index.0

### Backend
- flask: ^3.0.0
- flask-cors: ^4.0.0
- requests: ^2.31.0
- python-dotenv: ^1.0.0

See `package.json` and `requirements.txt` for full dependency lists.

---

## License

Private project for arena management. All rights reserved.

