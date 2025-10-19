"""Analysis API routes."""
import logging
import re
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from collections import Counter

from app import schemas, crud, models
from app.database import get_db
from app.github_service import github_service
from app.scoring_engine import scoring_engine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["analysis"])


def validate_github_username(username: str) -> bool:
    """Validate GitHub username format."""
    return bool(re.match(r'^[a-z\d](?:[a-z\d]|-(?=[a-z\d])){0,38}$', username, re.IGNORECASE))


@router.post("/analyze", response_model=schemas.AnalysisResponse)
async def analyze_github_profile(
    request: schemas.AnalyzeRequest,
    db: Session = Depends(get_db)
):
    """Analyze a GitHub profile and return comprehensive scores."""
    username = request.username.strip()
    
    # Validate username format
    if not validate_github_username(username):
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub username format"
        )
    
    # Check cache first
    cached = crud.get_analysis_by_username(db, username)
    if cached:
        return schemas.AnalysisResponse(
            username=username,
            analysis=_build_analysis_result(cached),
            from_cache=True
        )
    
    try:
        # Fetch GitHub data
        github_data = await github_service.fetch_user_data(username)
        
        # Calculate scores
        scores = scoring_engine.calculate_overall_score(github_data)
        
        # Extract language data
        languages = _extract_language_data(github_data["repositories"])
        
        # Extract top repositories
        top_repos = _extract_top_repositories(github_data["repositories"])
        
        # Extract profile and commit data for frontend
        profile_data = _extract_profile_data(github_data["user"])
        commit_data = _extract_commit_data(github_data["repositories"], github_data["events"])
        
        # Prepare analysis result
        analysis_result = {
            **scores,
            "languages": languages,
            "top_repositories": top_repos,
            "profile_data": profile_data,
            "commit_data": commit_data
        }
        
        # Store in database
        db_analysis = crud.create_or_update_analysis(
            db=db,
            username=username,
            raw_data=github_data,
            analysis_result=analysis_result,
            overall_score=scores["overall_score"],
            badge=scores["badge"],
            languages=[
                {
                    "language_name": lang["language_name"],
                    "percentage": lang["percentage"],
                    "bytes_of_code": lang["bytes_of_code"]
                }
                for lang in languages
            ],
            repositories=[
                {
                    "repo_name": repo["repo_name"],
                    "description": repo.get("description"),
                    "stars": repo["stars"],
                    "forks": repo["forks"],
                    "language": repo.get("language"),
                    "url": repo["url"]
                }
                for repo in top_repos
            ]
        )
        
        return schemas.AnalysisResponse(
            username=username,
            analysis=_build_analysis_result(db_analysis),
            from_cache=False
        )
    
    except ValueError as e:
        logger.warning(f"User not found: {username} - {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Analysis failed for {username}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500, 
            detail="An error occurred while analyzing the profile. Please try again later."
        )


@router.get("/analysis/{username}", response_model=schemas.AnalysisResponse)
def get_cached_analysis(
    username: str,
    db: Session = Depends(get_db)
):
    """Get cached analysis for a username."""
    cached = crud.get_analysis_by_username(db, username)
    
    if not cached:
        raise HTTPException(
            status_code=404,
            detail=f"No cached analysis found for user '{username}'"
        )
    
    # Increment view count
    crud.increment_view_count(db, cached.id)
    
    return schemas.AnalysisResponse(
        username=username,
        analysis=_build_analysis_result(cached),
        from_cache=True
    )


@router.post("/share/{username}", response_model=schemas.ShareResponse)
def create_shareable_report(
    username: str,
    db: Session = Depends(get_db)
):
    """Create a shareable report URL for a profile analysis."""
    # Get analysis
    analysis = crud.get_analysis_by_username(db, username)
    
    if not analysis:
        raise HTTPException(
            status_code=404,
            detail=f"No analysis found for user '{username}'. Please analyze first."
        )
    
    # Create shareable report
    report = crud.create_shareable_report(db, analysis.id)
    
    return schemas.ShareResponse(
        share_url=f"/report/{report.unique_slug}",
        slug=report.unique_slug
    )


@router.get("/report/{slug}", response_model=schemas.ReportResponse)
def get_shareable_report(
    slug: str,
    db: Session = Depends(get_db)
):
    """Get a shareable report by slug."""
    report = crud.get_report_by_slug(db, slug)
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Increment view counts
    crud.increment_report_view_count(db, report.id)
    crud.increment_view_count(db, report.analysis_id)
    
    return schemas.ReportResponse(
        username=report.analysis.github_username,
        analysis=_build_analysis_result(report.analysis),
        view_count=report.view_count
    )


