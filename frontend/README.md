# GitHub Portfolio Analyzer - Frontend

React + TypeScript frontend for the GitHub Portfolio Analyzer.

## Tech Stack

- React 18
- TypeScript
- Vite
- Tailwind CSS
- Recharts
- React Router v6
- Axios
- Lucide React (icons)

## Installation

```bash
npm install
```

## Development

```bash
npm run dev
```

Opens at `http://localhost:5173`

## Build

```bash
npm run build
```

Output directory: `dist/`

## Preview Production Build

```bash
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable components
│   │   ├── Header.tsx
│   │   ├── Footer.tsx
│   │   ├── SearchBar.tsx
│   │   ├── ScoreCircle.tsx
│   │   ├── CategoryCard.tsx
│   │   ├── LanguageChart.tsx
│   │   ├── CommitGraph.tsx
│   │   ├── RadarChart.tsx
│   │   ├── RepositoryCard.tsx
│   │   ├── BadgeDisplay.tsx
│   │   ├── ShareButtons.tsx
│   │   ├── LoadingSpinner.tsx
│   │   └── ErrorMessage.tsx
│   ├── pages/               # Page components
│   │   ├── Home.tsx
│   │   ├── Results.tsx
│   │   ├── Report.tsx
│   │   └── NotFound.tsx
│   ├── services/            # API services
│   │   └── api.ts
│   ├── types/               # TypeScript types
│   │   └── index.ts
│   ├── utils/               # Utility functions
│   │   ├── constants.ts
│   │   └── formatters.ts
│   ├── App.tsx              # Main app component
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles
├── public/                  # Static assets
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
├── tailwind.config.js
└── netlify.toml             # Netlify deployment config
```

## Components

### Core Components
- **Header**: Navigation bar with branding
- **Footer**: Site footer with links
- **SearchBar**: Username input with validation
- **LoadingSpinner**: Loading state indicator
- **ErrorMessage**: Error display with retry

### Analysis Components
- **ScoreCircle**: Animated circular progress indicator
- **BadgeDisplay**: Tier badge (Bronze/Silver/Gold/Platinum)
- **CategoryCard**: Individual category score card
- **LanguageChart**: Pie chart for language distribution
- **CommitGraph**: Area chart for commit activity
- **RadarChart**: Radar chart for profile comparison
- **RepositoryCard**: Repository display card
- **ShareButtons**: Social media sharing buttons

## Pages

### Home (`/`)
Landing page with hero section, search functionality, features showcase, and call-to-action.

### Results (`/results/:username`)
Comprehensive analysis dashboard showing:
- Overall score and badge
- Profile information
- Strengths and improvements
- Category breakdowns
- Visualizations
- Top repositories
- Share options

### Report (`/report/:slug`)
Public shareable report view with simplified layout optimized for sharing.

### NotFound (`/*`)
404 error page with navigation options.

## API Integration

The frontend communicates with the backend API through the `apiService`:

```typescript
import { apiService } from './services/api';

// Analyze profile
const result = await apiService.analyzeProfile('username');

// Get cached analysis
const cached = await apiService.getCachedAnalysis('username');

// Create shareable report
const share = await apiService.createShareableReport('username');

// Get leaderboard
const leaderboard = await apiService.getLeaderboard(50);
```

## Styling

Uses Tailwind CSS for styling with custom configuration:

- Custom color palette (primary blues)
- Custom animations (fade-in, slide-up)
- Responsive breakpoints
- Custom utilities

## Responsive Design

Fully responsive with mobile-first approach:
- Mobile: Single column layout
- Tablet: Two column grid
- Desktop: Multi-column layout with sidebars

## Deployment

### Netlify

1. Connect GitHub repository to Netlify
2. Configure build settings:
   - Build command: `npm run build`
   - Publish directory: `dist`
3. Add environment variables:
   - `VITE_API_URL`: Backend API URL
4. Deploy

The `netlify.toml` file handles SPA routing redirects automatically.

## Environment Variables

Create `.env` file:

```env
VITE_API_URL=http://localhost:8000
```

For production, set this to your deployed backend URL.

## Dependencies

### Production
- react, react-dom: UI framework
- react-router-dom: Routing
- axios: HTTP client
- recharts: Charts and visualizations
- lucide-react: Icon library

### Development
- vite: Build tool
- typescript: Type checking
- tailwindcss: Utility-first CSS
- @vitejs/plugin-react: Vite React plugin
- eslint: Code linting

## Performance

- Code splitting with React.lazy (if needed)
- Optimized bundle size with Vite
- Image optimization
- Caching strategies
- Lazy loading for charts

## Accessibility

- Semantic HTML elements
- ARIA labels where needed
- Keyboard navigation support
- Focus indicators
- Color contrast compliance

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

