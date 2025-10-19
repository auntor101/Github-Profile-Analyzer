"""Tests for the scoring engine."""
import pytest
from app.scoring_engine import scoring_engine


def test_calculate_code_quality_with_readmes(sample_github_data):
    """Test code quality calculation with README files."""
    repos = sample_github_data["repositories"]
    result = scoring_engine._calculate_code_quality(repos)
    
    assert result["score"] > 0
    assert result["max_score"] == 25
    assert result["percentage"] >= 0
    assert "metrics" in result
    assert result["metrics"]["readme_percentage"] > 0


def test_calculate_code_quality_without_readmes():
    """Test code quality calculation without README files."""
    repos = [
        {
            "fork": False,
            "has_readme": False,
            "has_license": False,
            "has_ci": False,
            "has_docs": False
        }
    ]
    result = scoring_engine._calculate_code_quality(repos)
    
    assert result["score"] < 5
    assert result["max_score"] == 25
    assert len(result["suggestions"]) > 0


def test_commit_consistency_regular_commits(sample_github_data):
    """Test commit consistency with regular commits."""
    repos = sample_github_data["repositories"]
    events = sample_github_data["events"]
    result = scoring_engine._calculate_commit_consistency(repos, events)
    
    assert result["score"] >= 0
    assert result["max_score"] == 20
    assert "metrics" in result
    assert "active_months_last_year" in result["metrics"]


def test_commit_consistency_inactive_user():
    """Test commit consistency for inactive user."""
    result = scoring_engine._calculate_commit_consistency([], [])
    
    assert result["score"] == 0
    assert result["max_score"] == 20
    assert len(result["suggestions"]) > 0


def test_project_diversity_multiple_languages(sample_github_data):
    """Test project diversity with multiple languages."""
    repos = sample_github_data["repositories"]
    result = scoring_engine._calculate_project_diversity(repos)
    
    assert result["score"] > 0
    assert result["max_score"] == 20
    assert result["metrics"]["total_languages"] > 0
    assert len(result["metrics"]["languages_list"]) > 0


def test_project_diversity_single_language():
    """Test project diversity with single language."""
    repos = [
        {
            "fork": False,
            "name": "test-repo",
            "description": "Test",
            "languages": {"Python": 10000}
        }
    ]
    result = scoring_engine._calculate_project_diversity(repos)
    
    assert result["score"] > 0
    assert result["metrics"]["total_languages"] == 1


def test_community_impact(sample_github_data):
    """Test community impact calculation."""
    user = sample_github_data["user"]
    repos = sample_github_data["repositories"]
    events = sample_github_data["events"]
    
    result = scoring_engine._calculate_community_impact(user, repos, events)
    
    assert result["score"] > 0
    assert result["max_score"] == 15
    assert result["metrics"]["total_stars"] > 0
    assert result["metrics"]["followers"] == 100


def test_tech_stack_score(sample_github_data):
    """Test tech stack score calculation."""
    repos = sample_github_data["repositories"]
    result = scoring_engine._calculate_tech_stack_score(repos)
    
    assert result["score"] > 0
    assert result["max_score"] == 10
    assert "top_languages" in result["metrics"]


def test_profile_completeness(sample_github_data):
    """Test profile completeness calculation."""
    user = sample_github_data["user"]
    repos = sample_github_data["repositories"]
    
    result = scoring_engine._calculate_profile_completeness(user, repos)
    
    assert result["score"] > 0
    assert result["max_score"] == 10
    assert result["metrics"]["has_bio"] is True
    assert result["metrics"]["has_location"] is True


def test_badge_assignment_platinum():
    """Test badge assignment for platinum tier."""
    badge = scoring_engine._assign_badge(85)
    assert badge == "Platinum"


def test_badge_assignment_gold():
    """Test badge assignment for gold tier."""
    badge = scoring_engine._assign_badge(70)
    assert badge == "Gold"


def test_badge_assignment_silver():
    """Test badge assignment for silver tier."""
    badge = scoring_engine._assign_badge(50)
    assert badge == "Silver"


def test_badge_assignment_bronze():
    """Test badge assignment for bronze tier."""
    badge = scoring_engine._assign_badge(30)
    assert badge == "Bronze"


def test_suggest_improvements_low_scores():
    """Test improvement suggestions for low scores."""
    category_scores = {
        "code_quality": {
            "score": 5,
            "max_score": 25,
            "percentage": 20,
            "suggestions": ["Improve code quality"]
        },
        "commit_consistency": {
            "score": 3,
            "max_score": 20,
            "percentage": 15,
            "suggestions": ["Commit more regularly"]
        },
        "project_diversity": {
            "score": 4,
            "max_score": 20,
            "percentage": 20,
            "suggestions": ["Diversify projects"]
        },
        "community_impact": {
            "score": 2,
            "max_score": 15,
            "percentage": 13,
            "suggestions": ["Increase community engagement"]
        },
        "tech_stack": {
            "score": 3,
            "max_score": 10,
            "percentage": 30,
            "suggestions": ["Learn modern tech"]
        },
        "profile_completeness": {
            "score": 4,
            "max_score": 10,
            "percentage": 40,
            "suggestions": ["Complete profile"]
        }
    }
    
    improvements = scoring_engine._suggest_improvements(category_scores)
    
    assert len(improvements) > 0
    assert len(improvements) <= 3
    assert all("priority" in imp for imp in improvements)


def test_overall_score_calculation(sample_github_data):
    """Test overall score calculation."""
    result = scoring_engine.calculate_overall_score(sample_github_data)
    
    assert "overall_score" in result
    assert "badge" in result
    assert "category_scores" in result
    assert "strengths" in result
    assert "improvements" in result
    
    assert 0 <= result["overall_score"] <= 100
    assert result["badge"] in ["Bronze", "Silver", "Gold", "Platinum"]
    
    # Check all category scores
    categories = ["code_quality", "commit_consistency", "project_diversity",
                  "community_impact", "tech_stack", "profile_completeness"]
    for category in categories:
        assert category in result["category_scores"]
        assert "score" in result["category_scores"][category]
        assert "max_score" in result["category_scores"][category]


def test_analyze_commit_message_quality():
    """Test commit message quality analysis."""
    good_messages = [
        "feat: add new feature",
        "fix: resolve bug in login",
        "docs: update README",
        "refactor: improve performance"
    ]
    
    score = scoring_engine._analyze_commit_message_quality(good_messages)
    assert score > 0
    
    bad_messages = ["fix", "update", "wip", "..."]
    score_bad = scoring_engine._analyze_commit_message_quality(bad_messages)
    assert score_bad < score


def test_estimate_project_types():
    """Test project type estimation."""
    repos = [
        {
            "name": "web-app",
            "description": "A web application",
            "languages": {"JavaScript": 10000, "HTML": 5000}
        },
        {
            "name": "mobile-app",
            "description": "Mobile app for iOS",
            "languages": {"Swift": 8000}
        },
        {
            "name": "cli-tool",
            "description": "Command line tool",
            "languages": {"Python": 6000}
        }
    ]
    
    project_types = scoring_engine._estimate_project_types(repos)
    
    assert len(project_types) > 0
    assert "web" in project_types or "mobile" in project_types or "cli" in project_types


def test_empty_data_handling():
    """Test handling of empty data."""
    empty_data = {
        "user": {},
        "repositories": [],
        "events": []
    }
    
    result = scoring_engine.calculate_overall_score(empty_data)
    
    assert result["overall_score"] == 0
    assert result["badge"] == "Bronze"
    assert len(result["improvements"]) > 0

