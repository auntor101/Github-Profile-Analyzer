// Constants for the application

export const BADGE_COLORS = {
  Platinum: {
    bg: 'bg-gradient-to-br from-gray-400 to-gray-600',
    text: 'text-gray-800',
    border: 'border-gray-500',
    glow: 'shadow-gray-400/50',
  },
  Gold: {
    bg: 'bg-gradient-to-br from-yellow-400 to-yellow-600',
    text: 'text-yellow-900',
    border: 'border-yellow-500',
    glow: 'shadow-yellow-400/50',
  },
  Silver: {
    bg: 'bg-gradient-to-br from-gray-300 to-gray-500',
    text: 'text-gray-800',
    border: 'border-gray-400',
    glow: 'shadow-gray-400/50',
  },
  Bronze: {
    bg: 'bg-gradient-to-br from-orange-400 to-orange-600',
    text: 'text-orange-900',
    border: 'border-orange-500',
    glow: 'shadow-orange-400/50',
  },
} as const;

export const SCORE_COLORS = {
  excellent: { min: 81, color: '#10b981', label: 'Excellent' },
  strong: { min: 66, color: '#3b82f6', label: 'Strong' },
  good: { min: 41, color: '#f59e0b', label: 'Good' },
  needsImprovement: { min: 0, color: '#ef4444', label: 'Needs Improvement' },
} as const;

export const CATEGORY_INFO = {
  code_quality: {
    title: 'Code Quality',
    icon: 'QUALITY',
    description: 'Documentation, testing, and CI/CD practices',
  },
  commit_consistency: {
    title: 'Commit Consistency',
    icon: 'CONSISTENCY',
    description: 'Regular commits and message quality',
  },
  project_diversity: {
    title: 'Project Diversity',
    icon: 'DIVERSITY',
    description: 'Variety of languages and project types',
  },
  community_impact: {
    title: 'Community Impact',
    icon: 'IMPACT',
    description: 'Stars, followers, and contributions',
  },
  tech_stack: {
    title: 'Tech Stack',
    icon: 'TECH',
    description: 'Modern technologies and full-stack skills',
  },
  profile_completeness: {
    title: 'Profile Completeness',
    icon: 'PROFILE',
    description: 'Bio, README, and profile information',
  },
} as const;

export const EXAMPLE_USERS = [
  { username: 'torvalds', label: 'Linus Torvalds' },
  { username: 'gaearon', label: 'Dan Abramov' },
  { username: 'tj', label: 'TJ Holowaychuk' },
];

export const CHART_COLORS = [
  '#3b82f6', // blue
  '#10b981', // green
  '#f59e0b', // amber
  '#ef4444', // red
  '#8b5cf6', // purple
  '#ec4899', // pink
  '#06b6d4', // cyan
  '#f97316', // orange
  '#84cc16', // lime
  '#6366f1', // indigo
];

export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

