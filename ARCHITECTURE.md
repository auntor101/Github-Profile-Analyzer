# Architecture Overview

Detailed architecture documentation for the GitHub Portfolio Analyzer.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                            │
│  React + TypeScript + Tailwind CSS + Recharts             │
│                                                             │
│  Pages:                    Components:                      │
│  • Home                   • ScoreCircle                    │
│  • Results                • CategoryCard                   │
│  • Report                 • Charts (Language, Commit, etc) │
│  • NotFound               • ShareButtons                   │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  │ HTTP/REST API
                  │
┌─────────────────▼───────────────────────────────────────────┐
│                      Backend API                            │
│               FastAPI + Python 3.11                         │
│                                                             │
│  Endpoints:                Services:                        │
│  • POST /api/analyze      • github_service.py              │
│  • GET /api/analysis/{u}  • scoring_engine.py              │
│  • POST /api/share/{u}    • crud.py                        │
│  • GET /api/report/{slug}                                  │
│  • GET /api/leaderboard                                    │
│  • GET /api/compare                                        │
└─────────────────┬───────────────────────────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
        ▼                   ▼
┌───────────────┐   ┌──────────────────┐
│   PostgreSQL  │   │   GitHub API     │
│   Database    │   │   (REST + GQL)   │
│               │   │                  │
│  • Users      │   │  • User data     │
│  • Analysis   │   │  • Repos         │
│  • Languages  │   │  • Commits       │
│  • Repos      │   │  • Events        │
│  • Reports    │   │  • Languages     │
└───────────────┘   └──────────────────┘
```

## Backend Architecture

### Layer Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app initialization
│   ├── config.py            # Configuration management
│   ├── database.py          # Database connection
│   ├── models.py            # SQLAlchemy ORM models
│   ├── schemas.py           # Pydantic validation schemas
│   ├── crud.py              # Database operations
│   ├── github_service.py    # GitHub API integration
│   ├── scoring_engine.py    # Core scoring algorithm
│   └── routers/
│       └── analysis.py      # API route handlers
```

### Request Flow

1. **Client Request** → FastAPI endpoint
2. **Validation** → Pydantic schemas validate input
3. **Cache Check** → Query database for existing analysis
4. **GitHub API** → Fetch user data (if not cached)
5. **Analysis** → Run scoring engine
6. **Storage** → Save to PostgreSQL
7. **Response** → Return JSON to client

### Scoring Engine

The `scoring_engine.py` implements a sophisticated algorithm:

```python
def calculate_overall_score(github_data):
    """
    Analyzes GitHub data across 6 categories:
    
    1. Code Quality (25 pts)
       - README presence
       - License files
       - Documentation
       - CI/CD setup
       - Testing frameworks
    
    2. Commit Consistency (20 pts)
       - Regular commits (12 months)
       - Commit message quality
       - Recent activity
    
    3. Project Diversity (20 pts)
       - Language variety
       - Project types
       - Original vs forked
    
    4. Community Impact (15 pts)
       - Stars received
       - Followers
       - Contributions to others
    
    5. Tech Stack (10 pts)
       - Modern technologies
       - Full-stack capabilities
    
    6. Profile Completeness (10 pts)
       - Bio, location, company
       - Profile README
       - Pinned repos
    
    Returns: {
        overall_score: 0-100,
        badge: 'Bronze' | 'Silver' | 'Gold' | 'Platinum',
        category_scores: {...},
        strengths: [...],
        improvements: [...]
    }
    """
```

### Database Schema

