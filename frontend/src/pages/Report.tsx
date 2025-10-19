import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ScoreCircle from '../components/ScoreCircle';
import BadgeDisplay from '../components/BadgeDisplay';
import CategoryCard from '../components/CategoryCard';
import { apiService } from '../services/api';
import { formatDate, formatNumber } from '../utils/formatters';
import type { ReportResponse } from '../types';
import { Eye } from 'lucide-react';

export default function Report() {
  const { slug } = useParams<{ slug: string }>();
  const [data, setData] = useState<ReportResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (slug) {
      loadReport();
    }
  }, [slug]);

  const loadReport = async () => {
    if (!slug) return;

    setIsLoading(true);
    setError(null);

    try {
      const response = await apiService.getShareableReport(slug);
      setData(response);
    } catch (err: any) {
      setError(err.message || 'Failed to load report');
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 py-12">
        <div className="max-w-7xl mx-auto px-4">
          <LoadingSpinner message="Loading report..." size="lg" />
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="min-h-screen bg-gray-50 py-12">
        <div className="max-w-7xl mx-auto px-4">
          <ErrorMessage
            title="Report Not Found"
            message={error || 'This report does not exist or has been removed'}
          />
        </div>
      </div>
    );
  }

  const { analysis, username, view_count } = data;
  const profile = analysis.profile_data;

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="max-w-5xl mx-auto px-4 space-y-8">
        {/* Report Header */}
        <div className="bg-gradient-to-r from-primary-600 to-purple-600 text-white rounded-2xl p-8 shadow-xl">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-3xl font-bold">GitHub Profile Report</h1>
            <div className="flex items-center space-x-2 text-sm bg-white/20 rounded-lg px-3 py-2">
              <Eye className="w-4 h-4" />
              <span>{view_count} views</span>
            </div>
          </div>
          <p className="text-white/90">
            Analysis for <span className="font-bold">@{username}</span>
          </p>
          <p className="text-sm text-white/80 mt-2">
            Generated on {formatDate(analysis.analyzed_at)}
          </p>
        </div>

        {/* Score Overview */}
        <div className="bg-white rounded-2xl shadow-lg border border-gray-200 p-8">
          <div className="flex flex-col md:flex-row items-center justify-around space-y-6 md:space-y-0">
            <div className="text-center">
              <img
                src={profile.avatar_url}
                alt={username}
                className="w-32 h-32 rounded-full border-4 border-primary-100 shadow-lg mx-auto mb-4"
              />
              <h2 className="text-2xl font-bold text-gray-900">{username}</h2>
              {profile.bio && (
                <p className="text-gray-600 mt-2 max-w-xs">{profile.bio}</p>
              )}
            </div>

            <div className="text-center">
              <ScoreCircle score={analysis.overall_score} size="lg" />
              <div className="mt-4">
                <BadgeDisplay badge={analysis.badge} size="md" />
              </div>
            </div>
          </div>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard
            label="Repositories"
            value={formatNumber(profile.public_repos)}
            color="bg-blue-50 text-blue-700"
          />
          <StatCard
            label="Followers"
            value={formatNumber(profile.followers)}
            color="bg-green-50 text-green-700"
          />
          <StatCard
            label="Languages"
            value={analysis.languages.length.toString()}
            color="bg-purple-50 text-purple-700"
          />
          <StatCard
            label="Commits"
            value={formatNumber(analysis.commit_data.total_commits)}
            color="bg-orange-50 text-orange-700"
          />
        </div>

        {/* Strengths */}
        <div className="bg-white rounded-xl shadow-md border border-gray-200 p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">🌟 Strengths</h2>
          <div className="grid md:grid-cols-3 gap-4">
            {analysis.strengths.map((strength, index) => (
              <div
                key={index}
                className="bg-green-50 rounded-lg p-4 border border-green-200"
              >
                <div className="text-2xl mb-2">{strength.icon}</div>
                <h3 className="font-semibold text-gray-900">{strength.title}</h3>
                <p className="text-sm text-gray-600 mt-1">{strength.description}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Category Scores */}
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-6">
            Category Breakdown
          </h2>
          <div className="grid md:grid-cols-2 gap-6">
            {Object.entries(analysis.category_scores).map(([key, score]) => (
              <CategoryCard
                key={key}
                categoryKey={key as any}
                categoryScore={score}
              />
            ))}
          </div>
        </div>

        {/* Footer */}
        <div className="bg-gray-100 rounded-xl p-6 text-center">
          <p className="text-gray-600 mb-4">
            Want to analyze your own GitHub profile?
          </p>
          <a
            href="/"
            className="inline-block bg-primary-600 text-white px-6 py-3 rounded-lg hover:bg-primary-700 transition font-medium"
          >
            Analyze Your Profile
          </a>
        </div>
      </div>
    </div>
  );
}

interface StatCardProps {
  label: string;
  value: string;
  color: string;
}

function StatCard({ label, value, color }: StatCardProps) {
  return (
    <div className={`${color} rounded-lg p-4 text-center`}>
      <div className="text-2xl font-bold mb-1">{value}</div>
      <div className="text-sm font-medium">{label}</div>
    </div>
  );
}

