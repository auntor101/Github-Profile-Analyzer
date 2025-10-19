# GitHub Profile Analyzer

A full-stack web application that analyzes GitHub profiles and generates comprehensive hirability scores with detailed insights.

## 🚀 Features

- **Comprehensive Analysis**: 6-category scoring system (Code Quality, Commit Consistency, Project Diversity, Community Impact, Tech Stack, Profile Completeness)
- **Interactive Visualizations**: Charts, graphs, and progress indicators
- **Real-time Analysis**: Live GitHub API integration
- **Caching System**: 24-hour cache for performance
- **Shareable Reports**: Generate and share analysis results
- **Modern UI**: Responsive design with Tailwind CSS

## 🛠️ Tech Stack

**Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Recharts  
**Backend**: FastAPI, Python 3.11+, SQLAlchemy, PostgreSQL/SQLite  
**APIs**: GitHub REST API v3

## 📦 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 15+ (or SQLite for development)
- GitHub Personal Access Token

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `backend/.env`:
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/github_analyzer
GITHUB_TOKEN=your_github_token_here
SECRET_KEY=your_secret_key_here
CORS_ORIGINS=http://localhost:5173
```

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`

## 📊 Scoring System

**Total Score: 100 points**

1. **Code Quality (25 pts)** - README, documentation, CI/CD, testing
2. **Commit Consistency (20 pts)** - Regular commits, message quality
3. **Project Diversity (20 pts)** - Languages, project types, originality
4. **Community Impact (15 pts)** - Stars, followers, contributions
5. **Tech Stack (10 pts)** - Modern technologies, full-stack skills
6. **Profile Completeness (10 pts)** - Bio, README, pinned repos

**Badge Tiers:**
- 🥉 Bronze (0-40)
- 🥈 Silver (41-65)
- 🥇 Gold (66-80)
- 💎 Platinum (81-100)

## 🔧 API Endpoints

- `POST /api/analyze` - Analyze a GitHub profile
- `GET /api/analysis/{username}` - Get cached analysis
- `GET /api/leaderboard` - View top profiles
- `GET /api/compare` - Compare two profiles

**API Docs**: http://localhost:8000/api/docs

## 🚀 Deployment

### Frontend (Netlify)
```bash
cd frontend
npm run build
```
Deploy `dist/` folder to Netlify

### Backend (Docker)
```bash
cd backend
docker build -t github-analyzer-backend .
docker run -p 8000:8000 --env-file .env github-analyzer-backend
```

## 🔑 GitHub Token Setup

1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate new token with scopes: `public_repo`, `read:user`
3. Add to `backend/.env` as `GITHUB_TOKEN`

**Rate Limits**: 60/hour (no token) → 5,000/hour (with token)