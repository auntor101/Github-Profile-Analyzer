import {
  Radar,
  RadarChart as RechartsRadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';
import type { CategoryScores } from '../types';
import { CATEGORY_INFO } from '../utils/constants';

interface RadarChartProps {
  categoryScores: CategoryScores;
}

export default function RadarChart({ categoryScores }: RadarChartProps) {
  const data = Object.entries(categoryScores).map(([key, value]) => ({
    category: CATEGORY_INFO[key as keyof typeof CATEGORY_INFO].title,
    score: value.percentage,
    fullMark: 100,
  }));

  return (
    <div className="bg-white rounded-xl shadow-md border border-gray-200 p-6">
      <h3 className="text-xl font-bold text-gray-900 mb-4">Profile Radar</h3>
      
      <ResponsiveContainer width="100%" height={350}>
        <RechartsRadarChart cx="50%" cy="50%" outerRadius="80%" data={data}>
          <PolarGrid />
          <PolarAngleAxis dataKey="category" tick={{ fontSize: 12 }} />
          <PolarRadiusAxis angle={90} domain={[0, 100]} />
          <Radar
            name="Your Score"
            dataKey="score"
            stroke="#3b82f6"
            fill="#3b82f6"
            fillOpacity={0.6}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: 'white',
              border: '1px solid #e5e7eb',
              borderRadius: '8px',
            }}
            formatter={(value: number) => `${value.toFixed(1)}%`}
          />
        </RechartsRadarChart>
      </ResponsiveContainer>

      <p className="text-sm text-gray-600 text-center mt-4">
        Visual representation of your profile strengths across all categories
      </p>
    </div>
  );
}