@router.get("/leaderboard", response_model=schemas.LeaderboardResponse)
def get_leaderboard(
    limit: int = Query(50, le=100),
    language: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get leaderboard of top GitHub profiles."""
    entries_db = crud.get_leaderboard(db, limit, language)
    
    entries = []
    for entry in entries_db:
        profile_data = entry.analysis_result.get("profile_data", {})
        entries.append(schemas.LeaderboardEntry(
            username=entry.github_username,
            overall_score=entry.overall_score,
            badge=entry.badge_tier,
            avatar_url=profile_data.get("avatar_url"),
            analyzed_at=entry.analyzed_at
        ))
    
    return schemas.LeaderboardResponse(
        entries=entries,
        total=len(entries)
    )


@router.get("/compare", response_model=schemas.ComparisonResponse)
async def compare_profiles(
    user1: str = Query(..., description="First GitHub username"),
    user2: str = Query(..., description="Second GitHub username"),
    db: Session = Depends(get_db)
):
    """Compare two GitHub profiles."""
    # Get or analyze both profiles
    analysis1 = crud.get_analysis_by_username(db, user1)
    analysis2 = crud.get_analysis_by_username(db, user2)
    
    # If not cached, we'd need to analyze - for simplicity, return error
    if not analysis1:
        raise HTTPException(
            status_code=404,
            detail=f"Profile '{user1}' not analyzed yet. Please analyze first."
        )
    if not analysis2:
        raise HTTPException(
            status_code=404,
            detail=f"Profile '{user2}' not analyzed yet. Please analyze first."
        )
    
    # Calculate differences
    differences = {
        "score_difference": analysis1.overall_score - analysis2.overall_score,
        "winner": user1 if analysis1.overall_score > analysis2.overall_score else user2,
        "category_comparisons": _compare_categories(
            analysis1.analysis_result["category_scores"],
            analysis2.analysis_result["category_scores"]
        )
    }
    
    return schemas.ComparisonResponse(
        user1=_build_analysis_result(analysis1),
        user2=_build_analysis_result(analysis2),
        differences=differences
    )


@router.get("/health", response_model=schemas.HealthResponse)
def health_check(db: Session = Depends(get_db)):
    """Health check endpoint."""
    from datetime import datetime, timezone
    
    # Check database
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"
    
    # Check GitHub API (simple check)
    github_status = "healthy" if github_service.headers else "unhealthy"
    
    return schemas.HealthResponse(
        status="healthy" if db_status == "healthy" else "degraded",
        timestamp=datetime.now(timezone.utc),
        database=db_status,
        github_api=github_status
    )


# Helper functions

def _build_analysis_result(analysis: models.AnalysisCache) -> schemas.AnalysisResult:
    """Build AnalysisResult from database model."""
    result = analysis.analysis_result
    
    return schemas.AnalysisResult(
        overall_score=analysis.overall_score,
        badge=analysis.badge_tier,
        category_scores=schemas.CategoryScores(**result["category_scores"]),
        strengths=[schemas.Strength(**s) for s in result.get("strengths", [])],
        improvements=[schemas.Improvement(**i) for i in result.get("improvements", [])],
        languages=[schemas.LanguageInfo(**l) for l in result.get("languages", [])],
        top_repositories=[schemas.RepositoryInfo(**r) for r in result.get("top_repositories", [])],
        profile_data=result.get("profile_data", {}),
        commit_data=result.get("commit_data", {}),
        analyzed_at=analysis.analyzed_at,
        cache_expires_at=analysis.cache_expires_at
    )


def _extract_language_data(repos: list) -> list:
    """Extract language data from repositories."""
    language_bytes = Counter()
    
    for repo in repos:
        languages = repo.get("languages", {})
        language_bytes.update(languages)
    
    total_bytes = sum(language_bytes.values())
    if total_bytes == 0:
        return []
    
    language_data = [
        {
            "language_name": lang,
            "percentage": round((bytes_count / total_bytes) * 100, 2),
            "bytes_of_code": bytes_count
        }
        for lang, bytes_count in language_bytes.most_common(10)
    ]
    
    return language_data


def _extract_top_repositories(repos: list) -> list:
    """Extract top repositories by stars."""
    sorted_repos = sorted(
        repos,
        key=lambda r: r.get("stargazers_count", 0),
        reverse=True
    )
    
    top_repos = []
    for repo in sorted_repos[:5]:
        top_repos.append({
            "repo_name": repo["name"],
            "description": repo.get("description"),
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0),
            "language": repo.get("language"),
            "url": repo.get("html_url", "")
        })
    
    return top_repos


def _extract_profile_data(user: dict) -> dict:
    """Extract profile data for frontend display."""
    return {
        "name": user.get("name"),
        "bio": user.get("bio"),
        "location": user.get("location"),
        "company": user.get("company"),
        "website": user.get("blog"),
        "twitter": user.get("twitter_username"),
        "email": user.get("email"),
        "avatar_url": user.get("avatar_url"),
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "public_repos": user.get("public_repos", 0),
        "public_gists": user.get("public_gists", 0),
        "created_at": user.get("created_at"),
        "updated_at": user.get("updated_at")
    }


def _extract_commit_data(repos: list, events: list) -> dict:
    """Extract commit data for visualizations."""
    from datetime import datetime, timedelta, timezone
    
    # Monthly commits for last 12 months
    monthly_commits = {}
    now = datetime.now(timezone.utc)
    
    for event in events:
        if event.get("type") == "PushEvent":
            try:
                event_date = datetime.strptime(
                    event.get("created_at", ""),
                    "%Y-%m-%dT%H:%M:%SZ"
                )
                if event_date > now - timedelta(days=365):
                    month_key = event_date.strftime("%Y-%m")
                    monthly_commits[month_key] = monthly_commits.get(month_key, 0) + 1
            except:
                pass
    
    # Generate all months for last 12 months
    monthly_data = []
    for i in range(12):
        date = now - timedelta(days=30 * i)
        month_key = date.strftime("%Y-%m")
        monthly_data.append({
            "month": month_key,
            "commits": monthly_commits.get(month_key, 0)
        })
    
    monthly_data.reverse()
    
    return {
        "monthly_commits": monthly_data,
        "total_commits": sum(monthly_commits.values()),
        "active_days": len(set(e.get("created_at", "")[:10] for e in events))
    }


def _compare_categories(cat1: dict, cat2: dict) -> dict:
    """Compare category scores between two profiles."""
    comparisons = {}
    
    for category in cat1.keys():
        score1 = cat1[category]["score"]
        score2 = cat2[category]["score"]
        
        comparisons[category] = {
            "user1_score": score1,
            "user2_score": score2,
            "difference": score1 - score2,
            "winner": "user1" if score1 > score2 else "user2" if score2 > score1 else "tie"
        }
    
    return comparisons

