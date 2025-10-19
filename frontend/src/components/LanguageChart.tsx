import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import type { LanguageInfo } from '../types';
import { CHART_COLORS } from '../utils/constants';

interface LanguageChartProps {
  languages: LanguageInfo[];
}

export default function LanguageChart({ languages }: LanguageChartProps) {
  const data = languages.map((lang) => ({
    name: lang.language_name,
    value: lang.percentage,
  }));

  return (
    <div className="bg-white rounded-xl shadow-md border border-gray-200 p-6">
      <h3 className="text-xl font-bold text-gray-900 mb-4">Language Distribution</h3>
      
      {data.length === 0 ? (
        <p className="text-gray-500 text-center py-8">No language data available</p>
      ) : (
        <>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={data}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) =>
                  `${name}: ${(percent * 100).toFixed(1)}%`
                }
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {data.map((entry, index) => (
                  <Cell
                    key={`cell-${index}`}
                    fill={CHART_COLORS[index % CHART_COLORS.length]}
                  />
                ))}
              </Pie>
              <Tooltip
                formatter={(value: number) => `${value.toFixed(2)}%`}
              />
              <Legend />
            </PieChart>
          </ResponsiveContainer>

          {/* Language list */}
          <div className="mt-6 space-y-2">
            {languages.slice(0, 5).map((lang, index) => (
              <div key={lang.language_name} className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div
                    className="w-3 h-3 rounded-full"
                    style={{ backgroundColor: CHART_COLORS[index % CHART_COLORS.length] }}
                  />
                  <span className="text-sm font-medium text-gray-700">
                    {lang.language_name}
                  </span>
                </div>
                <span className="text-sm text-gray-600">
                  {lang.percentage.toFixed(1)}%
                </span>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

