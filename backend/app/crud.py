"""CRUD operations for database."""
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app import models, schemas
from app.config import settings


def get_analysis_by_username(db: Session, username: str) -> Optional[models.AnalysisCache]:
    """Get cached analysis by GitHub username."""
    analysis = db.query(models.AnalysisCache).filter(
        models.AnalysisCache.github_username == username
    ).first()
    
    if analysis and analysis.is_expired():
        return None
    
    return analysis


def create_or_update_analysis(
    db: Session,
    username: str,
    raw_data: dict,
    analysis_result: dict,
    overall_score: int,
    badge: str,
    languages: List[dict],
    repositories: List[dict]
) -> models.AnalysisCache:
    """Create or update analysis cache."""
    # Check if exists
    existing = db.query(models.AnalysisCache).filter(
        models.AnalysisCache.github_username == username
    ).first()
    
    if existing:
        # Update existing
        existing.raw_data = raw_data
        existing.analysis_result = analysis_result
        existing.overall_score = overall_score
        existing.badge_tier = badge
        existing.analyzed_at = datetime.now(timezone.utc)
        existing.cache_expires_at = datetime.now(timezone.utc) + timedelta(
            hours=settings.CACHE_EXPIRATION_HOURS
        )
        
        # Delete old languages and repos
        db.query(models.TopLanguage).filter(
            models.TopLanguage.analysis_id == existing.id
        ).delete()
        db.query(models.TopRepository).filter(
            models.TopRepository.analysis_id == existing.id
        ).delete()
        
        analysis = existing
    else:
        # Create new
        analysis = models.AnalysisCache(
            github_username=username,
            raw_data=raw_data,
            analysis_result=analysis_result,
            overall_score=overall_score,
            badge_tier=badge
        )
        db.add(analysis)
        db.flush()
    
    # Add languages
    for lang in languages:
        db_lang = models.TopLanguage(
            analysis_id=analysis.id,
            language_name=lang["language_name"],
            percentage=lang["percentage"],
            bytes_of_code=lang["bytes_of_code"]
        )
        db.add(db_lang)
    
    # Add top repositories
    for repo in repositories[:5]:
        db_repo = models.TopRepository(
            analysis_id=analysis.id,
            repo_name=repo["repo_name"],
            description=repo.get("description"),
            stars=repo["stars"],
            forks=repo["forks"],
            language=repo.get("language"),
            url=repo["url"]
        )
        db.add(db_repo)
    
    db.commit()
    db.refresh(analysis)
    return analysis


def increment_view_count(db: Session, analysis_id: int):
    """Increment view count for analysis."""
    analysis = db.query(models.AnalysisCache).filter(
        models.AnalysisCache.id == analysis_id
    ).first()
    
    if analysis:
        analysis.view_count += 1
        db.commit()


def create_shareable_report(
    db: Session,
    analysis_id: int
) -> models.ShareableReport:
    """Create shareable report."""
    # Generate unique slug
    slug = secrets.token_urlsafe(16)
    
    report = models.ShareableReport(
        unique_slug=slug,
        analysis_id=analysis_id
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def get_report_by_slug(db: Session, slug: str) -> Optional[models.ShareableReport]:
    """Get shareable report by slug."""
    return db.query(models.ShareableReport).filter(
        models.ShareableReport.unique_slug == slug
    ).first()


def increment_report_view_count(db: Session, report_id: int):
    """Increment view count for report."""
    report = db.query(models.ShareableReport).filter(
        models.ShareableReport.id == report_id
    ).first()
    
    if report:
        report.view_count += 1
        db.commit()


def get_leaderboard(
    db: Session,
    limit: int = 50,
    language: Optional[str] = None
) -> List[models.AnalysisCache]:
    """Get leaderboard of top profiles."""
    query = db.query(models.AnalysisCache).filter(
        models.AnalysisCache.cache_expires_at > datetime.now(timezone.utc)
    )
    
    if language:
        # Filter by language (join with TopLanguage table)
        query = query.join(models.TopLanguage).filter(
            models.TopLanguage.language_name.ilike(f"%{language}%")
        )
    
    return query.order_by(
        desc(models.AnalysisCache.overall_score)
    ).limit(limit).all()

