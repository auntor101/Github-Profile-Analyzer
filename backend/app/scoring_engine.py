"""Scoring engine for calculating GitHub hirability scores."""
import re
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any, Tuple
from collections import Counter


class ScoringEngine:
    """Engine for calculating comprehensive GitHub profile scores."""
    
    # Conventional commit prefixes
    CONVENTIONAL_COMMITS = [
        "feat:", "fix:", "docs:", "style:", "refactor:",
        "test:", "chore:", "perf:", "ci:", "build:", "revert:"
    ]
    
    # In-demand technologies
    IN_DEMAND_TECH = {
        "JavaScript", "TypeScript", "Python", "Java", "Go", "Rust",
        "React", "Vue", "Angular", "Node.js", "Django", "Flask",
        "Docker", "Kubernetes", "AWS", "PostgreSQL", "MongoDB"
    }
    
    def calculate_overall_score(self, github_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate overall hirability score from GitHub data."""
        user = github_data.get("user", {})
        repos = github_data.get("repositories", [])
        events = github_data.get("events", [])
        
        # Calculate category scores
        code_quality = self._calculate_code_quality(repos)
        commit_consistency = self._calculate_commit_consistency(repos, events)
        project_diversity = self._calculate_project_diversity(repos)
        community_impact = self._calculate_community_impact(user, repos, events)
        tech_stack = self._calculate_tech_stack_score(repos)
        profile_completeness = self._calculate_profile_completeness(user, repos)
        
        # Calculate total score
        total_score = (
            code_quality["score"] +
            commit_consistency["score"] +
            project_diversity["score"] +
            community_impact["score"] +
            tech_stack["score"] +
            profile_completeness["score"]
        )
        
        # Assign badge
        badge = self._assign_badge(total_score)
        
        # Identify strengths and improvements
        category_scores = {
            "code_quality": code_quality,
            "commit_consistency": commit_consistency,
            "project_diversity": project_diversity,
            "community_impact": community_impact,
            "tech_stack": tech_stack,
            "profile_completeness": profile_completeness
        }
        
        strengths = self._identify_strengths(category_scores)
        improvements = self._suggest_improvements(category_scores)
        
        return {
            "overall_score": round(total_score),
            "badge": badge,
            "category_scores": category_scores,
            "strengths": strengths,
            "improvements": improvements
        }
    
    def _calculate_code_quality(self, repos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate code quality score (max 25 points)."""
        if not repos:
            return self._empty_category_score(25, "Code Quality")
        
        # Filter out forks for quality metrics
        own_repos = [r for r in repos if not r.get("fork", False)]
        if not own_repos:
            own_repos = repos  # Fallback if all are forks
        
        total_repos = len(own_repos)
        
        # README presence (7 points)
        readme_count = sum(1 for r in own_repos if r.get("has_readme", False))
        readme_score = min((readme_count / max(total_repos, 1)) * 7, 7)
        
        # License files (3 points)
        license_count = sum(1 for r in own_repos if r.get("has_license", False))
        license_score = min((license_count / max(total_repos, 1)) * 3, 3)
        
        # Documentation (5 points)
        docs_count = sum(1 for r in own_repos if r.get("has_docs", False))
        docs_score = min((docs_count / max(total_repos, 1)) * 5, 5)
        
        # CI/CD setup (5 points)
        ci_count = sum(1 for r in own_repos if r.get("has_ci", False))
        ci_score = min((ci_count / max(total_repos, 1)) * 5, 5)
        
        # Testing frameworks (5 points) - approximate by checking for test-related files
        # This is simplified; in reality would check package.json, requirements.txt, etc.
        test_score = min((ci_count / max(total_repos, 1)) * 5, 5)  # Using CI as proxy
        
        total = readme_score + license_score + docs_score + ci_score + test_score
        
        metrics = {
            "readme_percentage": round((readme_count / max(total_repos, 1)) * 100, 1),
            "license_percentage": round((license_count / max(total_repos, 1)) * 100, 1),
            "docs_percentage": round((docs_count / max(total_repos, 1)) * 100, 1),
            "ci_percentage": round((ci_count / max(total_repos, 1)) * 100, 1),
            "total_repos_analyzed": total_repos
        }
        
        suggestions = []
        if readme_score < 5:
            suggestions.append("Add comprehensive README files to more repositories")
        if license_score < 2:
            suggestions.append("Include LICENSE files to clarify usage rights")
        if ci_score < 3:
            suggestions.append("Set up CI/CD pipelines (GitHub Actions, Travis, etc.)")
        if docs_score < 3:
            suggestions.append("Create documentation folders for complex projects")
        
        return {
            "score": round(total, 2),
            "max_score": 25,
            "percentage": round((total / 25) * 100, 1),
            "metrics": metrics,
            "suggestions": suggestions if suggestions else ["Keep maintaining high code quality!"]
        }
    
    def _calculate_commit_consistency(
        self, 
        repos: List[Dict[str, Any]], 
        events: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate commit consistency score (max 20 points)."""
        if not repos:
            return self._empty_category_score(20, "Commit Consistency")
        
        # Analyze commit messages
        all_commits = []
        for repo in repos:
            all_commits.extend(repo.get("recent_commits", []))
        
        commit_messages = [
            c["commit"]["message"] for c in all_commits 
            if c.get("commit") and c["commit"].get("message")
        ]
        
        # Regular commits over last 12 months (10 points)
        # Use events as proxy for recent activity
        now = datetime.now(timezone.utc)
        recent_events = [
            e for e in events 
            if self._parse_github_date(e.get("created_at", "")) > now - timedelta(days=365)
        ]
        
        # Count push events per month
        monthly_commits = {}
        for event in recent_events:
            if event.get("type") in ["PushEvent", "CreateEvent"]:
                event_date = self._parse_github_date(event.get("created_at", ""))
                month_key = event_date.strftime("%Y-%m")
                monthly_commits[month_key] = monthly_commits.get(month_key, 0) + 1
        
        active_months = len(monthly_commits)
        consistency_score = min((active_months / 12) * 10, 10)
        
        # Commit message quality (5 points)
        message_quality_score = self._analyze_commit_message_quality(commit_messages)
        
        # Recent activity - last 30 days (5 points)
        recent_30_days = [
            e for e in events 
            if self._parse_github_date(e.get("created_at", "")) > now - timedelta(days=30)
        ]
        recent_activity_score = min((len(recent_30_days) / 10) * 5, 5)
        
        total = consistency_score + message_quality_score + recent_activity_score
        
        metrics = {
            "active_months_last_year": active_months,
            "total_recent_events": len(recent_events),
            "last_30_days_activity": len(recent_30_days),
            "commit_message_quality": round(message_quality_score, 2),
            "avg_commits_per_month": round(len(recent_events) / 12, 1)
        }
        
        suggestions = []
        if consistency_score < 7:
            suggestions.append("Commit more regularly throughout the year")
        if message_quality_score < 3:
            suggestions.append("Write better commit messages (use conventional commits)")
        if recent_activity_score < 3:
            suggestions.append("Increase recent coding activity")
        
        return {
            "score": round(total, 2),
            "max_score": 20,
            "percentage": round((total / 20) * 100, 1),
            "metrics": metrics,
            "suggestions": suggestions if suggestions else ["Excellent commit consistency!"]
        }
    
    def _calculate_project_diversity(self, repos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate project diversity score (max 20 points)."""
        if not repos:
            return self._empty_category_score(20, "Project Diversity")
        
        # Number of languages (8 points)
        all_languages = set()
        for repo in repos:
            languages = repo.get("languages", {})
            all_languages.update(languages.keys())
        
        language_count = len(all_languages)
        language_score = min((language_count / 10) * 8, 8)
        
        # Variety of project types (7 points)
        # Estimate based on repository names and descriptions
        project_types = self._estimate_project_types(repos)
        variety_score = min((len(project_types) / 5) * 7, 7)
        
        # Original vs forked ratio (5 points)
        original_repos = [r for r in repos if not r.get("fork", False)]
        fork_ratio = len(original_repos) / max(len(repos), 1)
        original_score = fork_ratio * 5
        
        total = language_score + variety_score + original_score
        
        metrics = {
            "total_languages": language_count,
            "languages_list": list(all_languages)[:10],
            "project_types": list(project_types),
            "original_repos": len(original_repos),
            "forked_repos": len(repos) - len(original_repos),
            "original_percentage": round(fork_ratio * 100, 1)
        }
        
        suggestions = []
        if language_score < 5:
            suggestions.append("Explore more programming languages")
        if variety_score < 4:
            suggestions.append("Work on diverse project types (web, CLI, libraries, etc.)")
        if original_score < 3:
            suggestions.append("Create more original projects vs. forking")
        
        return {
            "score": round(total, 2),
            "max_score": 20,
            "percentage": round((total / 20) * 100, 1),
            "metrics": metrics,
            "suggestions": suggestions if suggestions else ["Great project diversity!"]
        }
    
    def _calculate_community_impact(
        self, 
        user: Dict[str, Any], 
        repos: List[Dict[str, Any]], 
        events: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate community impact score (max 15 points)."""
        # Stars received (5 points)
        total_stars = sum(r.get("stargazers_count", 0) for r in repos)
        stars_score = min((total_stars / 100) * 5, 5)
        
        # Followers (3 points)
        followers = user.get("followers", 0)
        followers_score = min((followers / 50) * 3, 3)
        
        # Contributions to others' projects (7 points)
        # Count PR and issue events
        contribution_events = [
            e for e in events 
            if e.get("type") in ["PullRequestEvent", "IssuesEvent", "PullRequestReviewEvent"]
        ]
        contribution_score = min((len(contribution_events) / 20) * 7, 7)
        
        total = stars_score + followers_score + contribution_score
        
        metrics = {
            "total_stars": total_stars,
            "followers": followers,
            "following": user.get("following", 0),
            "contributions_to_others": len(contribution_events),
            "public_repos": user.get("public_repos", 0),
            "public_gists": user.get("public_gists", 0)
        }
        
        suggestions = []
        if stars_score < 3:
            suggestions.append("Create projects that attract more stars")
        if followers_score < 2:
            suggestions.append("Build your GitHub presence and following")
        if contribution_score < 4:
            suggestions.append("Contribute more to open source projects")
        
        return {
            "score": round(total, 2),
            "max_score": 15,
            "percentage": round((total / 15) * 100, 1),
            "metrics": metrics,
            "suggestions": suggestions if suggestions else ["Strong community impact!"]
        }
    
    def _calculate_tech_stack_score(self, repos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate tech stack score (max 10 points)."""
        if not repos:
            return self._empty_category_score(10, "Tech Stack")
        
        # Collect all languages
        language_bytes = Counter()
        for repo in repos:
            languages = repo.get("languages", {})
            language_bytes.update(languages)
        
        # Modern/in-demand technologies (5 points)
        used_in_demand = set(language_bytes.keys()) & self.IN_DEMAND_TECH
        modern_score = min((len(used_in_demand) / 5) * 5, 5)
        
        # Full-stack capabilities (5 points)
        # Check for both frontend and backend languages
        frontend_langs = {"JavaScript", "TypeScript", "HTML", "CSS", "Vue", "React"}
        backend_langs = {"Python", "Java", "Go", "Ruby", "PHP", "C#", "Rust"}
        
        has_frontend = bool(set(language_bytes.keys()) & frontend_langs)
        has_backend = bool(set(language_bytes.keys()) & backend_langs)
        fullstack_score = (has_frontend * 2.5) + (has_backend * 2.5)
        
        total = modern_score + fullstack_score
        
        # Get top languages by bytes
        top_languages = [
            {"name": lang, "bytes": bytes_count}
            for lang, bytes_count in language_bytes.most_common(10)
        ]
        
        metrics = {
            "total_technologies": len(language_bytes),
            "in_demand_technologies": list(used_in_demand),
            "has_frontend": has_frontend,
            "has_backend": has_backend,
            "top_languages": top_languages
        }
        
        suggestions = []
        if modern_score < 3:
            suggestions.append("Learn more in-demand technologies")
        if not has_frontend or not has_backend:
            suggestions.append("Develop full-stack capabilities")
        
        return {
            "score": round(total, 2),
            "max_score": 10,
            "percentage": round((total / 10) * 100, 1),
            "metrics": metrics,
            "suggestions": suggestions if suggestions else ["Excellent tech stack!"]
        }
    
    def _calculate_profile_completeness(
        self, 
        user: Dict[str, Any], 
        repos: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate profile completeness score (max 10 points)."""
        # Bio, location, company filled (3 points)
        profile_fields = 0
        if user.get("bio"):
            profile_fields += 1
        if user.get("location"):
            profile_fields += 1
        if user.get("company"):
            profile_fields += 1
        
        profile_score = (profile_fields / 3) * 3
        
        # Profile README (4 points)
        # Check if user has a repo named after their username (profile README)
        username = user.get("login", "")
        has_profile_readme = any(
            r.get("name", "").lower() == username.lower() for r in repos
        )
        profile_readme_score = 4 if has_profile_readme else 0
        
        # Pinned repositories (3 points)
        # We can't directly check pinned repos via API without GraphQL
        # Use heuristic: if user has repos with good stars, assume pinning
        starred_repos = [r for r in repos if r.get("stargazers_count", 0) > 5]
        pinned_score = min((len(starred_repos) / 6) * 3, 3)
        
        total = profile_score + profile_readme_score + pinned_score
        
        metrics = {
            "has_bio": bool(user.get("bio")),
            "has_location": bool(user.get("location")),
            "has_company": bool(user.get("company")),
            "has_website": bool(user.get("blog")),
            "has_profile_readme": has_profile_readme,
            "repos_with_stars": len(starred_repos)
        }
        
        suggestions = []
        if profile_score < 2:
            suggestions.append("Complete your profile: add bio, location, and company")
        if not has_profile_readme:
            suggestions.append("Create a profile README repository")
        if pinned_score < 2:
            suggestions.append("Create notable projects worth pinning")
        
        return {
            "score": round(total, 2),
            "max_score": 10,
            "percentage": round((total / 10) * 100, 1),
            "metrics": metrics,
            "suggestions": suggestions if suggestions else ["Profile is complete!"]
        }
    
    def _analyze_commit_message_quality(self, messages: List[str]) -> float:
        """Analyze quality of commit messages (max 5 points)."""
        if not messages:
            return 0.0
        
        quality_score = 0.0
        
        # Check for conventional commits
        conventional_count = sum(
            1 for msg in messages 
            if any(msg.lower().startswith(prefix) for prefix in self.CONVENTIONAL_COMMITS)
        )
        conventional_ratio = conventional_count / len(messages)
        quality_score += conventional_ratio * 2
        
        # Check average message length (good commits are descriptive)
        first_words = [msg.split()[0] if msg.split() else '' for msg in messages]
        avg_length = sum(len(word) for word in first_words) / len(messages) if messages else 0
        if avg_length > 10:
            quality_score += 1.5
        elif avg_length > 5:
            quality_score += 1
        
        # Penalize very short messages
        short_messages = sum(1 for msg in messages if len(msg.strip()) < 10)
        if short_messages / len(messages) < 0.3:
            quality_score += 1.5
        
        return min(quality_score, 5.0)
    
    def _estimate_project_types(self, repos: List[Dict[str, Any]]) -> set:
        """Estimate project types based on names and descriptions."""
        project_types = set()
        
        keywords = {
            "web": ["web", "website", "frontend", "backend", "api", "server"],
            "mobile": ["mobile", "android", "ios", "app", "flutter", "react-native"],
            "cli": ["cli", "command", "terminal", "tool"],
            "library": ["library", "package", "module", "sdk"],
            "bot": ["bot", "automation"],
            "game": ["game", "gaming"],
            "data": ["data", "analysis", "visualization", "ml", "ai"]
        }
        
        for repo in repos:
            name = repo.get("name", "").lower()
            description = (repo.get("description") or "").lower()
            combined = f"{name} {description}"
            
            for proj_type, words in keywords.items():
                if any(word in combined for word in words):
                    project_types.add(proj_type)
        
        # Add based on languages
        for repo in repos:
            languages = repo.get("languages", {})
            if "Swift" in languages or "Kotlin" in languages:
                project_types.add("mobile")
            if "HTML" in languages or "CSS" in languages:
                project_types.add("web")
        
        return project_types
    
    def _assign_badge(self, score: float) -> str:
        """Assign badge tier based on score."""
        if score >= 81:
            return "Platinum"
        elif score >= 66:
            return "Gold"
        elif score >= 41:
            return "Silver"
        else:
            return "Bronze"
    
    def _identify_strengths(self, category_scores: Dict[str, Any]) -> List[Dict[str, str]]:
        """Identify top 3 strengths."""
        # Sort categories by percentage
        sorted_categories = sorted(
            category_scores.items(),
            key=lambda x: x[1]["percentage"],
            reverse=True
        )
        
        strength_icons = {
            "code_quality": "QUALITY",
            "commit_consistency": "CONSISTENCY",
            "project_diversity": "DIVERSITY",
            "community_impact": "IMPACT",
            "tech_stack": "TECH",
            "profile_completeness": "PROFILE"
        }
        
        strength_titles = {
            "code_quality": "Code Quality",
            "commit_consistency": "Consistent Contributor",
            "project_diversity": "Diverse Projects",
            "community_impact": "Community Leader",
            "tech_stack": "Modern Tech Stack",
            "profile_completeness": "Complete Profile"
        }
        
        strengths = []
        for cat_name, cat_data in sorted_categories[:3]:
            if cat_data["percentage"] >= 60:
                strengths.append({
                    "title": strength_titles.get(cat_name, cat_name),
                    "description": f"Scored {cat_data['score']:.1f}/{cat_data['max_score']} points",
                    "icon": strength_icons.get(cat_name, "ACHIEVEMENT")
                })
        
        if not strengths:
            strengths.append({
                "title": "Room for Growth",
                "description": "Focus on improving all areas",
                "icon": "GROWTH"
            })
        
        return strengths
    
    def _suggest_improvements(self, category_scores: Dict[str, Any]) -> List[Dict[str, str]]:
        """Suggest top 3 improvements."""
        # Sort categories by percentage (lowest first)
        sorted_categories = sorted(
            category_scores.items(),
            key=lambda x: x[1]["percentage"]
        )
        
        improvements = []
        priority_map = ["high", "medium", "low"]
        
        for idx, (cat_name, cat_data) in enumerate(sorted_categories[:3]):
            if cat_data["percentage"] < 80:
                suggestion = cat_data["suggestions"][0] if cat_data["suggestions"] else "Keep improving"
                
                improvements.append({
                    "title": cat_name.replace("_", " ").title(),
                    "description": f"Currently at {cat_data['percentage']:.1f}%",
                    "actionable_tip": suggestion,
                    "priority": priority_map[min(idx, 2)]
                })
        
        return improvements
    
    def _parse_github_date(self, date_str: str) -> datetime:
        """Parse GitHub API date string."""
        try:
            return datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%SZ")
        except (ValueError, TypeError, AttributeError):
            return datetime.utcnow() - timedelta(days=365)
    
    def _empty_category_score(self, max_score: int, name: str) -> Dict[str, Any]:
        """Return empty category score."""
        return {
            "score": 0,
            "max_score": max_score,
            "percentage": 0,
            "metrics": {},
            "suggestions": [f"Start building your {name.lower()}"]
        }


# Global instance
scoring_engine = ScoringEngine()

