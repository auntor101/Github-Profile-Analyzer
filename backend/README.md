# GitHub Portfolio Analyzer - Backend

FastAPI backend for analyzing GitHub profiles and generating hirability scores.

## Features

- Comprehensive GitHub profile analysis
- Sophisticated scoring algorithm with 6 categories
- Caching system for performance optimization
- RESTful API with full documentation
- PostgreSQL database with SQLAlchemy ORM
- Comprehensive test coverage
- Docker containerization ready

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- GitHub Personal Access Token

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```bash
cp .env.example .env
```

3. Edit `.env` with your configuration:
```
DATABASE_URL=postgresql://user:pass@localhost:5432/github_analyzer
GITHUB_TOKEN=your_github_token_here
SECRET_KEY=your_secret_key
```

4. Run database migrations:
```bash
alembic upgrade head
```

5. Start the server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`

## API Endpoints

### Analysis

- `POST /api/analyze` - Analyze a GitHub profile
- `GET /api/analysis/{username}` - Get cached analysis
- `POST /api/share/{username}` - Create shareable report
- `GET /api/report/{slug}` - Get shareable report

### Leaderboard & Comparison

- `GET /api/leaderboard` - Get top profiles
- `GET /api/compare` - Compare two profiles

### Utility

- `GET /api/health` - Health check

## Testing

Run tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=app --cov-report=html
```

## Scoring Algorithm

The hirability score (0-100) is based on 6 categories:

1. **Code Quality (25 points)**
   - README presence
   - License files
   - Documentation
   - CI/CD setup
   - Testing frameworks

2. **Commit Consistency (20 points)**
   - Regular commits over 12 months
   - Commit message quality
   - Recent activity

3. **Project Diversity (20 points)**
   - Number of languages
   - Variety of project types
   - Original vs forked repos

4. **Community Impact (15 points)**
   - Stars received
   - Followers
   - Contributions to others

5. **Tech Stack (10 points)**
   - Modern/in-demand technologies
   - Full-stack capabilities

6. **Profile Completeness (10 points)**
   - Bio, location, company
   - Profile README
   - Pinned repositories

## Docker Deployment

Build image:
```bash
docker build -t github-analyzer-backend .
```

Run container:
```bash
docker run -p 8000:8000 --env-file .env github-analyzer-backend
```