```sql
-- Analysis cache with expiration
CREATE TABLE analysis_cache (
    id SERIAL PRIMARY KEY,
    github_username VARCHAR(255) UNIQUE NOT NULL,
    raw_data JSONB NOT NULL,
    analysis_result JSONB NOT NULL,
    overall_score INTEGER NOT NULL,
    badge_tier VARCHAR(50) NOT NULL,
    analyzed_at TIMESTAMP NOT NULL,
    cache_expires_at TIMESTAMP NOT NULL,
    view_count INTEGER DEFAULT 0
);

-- Top languages for each analysis
CREATE TABLE top_languages (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER REFERENCES analysis_cache(id),
    language_name VARCHAR(100) NOT NULL,
    percentage FLOAT NOT NULL,
    bytes_of_code INTEGER NOT NULL
);

-- Top repositories
CREATE TABLE top_repositories (
    id SERIAL PRIMARY KEY,
    analysis_id INTEGER REFERENCES analysis_cache(id),
    repo_name VARCHAR(255) NOT NULL,
    description TEXT,
    stars INTEGER,
    forks INTEGER,
    language VARCHAR(100),
    url VARCHAR(500) NOT NULL
);

-- Shareable reports
CREATE TABLE shareable_reports (
    id SERIAL PRIMARY KEY,
    unique_slug VARCHAR(255) UNIQUE NOT NULL,
    analysis_id INTEGER REFERENCES analysis_cache(id),
    created_at TIMESTAMP NOT NULL,
    view_count INTEGER DEFAULT 0
);
```

## Frontend Architecture

### Component Hierarchy

```
App
├── Header (persistent)
├── Routes
│   ├── Home
│   │   ├── SearchBar
│   │   ├── FeatureCards
│   │   └── CTASection
│   │
│   ├── Results/:username
│   │   ├── ScoreCircle
│   │   ├── BadgeDisplay
│   │   ├── CategoryCard (x6)
│   │   ├── LanguageChart
│   │   ├── CommitGraph
│   │   ├── RadarChart
│   │   ├── RepositoryCard (x5)
│   │   └── ShareButtons
│   │
│   ├── Report/:slug
│   │   ├── ScoreCircle
│   │   ├── BadgeDisplay
│   │   └── CategoryCard (x6)
│   │
│   └── NotFound
│
└── Footer (persistent)
```

### State Management

- **Local State**: React hooks (useState, useEffect)
- **Route State**: React Router location state
- **API State**: Axios with error handling
- **No global state library**: Keep it simple!

### Data Flow

```
User Input
    ↓
SearchBar Component
    ↓
apiService.analyzeProfile()
    ↓
Backend API
    ↓
Response with Analysis Data
    ↓
Navigate to Results Page
    ↓
Render Components with Data
```

## API Design

### RESTful Endpoints

```
POST   /api/analyze              # Analyze a profile
GET    /api/analysis/:username   # Get cached analysis
POST   /api/share/:username      # Create shareable report
GET    /api/report/:slug         # Get shareable report
GET    /api/leaderboard          # Get top profiles
GET    /api/compare              # Compare two profiles
GET    /api/health               # Health check
```

### Response Format

All responses follow this structure:

```json
{
  "username": "string",
  "analysis": {
    "overall_score": 85,
    "badge": "Platinum",
    "category_scores": { ... },
    "strengths": [ ... ],
    "improvements": [ ... ],
    "languages": [ ... ],
    "top_repositories": [ ... ],
    "profile_data": { ... },
    "commit_data": { ... },
    "analyzed_at": "2024-01-01T00:00:00Z",
    "cache_expires_at": "2024-01-02T00:00:00Z"
  },
  "from_cache": false
}
```

## Performance Optimizations

### Caching Strategy

1. **Database Cache**: 24-hour cache for analysis results
2. **API Rate Limiting**: Respect GitHub's rate limits
3. **Batch Requests**: Fetch multiple repos concurrently
4. **Selective Fetching**: Only detailed analysis for top 30 repos

### Frontend Optimizations

1. **Code Splitting**: Lazy load heavy components if needed
2. **Memoization**: Use React.memo for expensive components
3. **Debouncing**: Search input debouncing
4. **Image Optimization**: Lazy load images
5. **Bundle Size**: Tree-shaking with Vite

