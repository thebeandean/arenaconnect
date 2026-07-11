# Arena Connect - Frontend

Modern, responsive web application for managing an esports gaming arena. Built with React, TypeScript, and Tailwind CSS, featuring UT Austin burnt orange branding and Apple-inspired design aesthetics.

## 🎮 Features

### Available Machines (Landing Page)
- Real-time machine availability visualization
- Separate maps for Lounge (10 PCs) and Arena (40+ PCs)
- Color-coded status indicators (green = available, red = occupied)
- Auto-updates every 5 minutes during operating hours (12 PM - 11 PM)
- Visual distinction between PCs (circles) and TVs (rectangles)

### Calendar
- Embedded Google Calendar integration
- View upcoming tournaments, events, and scheduled activities
- Responsive iframe with proper aspect ratio

### Time & Reservations
- **ID Lookup**: Check remaining time on user accounts
- **Buy Time**: External link to purchase more gaming time (placeholder)
- **Make Reservation**: External link to reserve machines (placeholder)

### Additional Features
- **Light/Dark Mode**: Toggle between themes with persistent state
- **Responsive Design**: Optimized for desktop, tablet, and mobile
- **Accessibility**: ARIA labels, semantic HTML, keyboard navigation
- **Modern UI**: Apple-inspired design with smooth animations

## 🚀 Getting Started

### Prerequisites

- Node.js 18+ and npm
- Python 3.9+ (for backend)

### Installation

1. Navigate to the frontend directory:
```bash
cd arena-connect
```

2. Install dependencies:
```bash
npm install
```

3. Create environment file:
```bash
cp .env.example .env
```

4. Update `.env` with your configuration:
   - `VITE_API_URL`: Backend API URL (default: http://localhost:5000/api)
   - `VITE_GOOGLE_CALENDAR_ID`: Your Google Calendar ID

### Development

Start the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:5173`

### Building for Production

```bash
npm run build
```

Build output will be in the `dist/` directory.

Preview production build:
```bash
npm run preview
```

## 📁 Project Structure

```
arena-connect/
├── src/
│   ├── components/          # Reusable React components
│   │   ├── Footer.tsx       # Page footer
│   │   ├── Header.tsx       # Navigation header with dark mode toggle
│   │   ├── MachineMap.tsx   # Machine visualization component
│   │   ├── StatusKey.tsx    # Legend for machine status
│   │   └── ui/              # Shadcn UI components
│   ├── pages/               # Page components
│   │   ├── AvailableMachines.tsx  # Landing page with machine maps
│   │   ├── Calendar.tsx           # Google Calendar page
│   │   └── Reservations.tsx       # Time lookup and reservation page
│   ├── services/            # API integration
│   │   └── api.ts           # Backend API service layer
│   ├── lib/                 # Utility functions
│   ├── hooks/               # Custom React hooks
│   ├── App.tsx              # Main app component with routing
│   ├── index.css            # Global styles and design system
│   └── main.tsx             # App entry point
├── public/                  # Static assets
├── .env.example            # Environment variables template
└── package.json            # Dependencies and scripts
```

## 🎨 Design System

### Colors

**Light Mode:**
- Background: White (`#FFFFFF`)
- Primary: UT Austin Burnt Orange (`hsl(19, 100%, 37.5%)`)
- Available: Green (`hsl(142, 76%, 36%)`)
- Occupied: Red (`hsl(0, 84%, 50%)`)

**Dark Mode:**
- Background: Dark Gray (`hsl(0, 0%, 8%)`)
- Primary: Brightened Burnt Orange (`hsl(19, 100%, 45%)`)
- Available: Bright Green (`hsl(142, 76%, 45%)`)
- Occupied: Bright Red (`hsl(0, 84%, 60%)`)

### Typography
- System font stack with Apple-style font smoothing
- Responsive font sizes
- Clear hierarchy with semantic headings

### Animations
- Apple-inspired ease curves: `cubic-bezier(0.4, 0, 0.2, 1)`
- Smooth transitions: 300ms
- Fade-in animations for dynamic content

## 🔌 API Integration

The frontend communicates with a Flask backend that interfaces with the ggLeap API.

### API Endpoints

```typescript
// Health check
GET /api/health

// Get Lounge machines
GET /api/machines/lounge

// Get Arena machines
GET /api/machines/arena

// Lookup user time
GET /api/time/lookup/:userId
```

### Using the API Service

```typescript
import { ApiService } from '@/services/api';

// Example: Fetch lounge machines
const machines = await ApiService.getLoungeMachines();

// Example: Lookup user time
const timeData = await ApiService.lookupUserTime('abc1234');
```

## 🧪 Development

### Code Style

- TypeScript for type safety
- ESLint for code linting
- Comprehensive JSDoc comments
- Semantic HTML with ARIA labels

### Linting

```bash
npm run lint
```

### Type Checking

```bash
npx tsc --noEmit
```

## 🌐 Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## 📝 Configuration

### Operating Hours

Update in `.env`:
```env
VITE_OPERATING_HOUR_START=12
VITE_OPERATING_HOUR_END=23
```

### Polling Interval

Machine status updates every 5 minutes by default:
```env
VITE_POLLING_INTERVAL=300000
```

### Google Calendar

1. Get your calendar's embed code from Google Calendar settings
2. Extract the calendar ID
3. Add to `.env`:
```env
VITE_GOOGLE_CALENDAR_ID=your_calendar_id@group.calendar.google.com
```

## 🔒 Security

- CORS configured for backend communication
- Environment variables for sensitive configuration
- Input validation on all user inputs
- Sanitized API responses

## 🚧 TODO / Future Enhancements

- [ ] Connect to actual ggLeap API (currently using mock data)
- [ ] Add external links for Buy Time and Make Reservation
- [ ] Implement user authentication
- [ ] Add real-time WebSocket updates instead of polling
- [ ] Machine reservation system
- [ ] Admin dashboard for arena management
- [ ] Analytics and usage statistics
- [ ] Mobile app (React Native)

## 📄 License

© 2024 Longhorn Gaming. All rights reserved.

## 🤝 Contributing

This is a private project for Longhorn Gaming arena management.

## 📞 Support

For issues or questions, contact the arena staff.

---

Built with ❤️ for the Longhorn Gaming community
