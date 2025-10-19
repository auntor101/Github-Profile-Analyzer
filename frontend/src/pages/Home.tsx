import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { TrendingUp, Award, BarChart3, Users, Code2, Zap } from 'lucide-react';
import SearchBar from '../components/SearchBar';
import { apiService } from '../services/api';
import ErrorMessage from '../components/ErrorMessage';
import { EXAMPLE_USERS } from '../utils/constants';

export default function Home() {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async (username: string) => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await apiService.analyzeProfile(username);
      navigate(`/results/${username}`, { state: { analysis: response } });
    } catch (err: any) {
      setError(err.message || 'Failed to analyze profile');
    } finally {
      setIsLoading(false);
    }
  };

  const handleExampleClick = (username: string) => {
    handleSearch(username);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Hero Section */}
      <section className="pt-20 pb-16 px-4">
        <div className="max-w-5xl mx-auto text-center">
          <div className="inline-block mb-4 px-4 py-2 bg-primary-100 text-primary-700 rounded-full text-sm font-semibold animate-fade-in">
            ✨ Powered by GitHub API
          </div>
          
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6 animate-slide-up">
            Discover Your GitHub{' '}
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary-600 to-purple-600">
              Hirability Score
            </span>
          </h1>
          
          <p className="text-xl text-gray-600 mb-12 max-w-3xl mx-auto animate-fade-in">
            Get comprehensive analysis of your GitHub profile with actionable insights
            to boost your career prospects. Find out how hireable you are!
          </p>

          <div className="flex flex-col items-center space-y-6 animate-slide-up">
            <SearchBar
              onSearch={handleSearch}
              isLoading={isLoading}
              placeholder="Enter any GitHub username..."
            />

            {error && (
              <div className="w-full max-w-2xl">
                <ErrorMessage
                  message={error}
                  onRetry={() => setError(null)}
                />
              </div>
            )}

            <div className="flex flex-wrap items-center justify-center gap-3">
              <span className="text-sm text-gray-500">Try examples:</span>
              {EXAMPLE_USERS.map((user) => (
                <button
                  key={user.username}
                  onClick={() => handleExampleClick(user.username)}
                  disabled={isLoading}
                  className="px-4 py-2 bg-white border border-gray-300 rounded-lg hover:border-primary-500 hover:shadow-md transition text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {user.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20 px-4 bg-white">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              What We Analyze
            </h2>
            <p className="text-lg text-gray-600">
              Comprehensive evaluation across 6 key categories
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            <FeatureCard
              icon={<Zap className="w-8 h-8" />}
              title="Code Quality"
              description="README files, documentation, CI/CD setup, and testing practices"
              color="text-yellow-600"
              bgColor="bg-yellow-100"
            />
            <FeatureCard
              icon={<TrendingUp className="w-8 h-8" />}
              title="Commit Consistency"
              description="Regular commits, message quality, and recent activity patterns"
              color="text-blue-600"
              bgColor="bg-blue-100"
            />
            <FeatureCard
              icon={<BarChart3 className="w-8 h-8" />}
              title="Project Diversity"
              description="Variety of languages, project types, and original vs forked repos"
              color="text-purple-600"
              bgColor="bg-purple-100"
            />
            <FeatureCard
              icon={<Users className="w-8 h-8" />}
              title="Community Impact"
              description="Stars received, followers, and contributions to other projects"
              color="text-green-600"
              bgColor="bg-green-100"
            />
            <FeatureCard
              icon={<Code2 className="w-8 h-8" />}
              title="Tech Stack"
              description="Modern technologies, in-demand skills, and full-stack capabilities"
              color="text-red-600"
              bgColor="bg-red-100"
            />
            <FeatureCard
              icon={<Award className="w-8 h-8" />}
              title="Profile Completeness"
              description="Bio, profile README, and overall profile presentation"
              color="text-indigo-600"
              bgColor="bg-indigo-100"
            />
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4 bg-gradient-to-r from-primary-600 to-purple-600">
        <div className="max-w-4xl mx-auto text-center text-white">
          <h2 className="text-4xl font-bold mb-6">
            Ready to Discover Your Score?
          </h2>
          <p className="text-xl mb-8 opacity-90">
            Join thousands of developers who have analyzed their GitHub profiles
          </p>
          <button
            onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
            className="bg-white text-primary-600 px-8 py-4 rounded-xl font-bold text-lg hover:shadow-2xl transition transform hover:-translate-y-1"
          >
            Analyze Your Profile Now
          </button>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-16 px-4 bg-gray-50">
        <div className="max-w-6xl mx-auto">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
            <StatCard number="100+" label="Score Range" />
            <StatCard number="6" label="Categories" />
            <StatCard number="24h" label="Cache Time" />
            <StatCard number="∞" label="Free Analyses" />
          </div>
        </div>
      </section>
    </div>
  );
}

interface FeatureCardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
  color: string;
  bgColor: string;
}

function FeatureCard({ icon, title, description, color, bgColor }: FeatureCardProps) {
  return (
    <div className="bg-white rounded-xl p-6 shadow-md border border-gray-200 hover:shadow-xl transition transform hover:-translate-y-1">
      <div className={`${bgColor} ${color} w-16 h-16 rounded-lg flex items-center justify-center mb-4`}>
        {icon}
      </div>
      <h3 className="text-xl font-bold text-gray-900 mb-2">{title}</h3>
      <p className="text-gray-600">{description}</p>
    </div>
  );
}

interface StatCardProps {
  number: string;
  label: string;
}

function StatCard({ number, label }: StatCardProps) {
  return (
    <div>
      <div className="text-4xl font-bold text-primary-600 mb-2">{number}</div>
      <div className="text-gray-600 font-medium">{label}</div>
    </div>
  );
}

