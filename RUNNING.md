# Application is Running!

## Status

Both servers are now running in separate PowerShell windows:

### Backend Server
- **URL**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs
- **Health Check**: http://localhost:8000/api/health
- **Database**: SQLite (backend/github_analyzer.db)
- **Window**: Check PowerShell window titled "BACKEND SERVER"

### Frontend Server  
- **URL**: http://localhost:5173
- **Build Tool**: Vite (with hot module reloading)
- **Window**: Check PowerShell window titled "FRONTEND SERVER"

## How to Use

1. **Open your browser** to: http://localhost:5173

2. **Enter a GitHub username**:
   - torvalds (Linux creator)
   - gaearon (React core team member)
   - tj (Express.js creator)
   - Any valid GitHub username

3. **Click "Analyze"** and wait 10-30 seconds

4. **View comprehensive results**:
   - Overall hirability score (0-100)
   - Badge tier (Bronze, Silver, Gold, Platinum)
   - 6 category breakdowns with detailed metrics
   - Language distribution pie chart
   - Commit activity timeline (12 months)
   - Profile radar chart
   - Top 5 repositories showcase
   - Strengths and improvement suggestions
   - Shareable report generation

## Application Features

Key features of the GitHub Portfolio Analyzer:

- Comprehensive profile analysis with 6 scoring categories
- Real-time GitHub API integration
- Intelligent caching system (24-hour cache)
- Professional error handling and validation
- Type-safe TypeScript implementation
- Responsive and modern UI design
- Interactive data visualizations

## Rate Limits

**Without GitHub Token**: 60 API requests per hour
**With GitHub Token**: 5,000 API requests per hour

### To Add GitHub Token:

1. Get a token from: https://github.com/settings/tokens
2. Create/edit `backend/.env`:
   ```
   GITHUB_TOKEN=your_token_here
   ```
3. Restart backend server

## Database

Using **SQLite** for simplicity (no PostgreSQL installation needed).

Database file: `backend/github_analyzer.db`

## Stopping the Servers

To stop the application:
- Close both PowerShell windows, OR
- Press `Ctrl+C` in each server window

## Viewing Logs

- **Backend logs**: Check the "BACKEND SERVER" PowerShell window
- **Frontend logs**: Check the "FRONTEND SERVER" PowerShell window

## Testing the API

Visit http://localhost:8000/api/docs for interactive API documentation (Swagger UI).

You can test endpoints directly from the browser:
- POST /api/analyze - Analyze a GitHub profile
- GET /api/analysis/{username} - Get cached analysis
- GET /api/leaderboard - View leaderboard
- GET /api/health - Health check

## Troubleshooting

**Backend not responding?**
- Check the backend PowerShell window for error messages
- Ensure port 8000 is not in use by another application

**Frontend not loading?**
- Check the frontend PowerShell window for error messages
- Ensure port 5173 is not in use
- Try refreshing the browser

**Analysis fails?**
- Check if you hit GitHub rate limits (60/hour without token)
- Wait a few minutes and try again
- Add a GitHub token to increase limits

## Next Steps

1. Try analyzing a few GitHub profiles
2. Explore the API documentation
3. Check the database file to see cached analyses
4. Add your GitHub token for better performance
5. Customize the scoring algorithm if desired

---

Application is ready for use! Enjoy exploring GitHub profiles with comprehensive hirability analysis.

