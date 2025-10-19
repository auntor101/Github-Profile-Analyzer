# Setup Guide - GitHub Portfolio Analyzer

Complete step-by-step setup guide for local development.

## Prerequisites Checklist

Before starting, ensure you have:

- [ ] Node.js 18 or higher installed
- [ ] Python 3.11 or higher installed
- [ ] PostgreSQL 15 or higher installed and running
- [ ] Git installed
- [ ] A GitHub account
- [ ] A code editor (VS Code recommended)

## Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd github-analyzer
```

## Step 2: Get a GitHub Personal Access Token

1. Log in to GitHub
2. Go to Settings → Developer settings → Personal access tokens → Tokens (classic)
3. Click "Generate new token (classic)"
4. Give it a descriptive name: "GitHub Analyzer Local Dev"
5. Select the following scopes:
   - `public_repo` (Access public repositories)
   - `read:user` (Read user profile data)
6. Click "Generate token"
7. **IMPORTANT**: Copy the token immediately (you will not be able to view it again)

## Step 3: Set Up PostgreSQL Database

### On macOS (using Homebrew):
```bash
brew install postgresql
brew services start postgresql
createdb github_analyzer
```

### On Ubuntu/Debian:
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo -u postgres createdb github_analyzer
```

### On Windows:
1. Download PostgreSQL installer from postgresql.org
2. Install and note your password
3. Open pgAdmin or psql
4. Create database: `CREATE DATABASE github_analyzer;`

## Step 4: Backend Setup

1. **Navigate to backend directory**:
```bash
cd backend
```

2. **Create virtual environment**:
```bash
python -m venv venv
```

3. **Activate virtual environment**:
```bash
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

4. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

5. **Create .env file**:
```bash
# On macOS/Linux:
cp .env.example .env

# On Windows:
copy .env.example .env
```

Or create manually with this content:
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/github_analyzer
GITHUB_TOKEN=your_github_token_here
SECRET_KEY=your_secret_key_change_this_in_production
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
ENVIRONMENT=development
```

6. **Update .env with your values**:
   - Replace `your_github_token_here` with your GitHub token
   - Replace `your_secret_key_change_this_in_production` with a random string
   - If using different PostgreSQL credentials, update `DATABASE_URL`

7. **Run database migrations**:
```bash
alembic upgrade head
```

8. **Start the backend server**:
```bash
uvicorn app.main:app --reload
```

9. **Verify backend is running**:
   - Open http://localhost:8000 in your browser
   - You should see: `{"message": "GitHub Portfolio Analyzer API", "version": "1.0.0"}`
   - API docs: http://localhost:8000/api/docs

## Step 5: Frontend Setup

1. **Open a new terminal** (keep backend running)

2. **Navigate to frontend directory**:
```bash
cd frontend
```

3. **Install Node.js dependencies**:
```bash
npm install
```

4. **Create .env file** (optional):
```bash
echo "VITE_API_URL=http://localhost:8000" > .env
```

5. **Start the development server**:
```bash
npm run dev
```

6. **Open the application**:
   - Navigate to http://localhost:5173
   - You should see the landing page

## Step 6: Test the Application

1. On the homepage, enter a GitHub username (try: `torvalds`, `gaearon`, or `tj`)
2. Click "Analyze"
3. Wait for the analysis to complete (may take 30-60 seconds for first analysis)
4. View the analysis results

## Step 7: Run Tests

### Backend Tests:
```bash
cd backend
pytest
```

Expected output: All tests should pass

### Run with coverage:
```bash
pytest --cov=app --cov-report=html
```

Open `htmlcov/index.html` to see detailed coverage report.

## Common Issues and Solutions

### Issue: "Module not found" errors in backend
**Solution**: Make sure virtual environment is activated and dependencies are installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Issue: Database connection errors
**Solution**: 
1. Check PostgreSQL is running: `pg_isready`
2. Verify database exists: `psql -l`
3. Check DATABASE_URL in .env matches your PostgreSQL credentials

### Issue: "GitHub API rate limit exceeded"
**Solution**: 
1. Verify your GITHUB_TOKEN is correctly set in backend/.env
2. Check token has correct scopes
3. Wait for rate limit to reset (or use a different token)

### Issue: CORS errors in browser
**Solution**: 
1. Check backend is running on port 8000
2. Check frontend is running on port 5173
3. Verify CORS_ORIGINS in backend/.env includes http://localhost:5173

### Issue: Port already in use
**Solution**:
```bash
# Kill process on port 8000 (backend):
# macOS/Linux:
lsof -ti:8000 | xargs kill -9

# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Kill process on port 5173 (frontend):
# Similar process for port 5173
```

### Issue: Alembic migration errors
**Solution**:
```bash
# Reset database (WARNING: deletes all data):
dropdb github_analyzer
createdb github_analyzer
alembic upgrade head
```

## Verification Checklist

After setup, verify:

- [ ] Backend running at http://localhost:8000
- [ ] API docs accessible at http://localhost:8000/api/docs
- [ ] Frontend running at http://localhost:5173
- [ ] Can search for a GitHub user and get results
- [ ] All visualizations render correctly
- [ ] Backend tests pass: `pytest`
- [ ] No console errors in browser

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/api/docs
2. **Try different users**: Test with various GitHub profiles
3. **Check the code**: Review the codebase to understand the architecture
4. **Make changes**: Start customizing and improving

## Development Workflow

1. Make changes to code
2. Backend auto-reloads (if using `--reload` flag)
3. Frontend auto-reloads (Vite HMR)
4. Test changes in browser
5. Run tests: `pytest` (backend)

## Environment Variables Reference

### Backend (.env)
```env
DATABASE_URL=postgresql://user:pass@host:port/database
GITHUB_TOKEN=ghp_your_token_here
SECRET_KEY=random_secret_key_at_least_32_chars
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
ENVIRONMENT=development
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
```

## Production Deployment

See README.md for production deployment instructions to:
- Netlify (frontend)
- Heroku/Railway/DigitalOcean (backend)
- Docker containers

## Need Help?

- Check README.md for more detailed information
- Review API documentation at /api/docs
- Check browser console for errors
- Check backend logs in terminal
- Open an issue on GitHub

## Quick Reference Commands

```bash
# Start backend
cd backend && source venv/bin/activate && uvicorn app.main:app --reload

# Start frontend
cd frontend && npm run dev

# Run backend tests
cd backend && pytest

# Create new migration
cd backend && alembic revision --autogenerate -m "description"

# Apply migrations
cd backend && alembic upgrade head

# Build frontend for production
cd frontend && npm run build
```


