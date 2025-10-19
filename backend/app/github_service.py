"""GitHub API service for fetching user data."""
import asyncio
import httpx
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any, Optional
from app.config import settings


class GitHubService:
    """Service for interacting with GitHub API."""
    
    def __init__(self):
        """Initialize GitHub service."""
        self.base_url = settings.GITHUB_API_BASE
        self.graphql_url = settings.GITHUB_GRAPHQL_API
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
        }
        if settings.GITHUB_TOKEN:
            self.headers["Authorization"] = f"token {settings.GITHUB_TOKEN}"
    
    async def fetch_user_data(self, username: str) -> Dict[str, Any]:
        """Fetch comprehensive user data from GitHub."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Fetch all data concurrently
            user_task = self._fetch_user_profile(client, username)
            repos_task = self._fetch_all_repositories(client, username)
            events_task = self._fetch_user_events(client, username)
            
            user, repos, events = await asyncio.gather(
                user_task, repos_task, events_task, return_exceptions=True
            )
            
            # Handle errors
            if isinstance(user, Exception):
                raise user
            if isinstance(repos, Exception):
                repos = []
            if isinstance(events, Exception):
                events = []
            
            # Fetch detailed repo data
            repo_details = await self._fetch_repository_details(client, username, repos)
            
            return {
                "user": user,
                "repositories": repo_details,
                "events": events,
                "fetched_at": datetime.now(timezone.utc).isoformat()
            }
    
    async def _fetch_user_profile(self, client: httpx.AsyncClient, username: str) -> Dict[str, Any]:
        """Fetch user profile information."""
        url = f"{self.base_url}/users/{username}"
        response = await client.get(url, headers=self.headers)
        
        if response.status_code == 404:
            raise ValueError(f"User '{username}' not found on GitHub")
        elif response.status_code == 403:
            raise ValueError("GitHub API rate limit exceeded. Please try again later.")
        
        response.raise_for_status()
        return response.json()
    
    async def _fetch_all_repositories(
        self, 
        client: httpx.AsyncClient, 
        username: str,
        max_repos: int = 100
    ) -> List[Dict[str, Any]]:
        """Fetch all user repositories (paginated)."""
        repos = []
        page = 1
        per_page = 100
        
        while len(repos) < max_repos:
            url = f"{self.base_url}/users/{username}/repos"
            params = {
                "page": page,
                "per_page": per_page,
                "sort": "updated",
                "direction": "desc"
            }
            
            response = await client.get(url, headers=self.headers, params=params)
            if response.status_code != 200:
                break
            
            page_repos = response.json()
            if not page_repos:
                break
            
            repos.extend(page_repos)
            page += 1
            
            # Limit to avoid excessive API calls
            if len(page_repos) < per_page:
                break
        
        return repos[:max_repos]
    
    async def _fetch_user_events(
        self, 
        client: httpx.AsyncClient, 
        username: str
    ) -> List[Dict[str, Any]]:
        """Fetch user events for activity analysis."""
        url = f"{self.base_url}/users/{username}/events/public"
        params = {"per_page": 100}
        
        response = await client.get(url, headers=self.headers, params=params)
        if response.status_code != 200:
            return []
        
        return response.json()
    
    async def _fetch_repository_details(
        self, 
        client: httpx.AsyncClient, 
        username: str,
        repos: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Fetch detailed information for repositories."""
        detailed_repos = []
        
        # Limit to top 30 repos to avoid rate limits
        top_repos = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:30]
        
        for repo in top_repos:
            repo_name = repo["name"]
            
            # Fetch languages
            languages = await self._fetch_repo_languages(client, username, repo_name)
            
            # Fetch recent commits (sample for commit message analysis)
            commits = await self._fetch_recent_commits(client, username, repo_name)
            
            # Check for README
            has_readme = await self._check_file_exists(client, username, repo_name, "README.md")
            if not has_readme:
                has_readme = await self._check_file_exists(client, username, repo_name, "README.rst")
                if not has_readme:
                    has_readme = await self._check_file_exists(client, username, repo_name, "README")
            
            # Check for LICENSE
            has_license = await self._check_file_exists(client, username, repo_name, "LICENSE")
            if not has_license:
                has_license = await self._check_file_exists(client, username, repo_name, "LICENSE.md")
            
            # Check for .gitignore
            has_gitignore = await self._check_file_exists(client, username, repo_name, ".gitignore")
            
            # Check for CI/CD
            has_ci = await self._check_ci_setup(client, username, repo_name)
            
            # Check for docs folder
            has_docs = await self._check_file_exists(client, username, repo_name, "docs")
            
            detailed_repos.append({
                **repo,
                "languages": languages,
                "recent_commits": commits,
                "has_readme": has_readme,
                "has_license": has_license,
                "has_gitignore": has_gitignore,
                "has_ci": has_ci,
                "has_docs": has_docs
            })
        
        # Add basic info for remaining repos
        for repo in repos:
            if repo not in top_repos:
                detailed_repos.append({
                    **repo,
                    "languages": {},
                    "recent_commits": [],
                    "has_readme": False,
                    "has_license": False,
                    "has_gitignore": False,
                    "has_ci": False,
                    "has_docs": False
                })
        
        return detailed_repos
    
    async def _fetch_repo_languages(
        self, 
        client: httpx.AsyncClient, 
        username: str, 
        repo_name: str
    ) -> Dict[str, int]:
        """Fetch language breakdown for a repository."""
        url = f"{self.base_url}/repos/{username}/{repo_name}/languages"
        
        try:
            response = await client.get(url, headers=self.headers)
            if response.status_code == 200:
                return response.json()
        except (httpx.HTTPError, httpx.TimeoutException, Exception):
            pass
        
        return {}
    
    async def _fetch_recent_commits(
        self, 
        client: httpx.AsyncClient, 
        username: str, 
        repo_name: str,
        count: int = 10
    ) -> List[Dict[str, Any]]:
        """Fetch recent commits for commit message analysis."""
        url = f"{self.base_url}/repos/{username}/{repo_name}/commits"
        params = {"per_page": count}
        
        try:
            response = await client.get(url, headers=self.headers, params=params)
            if response.status_code == 200:
                return response.json()
        except (httpx.HTTPError, httpx.TimeoutException, Exception):
            pass
        
        return []
    
    async def _check_file_exists(
        self, 
        client: httpx.AsyncClient, 
        username: str, 
        repo_name: str, 
        file_path: str
    ) -> bool:
        """Check if a file exists in the repository."""
        url = f"{self.base_url}/repos/{username}/{repo_name}/contents/{file_path}"
        
        try:
            response = await client.get(url, headers=self.headers)
            return response.status_code == 200
        except (httpx.HTTPError, httpx.TimeoutException, Exception):
            return False
    
    async def _check_ci_setup(
        self, 
        client: httpx.AsyncClient, 
        username: str, 
        repo_name: str
    ) -> bool:
        """Check if repository has CI/CD setup."""
        # Check for GitHub Actions
        github_actions = await self._check_file_exists(
            client, username, repo_name, ".github/workflows"
        )
        if github_actions:
            return True
        
        # Check for Travis CI
        travis = await self._check_file_exists(
            client, username, repo_name, ".travis.yml"
        )
        if travis:
            return True
        
        # Check for CircleCI
        circleci = await self._check_file_exists(
            client, username, repo_name, ".circleci/config.yml"
        )
        if circleci:
            return True
        
        return False
    
    def extract_commit_messages(self, repos: List[Dict[str, Any]]) -> List[str]:
        """Extract commit messages from repository data."""
        messages = []
        for repo in repos:
            for commit in repo.get("recent_commits", []):
                if commit.get("commit") and commit["commit"].get("message"):
                    messages.append(commit["commit"]["message"])
        return messages


# Global instance
github_service = GitHubService()

