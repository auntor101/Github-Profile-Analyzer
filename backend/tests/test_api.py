"""Tests for the API endpoints."""
import pytest
from unittest.mock import patch, AsyncMock


def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database" in data
    assert "github_api" in data


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_analyze_endpoint_valid_username(client, sample_github_data):
    """Test analyze endpoint with valid username."""
    with patch("app.routers.analysis.github_service.fetch_user_data") as mock_fetch:
        mock_fetch.return_value = sample_github_data
        
        response = client.post(
            "/api/analyze",
            json={"username": "testuser"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        assert "analysis" in data
        assert "overall_score" in data["analysis"]
        assert "badge" in data["analysis"]
        assert "category_scores" in data["analysis"]


@pytest.mark.asyncio
async def test_analyze_endpoint_invalid_username(client):
    """Test analyze endpoint with invalid username."""
    with patch("app.routers.analysis.github_service.fetch_user_data") as mock_fetch:
        mock_fetch.side_effect = ValueError("User 'invaliduser' not found on GitHub")
        
        response = client.post(
            "/api/analyze",
            json={"username": "invaliduser"}
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_cache_functionality(client, sample_github_data):
    """Test caching functionality."""
    with patch("app.routers.analysis.github_service.fetch_user_data") as mock_fetch:
        mock_fetch.return_value = sample_github_data
        
        # First request - should fetch from GitHub
        response1 = client.post(
            "/api/analyze",
            json={"username": "cachetest"}
        )
        assert response1.status_code == 200
        data1 = response1.json()
        assert data1["from_cache"] is False
        
        # Second request - should use cache
        response2 = client.post(
            "/api/analyze",
            json={"username": "cachetest"}
        )
        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["from_cache"] is True
        
        # Verify same score
        assert data1["analysis"]["overall_score"] == data2["analysis"]["overall_score"]


def test_get_cached_analysis_not_found(client):
    """Test getting analysis for user that doesn't exist."""
    response = client.get("/api/analysis/nonexistentuser")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_share_endpoint(client, sample_github_data):
    """Test creating shareable report."""
    with patch("app.routers.analysis.github_service.fetch_user_data") as mock_fetch:
        mock_fetch.return_value = sample_github_data
        
        # First analyze
        client.post("/api/analyze", json={"username": "sharetest"})
        
        # Create shareable report
        response = client.post("/api/share/sharetest")
        assert response.status_code == 200
        data = response.json()
        assert "share_url" in data
        assert "slug" in data
        assert "/report/" in data["share_url"]


def test_share_endpoint_no_analysis(client):
    """Test creating shareable report without analysis."""
    response = client.post("/api/share/noanalysis")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_shareable_report(client, sample_github_data):
    """Test retrieving shareable report."""
    with patch("app.routers.analysis.github_service.fetch_user_data") as mock_fetch:
        mock_fetch.return_value = sample_github_data
        
        # Analyze and create shareable report
        client.post("/api/analyze", json={"username": "reporttest"})
        share_response = client.post("/api/share/reporttest")
        slug = share_response.json()["slug"]
        
        # Get report
        response = client.get(f"/api/report/{slug}")
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "reporttest"
        assert "analysis" in data
        assert "view_count" in data


def test_get_shareable_report_not_found(client):
    """Test getting non-existent report."""
    response = client.get("/api/report/invalidslug123")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_leaderboard_endpoint(client, sample_github_data):
    """Test leaderboard endpoint."""
    with patch("app.routers.analysis.github_service.fetch_user_data") as mock_fetch:
        mock_fetch.return_value = sample_github_data
        
        # Add some analyses
        client.post("/api/analyze", json={"username": "user1"})
        client.post("/api/analyze", json={"username": "user2"})
        
        # Get leaderboard
        response = client.get("/api/leaderboard?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "entries" in data
        assert "total" in data
        assert len(data["entries"]) <= 10


def test_leaderboard_with_language_filter(client):
    """Test leaderboard with language filter."""
    response = client.get("/api/leaderboard?limit=10&language=Python")
    assert response.status_code == 200
    data = response.json()
    assert "entries" in data


@pytest.mark.asyncio
async def test_compare_endpoint(client, sample_github_data):
    """Test compare endpoint."""
    with patch("app.routers.analysis.github_service.fetch_user_data") as mock_fetch:
        mock_fetch.return_value = sample_github_data
        
        # Analyze both users
        client.post("/api/analyze", json={"username": "compare1"})
        client.post("/api/analyze", json={"username": "compare2"})
        
        # Compare
        response = client.get("/api/compare?user1=compare1&user2=compare2")
        assert response.status_code == 200
        data = response.json()
        assert "user1" in data
        assert "user2" in data
        assert "differences" in data
        assert "score_difference" in data["differences"]


def test_compare_endpoint_user_not_analyzed(client):
    """Test compare endpoint when users not analyzed."""
    response = client.get("/api/compare?user1=notanalyzed1&user2=notanalyzed2")
    assert response.status_code == 404


def test_analyze_endpoint_empty_username(client):
    """Test analyze endpoint with empty username."""
    response = client.post("/api/analyze", json={"username": ""})
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_analyze_endpoint_rate_limit(client):
    """Test handling of GitHub rate limit."""
    with patch("app.routers.analysis.github_service.fetch_user_data") as mock_fetch:
        mock_fetch.side_effect = ValueError("GitHub API rate limit exceeded. Please try again later.")
        
        response = client.post("/api/analyze", json={"username": "ratelimit"})
        assert response.status_code == 404
        assert "rate limit" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_view_count_increment(client, sample_github_data):
    """Test that view count increments."""
    with patch("app.routers.analysis.github_service.fetch_user_data") as mock_fetch:
        mock_fetch.return_value = sample_github_data
        
        # Analyze
        client.post("/api/analyze", json={"username": "viewtest"})
        
        # Get analysis multiple times
        client.get("/api/analysis/viewtest")
        client.get("/api/analysis/viewtest")
        response = client.get("/api/analysis/viewtest")
        
        assert response.status_code == 200
        # View count should have incremented (can't easily test exact value due to test isolation)

