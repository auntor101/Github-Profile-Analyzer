# GitHub Portfolio Analyzer

A comprehensive full-stack web application that evaluates GitHub user profiles and generates detailed hirability scores with actionable insights.

![GitHub Portfolio Analyzer](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

### Comprehensive Analysis
- **Code Quality (25 points)**: README presence, documentation, CI/CD, testing frameworks
- **Commit Consistency (20 points)**: Regular commits, message quality, recent activity
- **Project Diversity (20 points)**: Languages, project types, original vs forked repos
- **Community Impact (15 points)**: Stars, followers, contributions
- **Tech Stack (10 points)**: Modern technologies, full-stack capabilities
- **Profile Completeness (10 points)**: Bio, profile README, pinned repositories

### User Interface
- Modern, responsive design with Tailwind CSS
- Animated visualizations with Recharts
- Real-time score animations
- Mobile-first approach

### Data Visualizations
- Circular progress indicators
- Language distribution pie chart
- Commit activity timeline
- Radar chart for profile comparison
- Interactive category breakdowns

### Caching System
- 24-hour analysis caching
- Reduced API calls
- Fast repeated lookups
- Database-backed persistence

### Shareable Reports
- Generate unique shareable URLs
- Public leaderboard
- Social media sharing (Twitter, LinkedIn)
- Embedded view counts

## Technology Stack

### Frontend
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS 3.x
- **Charts**: Recharts 2.x
- **Icons**: Lucide React
- **Routing**: React Router v6
- **HTTP Client**: Axios

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL 15+ with SQLAlchemy 2.0
- **Migrations**: Alembic
- **Validation**: Pydantic v2
- **Testing**: Pytest with async support
- **API Documentation**: OpenAPI (Swagger)

### External APIs
- GitHub REST API v3
- GitHub GraphQL API (for advanced metrics)

## Installation

### Prerequisites
- Node.js 18+ and npm
- Python 3.11+
- PostgreSQL 15+
- GitHub Personal Access Token

### Backend Setup

1. **Navigate to backend directory**:
```bash
cd backend
```

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:
Create a `.env` file in the `backend` directory:
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/github_analyzer
GITHUB_TOKEN=your_github_personal_access_token
SECRET_KEY=your_secret_key_here
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
ENVIRONMENT=development
```

5. **Create database**:
```bash
createdb github_analyzer
```

6. **Run migrations**:
```bash
alembic upgrade head
```

7. **Start the server**:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

3. **Set up environment variables** (optional):
Create a `.env` file in the `frontend` directory:
```env
VITE_API_URL=http://localhost:8000
```

4. **Start development server**:
```bash
npm run dev
```

The application will be available at `http://localhost:5173`

## Testing

### Backend Tests
```bash
cd backend
pytest
```

Run with coverage:
```bash
pytest --cov=app --cov-report=html
```

### Test Coverage
- 20+ unit tests for scoring engine
- 15+ API endpoint tests
- Edge case handling
- Mock GitHub API responses

## API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

### Key Endpoints

#### `POST /api/analyze`
Analyze a GitHub profile.
```json
{
  "username": "torvalds"
}
```

#### `GET /api/analysis/{username}`
Get cached analysis.

#### `POST /api/share/{username}`
Create shareable report URL.

#### `GET /api/report/{slug}`
Get shareable report by slug.

#### `GET /api/leaderboard?limit=50&language=python`
Get top profiles leaderboard.

#### `GET /api/compare?user1=user1&user2=user2`
Compare two GitHub profiles.

## Deployment

### Frontend (Netlify)

1. **Build the application**:
```bash
cd frontend
npm run build
```

2. **Deploy to Netlify**:
- Connect your GitHub repository to Netlify
- Set build command: `npm run build`
- Set publish directory: `dist`
- Add environment variable: `VITE_API_URL`

The `netlify.toml` file is already configured for SPA routing.

### Backend (Docker)

1. **Build Docker image**:
```bash
cd backend
docker build -t github-analyzer-backend .
```

2. **Run container**:
```bash
docker run -p 8000:8000 --env-file .env github-analyzer-backend
```

### Backend (Traditional Server)

1. **Install dependencies on server**
2. **Set up PostgreSQL database**
3. **Configure environment variables**
4. **Run with Gunicorn**:
```bash
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## How It Works

### Scoring Algorithm

The application analyzes GitHub profiles across 6 categories with a total score of 100 points:

1. **Code Quality (25 pts)**: Checks for README files, licenses, documentation, CI/CD setup, and testing frameworks in repositories.

2. **Commit Consistency (20 pts)**: Evaluates commit frequency over the last 12 months, commit message quality (conventional commits), and recent activity.

3. **Project Diversity (20 pts)**: Analyzes the variety of programming languages, different project types, and ratio of original vs forked repositories.

4. **Community Impact (15 pts)**: Measures stars received, follower count, and contributions to other projects.

5. **Tech Stack (10 pts)**: Assesses use of modern/in-demand technologies and full-stack development capabilities.

6. **Profile Completeness (10 pts)**: Checks for completed bio, location, company info, profile README, and notable pinned repositories.

### Badge System
- **Bronze** (0-40): Needs Improvement
- **Silver** (41-65): Good Start  
- **Gold** (66-80): Strong Profile
- **Platinum** (81-100): Excellent/Highly Hireable

## Getting a GitHub Token

1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Click "Generate new token (classic)"
3. Select scopes: `public_repo`, `read:user`
4. Generate and copy the token
5. Add to your `.env` file

**Note**: Without a token, you're limited to 60 requests/hour. With a token: 5,000 requests/hour.

