"""Pytest configuration and fixtures."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app

# Test database URL
TEST_DATABASE_URL = "sqlite:///./test.db"

# Create test engine
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create test database."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create test client."""
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_github_data():
    """Sample GitHub data for testing."""
    return {
        "user": {
            "login": "testuser",
            "name": "Test User",
            "bio": "A test developer",
            "location": "Test City",
            "company": "Test Company",
            "blog": "https://test.com",
            "email": "test@example.com",
            "avatar_url": "https://avatar.com/test",
            "followers": 100,
            "following": 50,
            "public_repos": 20,
            "public_gists": 5,
            "created_at": "2020-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z"
        },
        "repositories": [
            {
                "name": "test-repo-1",
                "description": "A test repository",
                "fork": False,
                "stargazers_count": 50,
                "forks_count": 10,
                "language": "Python",
                "html_url": "https://github.com/testuser/test-repo-1",
                "has_readme": True,
                "has_license": True,
                "has_gitignore": True,
                "has_ci": True,
                "has_docs": True,
                "languages": {"Python": 10000, "JavaScript": 5000},
                "recent_commits": [
                    {
                        "commit": {
                            "message": "feat: add new feature"
                        }
                    },
                    {
                        "commit": {
                            "message": "fix: resolve bug"
                        }
                    }
                ]
            },
            {
                "name": "test-repo-2",
                "description": "Another test repository",
                "fork": False,
                "stargazers_count": 25,
                "forks_count": 5,
                "language": "JavaScript",
                "html_url": "https://github.com/testuser/test-repo-2",
                "has_readme": True,
                "has_license": False,
                "has_gitignore": True,
                "has_ci": False,
                "has_docs": False,
                "languages": {"JavaScript": 8000, "TypeScript": 3000},
                "recent_commits": []
            }
        ],
        "events": [
            {
                "type": "PushEvent",
                "created_at": "2024-01-15T12:00:00Z"
            },
            {
                "type": "PushEvent",
                "created_at": "2024-01-10T12:00:00Z"
            },
            {
                "type": "IssuesEvent",
                "created_at": "2024-01-05T12:00:00Z"
            }
        ]
    }

