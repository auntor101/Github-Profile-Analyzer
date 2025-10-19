"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    """Request to analyze a GitHub username."""
    username: str = Field(..., min_length=1, max_length=39, description="GitHub username")


class LanguageInfo(BaseModel):
    """Programming language information."""
    language_name: str
    percentage: float
    bytes_of_code: int


class RepositoryInfo(BaseModel):
    """Repository information."""
    repo_name: str
    description: Optional[str]
    stars: int
    forks: int
    language: Optional[str]
    url: str


class CategoryScore(BaseModel):
    """Individual category score."""
    score: float
    max_score: float
    percentage: float
    metrics: Dict[str, Any]
    suggestions: List[str]


class CategoryScores(BaseModel):
    """All category scores."""
    code_quality: CategoryScore
    commit_consistency: CategoryScore
    project_diversity: CategoryScore
    community_impact: CategoryScore
    tech_stack: CategoryScore
    profile_completeness: CategoryScore


class Strength(BaseModel):
    """User strength."""
    title: str
    description: str
    icon: str


class Improvement(BaseModel):
    """Improvement suggestion."""
    title: str
    description: str
    actionable_tip: str
    priority: str  # high, medium, low


class AnalysisResult(BaseModel):
    """Complete analysis result."""
    overall_score: int
    badge: str
    category_scores: CategoryScores
    strengths: List[Strength]
    improvements: List[Improvement]
    languages: List[LanguageInfo]
    top_repositories: List[RepositoryInfo]
    profile_data: Dict[str, Any]
    commit_data: Dict[str, Any]
    analyzed_at: datetime
    cache_expires_at: datetime


class AnalysisResponse(BaseModel):
    """Response from analyze endpoint."""
    username: str
    analysis: AnalysisResult
    from_cache: bool


class ShareRequest(BaseModel):
    """Request to create shareable report."""
    username: str


class ShareResponse(BaseModel):
    """Response with shareable URL."""
    share_url: str
    slug: str


class ReportResponse(BaseModel):
    """Shareable report response."""
    username: str
    analysis: AnalysisResult
    view_count: int


class LeaderboardEntry(BaseModel):
    """Leaderboard entry."""
    username: str
    overall_score: int
    badge: str
    avatar_url: Optional[str]
    analyzed_at: datetime


class LeaderboardResponse(BaseModel):
    """Leaderboard response."""
    entries: List[LeaderboardEntry]
    total: int


class ComparisonResponse(BaseModel):
    """Comparison of two users."""
    user1: AnalysisResult
    user2: AnalysisResult
    differences: Dict[str, Any]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    database: str
    github_api: str


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    detail: Optional[str] = None
    status_code: int

