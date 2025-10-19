import { Star, GitFork, ExternalLink } from 'lucide-react';
import type { RepositoryInfo } from '../types';
import { formatNumber } from '../utils/formatters';

interface RepositoryCardProps {
  repository: RepositoryInfo;
}

export default function RepositoryCard({ repository }: RepositoryCardProps) {
  return (
    <a
      href={repository.url}
      target="_blank"
      rel="noopener noreferrer"
      className="block bg-white rounded-lg border border-gray-200 p-4 hover:border-primary-500 hover:shadow-md transition group"
    >
      <div className="flex items-start justify-between mb-2">
        <h4 className="text-lg font-semibold text-gray-900 group-hover:text-primary-600 transition flex items-center space-x-2">
          <span>{repository.repo_name}</span>
          <ExternalLink className="w-4 h-4 opacity-0 group-hover:opacity-100 transition" />
        </h4>
        {repository.language && (
          <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full font-medium">
            {repository.language}
          </span>
        )}
      </div>

      {repository.description && (
        <p className="text-sm text-gray-600 mb-3 line-clamp-2">
          {repository.description}
        </p>
      )}

      <div className="flex items-center space-x-4 text-sm text-gray-500">
        <div className="flex items-center space-x-1">
          <Star className="w-4 h-4 text-yellow-500 fill-current" />
          <span>{formatNumber(repository.stars)}</span>
        </div>
        <div className="flex items-center space-x-1">
          <GitFork className="w-4 h-4" />
          <span>{formatNumber(repository.forks)}</span>
        </div>
      </div>
    </a>
  );
}

