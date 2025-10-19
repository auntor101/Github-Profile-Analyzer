import { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import type { CategoryScore } from '../types';
import { CATEGORY_INFO } from '../utils/constants';
import { getScoreColor } from '../utils/formatters';

interface CategoryCardProps {
  categoryKey: keyof typeof CATEGORY_INFO;
  categoryScore: CategoryScore;
}

export default function CategoryCard({ categoryKey, categoryScore }: CategoryCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const info = CATEGORY_INFO[categoryKey];
  const color = getScoreColor(categoryScore.percentage);

  return (
    <div className="bg-white rounded-xl shadow-md border border-gray-200 overflow-hidden hover:shadow-lg transition">
      <div className="p-6">
        <div className="flex items-start justify-between mb-4">
          <div className="flex items-center space-x-3">
            <span className="text-3xl">{info.icon}</span>
            <div>
              <h3 className="text-lg font-bold text-gray-900">{info.title}</h3>
              <p className="text-sm text-gray-600">{info.description}</p>
            </div>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold" style={{ color }}>
              {categoryScore.score.toFixed(1)}
            </div>
            <div className="text-sm text-gray-500">/ {categoryScore.max_score}</div>
          </div>
        </div>

        {/* Progress bar */}
        <div className="mb-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-700">Progress</span>
            <span className="text-sm font-bold" style={{ color }}>
              {categoryScore.percentage.toFixed(1)}%
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
            <div
              className="h-full rounded-full transition-all duration-1000 ease-out"
              style={{
                width: `${categoryScore.percentage}%`,
                backgroundColor: color,
              }}
            />
          </div>
        </div>

        {/* Suggestions preview */}
        <div className="mb-2">
          <p className="text-sm text-gray-700">
            💡 {categoryScore.suggestions[0]}
          </p>
        </div>

        {/* Expand/collapse button */}
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="text-primary-600 hover:text-primary-700 text-sm font-medium flex items-center space-x-1 transition"
        >
          <span>{isExpanded ? 'Show less' : 'Show details'}</span>
          {isExpanded ? (
            <ChevronUp className="w-4 h-4" />
          ) : (
            <ChevronDown className="w-4 h-4" />
          )}
        </button>
      </div>

      {/* Expanded details */}
      {isExpanded && (
        <div className="bg-gray-50 px-6 py-4 border-t border-gray-200">
          <h4 className="font-semibold text-gray-900 mb-3">Key Metrics</h4>
          <div className="space-y-2">
            {Object.entries(categoryScore.metrics).map(([key, value]) => (
              <div key={key} className="flex justify-between text-sm">
                <span className="text-gray-600 capitalize">
                  {key.replace(/_/g, ' ')}:
                </span>
                <span className="font-medium text-gray-900">
                  {typeof value === 'number' ? value.toFixed(1) : String(value)}
                </span>
              </div>
            ))}
          </div>

          {categoryScore.suggestions.length > 1 && (
            <>
              <h4 className="font-semibold text-gray-900 mt-4 mb-2">
                All Suggestions
              </h4>
              <ul className="space-y-1">
                {categoryScore.suggestions.map((suggestion, index) => (
                  <li key={index} className="text-sm text-gray-700">
                    • {suggestion}
                  </li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}
    </div>
  );
}

