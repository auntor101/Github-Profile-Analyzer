import { BADGE_COLORS } from '../utils/constants';
import type { AnalysisResult } from '../types';

interface BadgeDisplayProps {
  badge: AnalysisResult['badge'];
  size?: 'sm' | 'md' | 'lg';
}

export default function BadgeDisplay({ badge, size = 'md' }: BadgeDisplayProps) {
  const colors = BADGE_COLORS[badge];
  
  const sizes = {
    sm: 'px-3 py-1 text-sm',
    md: 'px-6 py-3 text-lg',
    lg: 'px-8 py-4 text-2xl',
  };

  return (
    <div
      className={`${colors.bg} ${colors.text} ${sizes[size]} rounded-xl font-bold shadow-lg ${colors.glow} border-2 ${colors.border} inline-flex items-center justify-center`}
    >
      <span className="mr-2">
        {badge === 'Platinum' && '💎'}
        {badge === 'Gold' && '🏆'}
        {badge === 'Silver' && '🥈'}
        {badge === 'Bronze' && '🥉'}
      </span>
      <span>{badge} Tier</span>
    </div>
  );
}

