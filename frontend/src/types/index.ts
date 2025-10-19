// TypeScript type definitions for the application

export interface AnalyzeRequest {
  username: string;
}

export interface CategoryScore {
  score: number;
  max_score: number;
  percentage: number;
  metrics: Record<string, any>;
  suggestions: string[];
}

export interface CategoryScores {
  code_quality: CategoryScore;
  commit_consistency: CategoryScore;
  project_diversity: CategoryScore;
  community_impact: CategoryScore;
  tech_stack: CategoryScore;
  profile_completeness: CategoryScore;
}

export interface Strength {
  title: string;
  description: string;
  icon: string;
}

export interface Improvement {
  title: string;
  description: string;
  actionable_tip: string;
  priority: 'high' | 'medium' | 'low';
}

export interface LanguageInfo {
  language_name: string;
  percentage: number;
  bytes_of_code: number;
}

export interface RepositoryInfo {
  repo_name: string;
  description: string | null;
  stars: number;
  forks: number;
  language: string | null;
  url: string;
}

export interface ProfileData {
  name: string | null;
  bio: string | null;
  location: string | null;
  company: string | null;
  website: string | null;
  twitter: string | null;
  email: string | null;
  avatar_url: string;
  followers: number;
  following: number;
  public_repos: number;
  public_gists: number;
  created_at: string;
  updated_at: string;
}

export interface MonthlyCommit {
  month: string;
  commits: number;
}

export interface CommitData {
  monthly_commits: MonthlyCommit[];
  total_commits: number;
  active_days: number;
}

export interface AnalysisResult {
  overall_score: number;
  badge: 'Bronze' | 'Silver' | 'Gold' | 'Platinum';
  category_scores: CategoryScores;
  strengths: Strength[];
  improvements: Improvement[];
  languages: LanguageInfo[];
  top_repositories: RepositoryInfo[];
  profile_data: ProfileData;
  commit_data: CommitData;
  analyzed_at: string;
  cache_expires_at: string;
}

export interface AnalysisResponse {
  username: string;
  analysis: AnalysisResult;
  from_cache: boolean;
}

export interface ShareResponse {
  share_url: string;
  slug: string;
}

export interface ReportResponse {
  username: string;
  analysis: AnalysisResult;
  view_count: number;
}

export interface LeaderboardEntry {
  username: string;
  overall_score: number;
  badge: string;
  avatar_url: string | null;
  analyzed_at: string;
}

export interface LeaderboardResponse {
  entries: LeaderboardEntry[];
  total: number;
}

export interface ComparisonResponse {
  user1: AnalysisResult;
  user2: AnalysisResult;
  differences: {
    score_difference: number;
    winner: string;
    category_comparisons: Record<string, any>;
  };
}

export interface ErrorResponse {
  error: string;
  detail?: string;
  status_code: number;
}

