# Quick Start Guide

Get the application running in approximately 5 minutes.

## Prerequisites

- Node.js 18+, Python 3.11+, PostgreSQL 15+
- GitHub Personal Access Token ([Get one here](https://github.com/settings/tokens))

## 1. Database Setup

```bash
createdb github_analyzer
```

## 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `backend/.env`:
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/github_analyzer
GITHUB_TOKEN=your_token_here
SECRET_KEY=change_this_secret_key
CORS_ORIGINS=http://localhost:5173
```

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Backend running at http://localhost:8000

## 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend running at http://localhost:5173

## 4. Testing

1. Open http://localhost:5173
2. Search for "torvalds" or "gaearon"
3. View the analysis results

## Troubleshooting

**Database error?** Check PostgreSQL is running: `pg_isready`

**Port in use?** Kill the process:
- macOS/Linux: `lsof -ti:8000 | xargs kill -9`
- Windows: `netstat -ano | findstr :8000` then `taskkill /PID <PID> /F`

**Still stuck?** See [SETUP.md](SETUP.md) for detailed instructions.

## What's Next?

- Try the API: http://localhost:8000/api/docs
- Run tests: `cd backend && pytest`
- Customize the scoring algorithm in `backend/app/scoring_engine.py`
- Modify the UI in `frontend/src/`