### Database Optimizations

1. **Indexes**: On username, slug, analyzed_at
2. **Connection Pooling**: SQLAlchemy pool (10-20 connections)
3. **Query Optimization**: Eager loading for related data
4. **JSONB**: Fast JSON queries in PostgreSQL

## Security Considerations

### Backend Security

1. **Input Validation**: Pydantic schemas validate all inputs
2. **SQL Injection**: SQLAlchemy ORM prevents SQL injection
3. **CORS**: Whitelist specific origins
4. **Rate Limiting**: Prevent API abuse (to be implemented)
5. **Environment Variables**: Secrets stored in .env
6. **GitHub Token**: Secure token storage

### Frontend Security

1. **XSS Prevention**: React escapes by default
2. **HTTPS**: Required in production
3. **Content Security Policy**: Headers configured
4. **No sensitive data**: No tokens in frontend

## Scalability

### Current Limitations

- Single server deployment
- PostgreSQL single instance
- GitHub API rate limits (5000/hour with token)

### Future Scaling Options

1. **Horizontal Scaling**: Multiple backend instances behind load balancer
2. **Database Replication**: Read replicas for leaderboard queries
3. **Redis Cache**: Add Redis for faster caching
4. **Queue System**: Celery for background analysis jobs
5. **CDN**: CloudFlare for frontend assets
6. **Microservices**: Split GitHub service into separate service

## Testing Strategy

### Backend Tests

```
tests/
├── conftest.py           # Fixtures and test configuration
├── test_scoring_engine.py  # 15+ scoring algorithm tests
└── test_api.py           # 15+ API endpoint tests
```

**Coverage**: ~80%+ test coverage

### Test Types

1. **Unit Tests**: Individual functions (scoring, formatting)
2. **Integration Tests**: API endpoints with mocked GitHub
3. **Database Tests**: CRUD operations with test DB
4. **Edge Cases**: Empty profiles, rate limits, errors

## Deployment Architecture

### Development

```
localhost:5173 (Frontend) → localhost:8000 (Backend) → localhost:5432 (DB)
```

### Production

```
Netlify CDN → Backend Server → PostgreSQL
     ↓
  (React)    (FastAPI)    (Postgres)
```

## Monitoring & Logging

### Backend Logging

- FastAPI built-in logging
- Error tracking with stack traces
- API request/response logging
- GitHub API rate limit monitoring

### Frontend Logging

- Console errors captured
- API error handling
- User analytics (to be implemented)

## Dependencies

### Backend Core

- **FastAPI**: Web framework
- **SQLAlchemy**: ORM
- **Pydantic**: Validation
- **httpx**: Async HTTP client
- **Alembic**: Migrations

### Frontend Core

- **React**: UI library
- **TypeScript**: Type safety
- **Vite**: Build tool
- **TailwindCSS**: Styling
- **Recharts**: Visualizations
- **React Router**: Routing
- **Axios**: HTTP client

## Error Handling

### Backend Errors

```python
try:
    # GitHub API call
except ValueError as e:
    raise HTTPException(status_code=404, detail=str(e))
except Exception as e:
    raise HTTPException(status_code=500, detail="Internal error")
```

### Frontend Errors

```typescript
try {
  const result = await apiService.analyzeProfile(username);
} catch (error) {
  setError(error.message);
  // Show ErrorMessage component
}
```

## Future Enhancements

1. **Real-time Updates**: WebSocket for live analysis progress
2. **Advanced Analytics**: Machine learning-based trend analysis
3. **Browser Extension**: Analyze while browsing GitHub
4. **Email Reports**: Scheduled analysis updates
5. **Teams**: Organization-wide analytics
6. **Historical Tracking**: Track score improvements over time
7. **Badges**: Embeddable badges for README files
8. **API Keys**: Public API with authentication

---

This architecture is designed for clarity, maintainability, and scalability. Each component has a single responsibility and clear interfaces.

