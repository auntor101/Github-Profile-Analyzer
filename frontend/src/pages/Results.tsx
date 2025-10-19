import { useEffect, useState } from 'react';
import { useParams, useLocation } from 'react-router-dom';
import { MapPin, Building2, Link as LinkIcon, Calendar, ArrowUp, ArrowDown } from 'lucide-react';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ScoreCircle from '../components/ScoreCircle';
import BadgeDisplay from '../components/BadgeDisplay';
import CategoryCard from '../components/CategoryCard';
import LanguageChart from '../components/LanguageChart';
import CommitGraph from '../components/CommitGraph';
import RadarChart from '../components/RadarChart';
import RepositoryCard from '../components/RepositoryCard';
import ShareButtons from '../components/ShareButtons';
import { apiService } from '../services/api';
import { formatDate, formatNumber } from '../utils/formatters';
import type { AnalysisResponse } from '../types';

export default function Results() {
  const { username } = useParams<{ username: string }>();
  const location = useLocation();
  const [data, setData] = useState<AnalysisResponse | null>(
    location.state?.analysis || null
  );
  const [isLoading, setIsLoading] = useState(!data);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!data && username) {
      loadAnalysis();
    }
  }, [username]);

  const loadAnalysis = async () => {
    if (!username) return;

    setIsLoading(true);
    setError(null);

    try {
      // Try to get cached analysis first
      const response = await apiService.getCachedAnalysis(username);
      setData(response);
    } catch (err: any) {
      // If not cached, analyze
      try {
        const response = await apiService.analyzeProfile(username);
        setData(response);
      } catch (analyzeErr: any) {
        setError(analyzeErr.message || 'Failed to load analysis');
      }
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 py-12">
        <div className="max-w-7xl mx-auto px-4">
          <LoadingSpinner message="Analyzing GitHub profile..." size="lg" />
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="min-h-screen bg-gray-50 py-12">
        <div className="max-w-7xl mx-auto px-4">
          <ErrorMessage
            title="Analysis Failed"
            message={error || 'No data available'}
            onRetry={loadAnalysis}
          />
        </div>
      </div>
    );
  }

  const { analysis } = data;
  const profile = analysis.profile_data;

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="max-w-7xl mx-auto px-4 space-y-8">
        {/* Header with Profile Info */}
        <div className="bg-white rounded-2xl shadow-lg border border-gray-200 p-8">
          <div className="flex flex-col md:flex-row items-center md:items-start space-y-6 md:space-y-0 md:space-x-8">
            <img
              src={profile.avatar_url}
              alt={username}
              className="w-32 h-32 rounded-full border-4 border-primary-100 shadow-lg"
            />
            
            <div className="flex-1 text-center md:text-left">
              <h1 className="text-3xl font-bold text-gray-900 mb-2">
                {profile.name || username}
              </h1>
              {profile.bio && (
                <p className="text-gray-600 mb-4">{profile.bio}</p>
              )}
              
              <div className="flex flex-wrap items-center justify-center md:justify-start gap-4 text-sm text-gray-600">
                {profile.location && (
                  <div className="flex items-center space-x-1">
                    <MapPin className="w-4 h-4" />
                    <span>{profile.location}</span>
                  </div>
                )}
                {profile.company && (
                  <div className="flex items-center space-x-1">
                    <Building2 className="w-4 h-4" />
                    <span>{profile.company}</span>
                  </div>
                )}
                {profile.website && (
                  <a
                    href={profile.website}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center space-x-1 hover:text-primary-600 transition"
                  >
                    <LinkIcon className="w-4 h-4" />
                    <span>Website</span>
                  </a>
                )}
                <div className="flex items-center space-x-1">
                  <Calendar className="w-4 h-4" />
                  <span>Joined {formatDate(profile.created_at)}</span>
                </div>
              </div>

              <div className="flex flex-wrap items-center justify-center md:justify-start gap-6 mt-4 text-sm">
                <div>
                  <span className="font-bold text-gray-900">
                    {formatNumber(profile.public_repos)}
                  </span>{' '}
                  <span className="text-gray-600">repositories</span>
                </div>
                <div>
                  <span className="font-bold text-gray-900">
                    {formatNumber(profile.followers)}
                  </span>{' '}
                  <span className="text-gray-600">followers</span>
                </div>
                <div>
                  <span className="font-bold text-gray-900">
                    {formatNumber(profile.following)}
                  </span>{' '}
                  <span className="text-gray-600">following</span>
                </div>
              </div>
            </div>

            <div className="text-center">
              <ScoreCircle score={analysis.overall_score} size="lg" />
              <div className="mt-4">
                <BadgeDisplay badge={analysis.badge} size="md" />
              </div>
            </div>
          </div>

          {data.from_cache && (
            <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <p className="text-sm text-blue-800">
                ℹ️ This analysis was cached and may not reflect very recent changes.
                Cache expires: {formatDate(analysis.cache_expires_at)}
              </p>
            </div>
          )}
        </div>

        {/* Strengths and Improvements */}
        <div className="grid md:grid-cols-2 gap-6">
          {/* Strengths */}
          <div className="bg-white rounded-xl shadow-md border border-gray-200 p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-4 flex items-center space-x-2">
              <ArrowUp className="w-6 h-6 text-green-600" />
              <span>Top Strengths</span>
            </h2>
            <div className="space-y-4">
              {analysis.strengths.map((strength, index) => (
                <div key={index} className="flex items-start space-x-3">
                  <span className="text-2xl">{strength.icon}</span>
                  <div>
                    <h3 className="font-semibold text-gray-900">{strength.title}</h3>
                    <p className="text-sm text-gray-600">{strength.description}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Improvements */}
          <div className="bg-white rounded-xl shadow-md border border-gray-200 p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-4 flex items-center space-x-2">
              <ArrowDown className="w-6 h-6 text-orange-600" />
              <span>Areas to Improve</span>
            </h2>
            <div className="space-y-4">
              {analysis.improvements.map((improvement, index) => (
                <div
                  key={index}
                  className={`p-4 rounded-lg border-l-4 ${
                    improvement.priority === 'high'
                      ? 'bg-red-50 border-red-500'
                      : improvement.priority === 'medium'
                      ? 'bg-yellow-50 border-yellow-500'
                      : 'bg-blue-50 border-blue-500'
                  }`}
                >
                  <div className="flex items-center justify-between mb-1">
                    <h3 className="font-semibold text-gray-900">
                      {improvement.title}
                    </h3>
                    <span
                      className={`text-xs px-2 py-1 rounded-full font-medium ${
                        improvement.priority === 'high'
                          ? 'bg-red-200 text-red-800'
                          : improvement.priority === 'medium'
                          ? 'bg-yellow-200 text-yellow-800'
                          : 'bg-blue-200 text-blue-800'
                      }`}
                    >
                      {improvement.priority}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mb-2">
                    {improvement.description}
                  </p>
                  <p className="text-sm font-medium text-gray-800">
                    💡 {improvement.actionable_tip}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Category Scores */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-6">
            Detailed Breakdown
          </h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {Object.entries(analysis.category_scores).map(([key, score]) => (
              <CategoryCard
                key={key}
                categoryKey={key as any}
                categoryScore={score}
              />
            ))}
          </div>
        </div>

        {/* Visualizations */}
        <div className="grid md:grid-cols-2 gap-6">
          <LanguageChart languages={analysis.languages} />
          <CommitGraph commitData={analysis.commit_data} />
        </div>

        {/* Radar Chart */}
        <RadarChart categoryScores={analysis.category_scores} />

        {/* Top Repositories */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-6">
            Top Repositories
          </h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {analysis.top_repositories.map((repo) => (
              <RepositoryCard key={repo.repo_name} repository={repo} />
            ))}
          </div>
        </div>

        {/* Share Section */}
        <ShareButtons username={username!} score={analysis.overall_score} />
      </div>
    </div>
  );
}

