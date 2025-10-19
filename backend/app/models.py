"""SQLAlchemy database models."""
from datetime import datetime, timedelta, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, JSON
from sqlalchemy.orm import relationship
from app.database import Base
from app.config import settings


class AnalysisCache(Base):
    """Store analyzed GitHub profiles with caching."""
    
    __tablename__ = "analysis_cache"
    
    id = Column(Integer, primary_key=True, index=True)
    github_username = Column(String(255), unique=True, index=True, nullable=False)
    raw_data = Column(JSON, nullable=False)  # Full GitHub API response
    analysis_result = Column(JSON, nullable=False)  # Calculated scores
    overall_score = Column(Integer, nullable=False)
    badge_tier = Column(String(50), nullable=False)
    analyzed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    cache_expires_at = Column(DateTime, nullable=False)
    view_count = Column(Integer, default=0)
    
    # Relationships
    languages = relationship("TopLanguage", back_populates="analysis", cascade="all, delete-orphan")
    repositories = relationship("TopRepository", back_populates="analysis", cascade="all, delete-orphan")
    shareable_reports = relationship("ShareableReport", back_populates="analysis", cascade="all, delete-orphan")
    
    def __init__(self, **kwargs):
        """Initialize with automatic cache expiration."""
        super().__init__(**kwargs)
        if not self.cache_expires_at:
            self.cache_expires_at = datetime.now(timezone.utc) + timedelta(
                hours=settings.CACHE_EXPIRATION_HOURS
            )
    
    def is_expired(self) -> bool:
        """Check if cache has expired."""
        return datetime.now(timezone.utc) > self.cache_expires_at


class TopLanguage(Base):
    """Store top programming languages for each analysis."""
    
    __tablename__ = "top_languages"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analysis_cache.id"), nullable=False)
    language_name = Column(String(100), nullable=False)
    percentage = Column(Float, nullable=False)
    bytes_of_code = Column(Integer, nullable=False)
    
    # Relationships
    analysis = relationship("AnalysisCache", back_populates="languages")


class TopRepository(Base):
    """Store top repositories for each analysis."""
    
    __tablename__ = "top_repositories"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analysis_cache.id"), nullable=False)
    repo_name = Column(String(255), nullable=False)
    description = Column(Text)
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    language = Column(String(100))
    url = Column(String(500), nullable=False)
    
    # Relationships
    analysis = relationship("AnalysisCache", back_populates="repositories")


class ShareableReport(Base):
    """Store shareable report URLs."""
    
    __tablename__ = "shareable_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    unique_slug = Column(String(255), unique=True, index=True, nullable=False)
    analysis_id = Column(Integer, ForeignKey("analysis_cache.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    view_count = Column(Integer, default=0)
    
    # Relationships
    analysis = relationship("AnalysisCache", back_populates="shareable_reports")

