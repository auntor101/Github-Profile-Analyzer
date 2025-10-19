import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import type { CommitData } from '../types';

interface CommitGraphProps {
  commitData: CommitData;
}

export default function CommitGraph({ commitData }: CommitGraphProps) {
  const data = commitData.monthly_commits.map((item) => ({
    month: item.month.slice(5), // Get MM part of YYYY-MM
    commits: item.commits,
  }));

  return (
    <div className="bg-white rounded-xl shadow-md border border-gray-200 p-6">
      <h3 className="text-xl font-bold text-gray-900 mb-2">Commit Activity</h3>
      <p className="text-sm text-gray-600 mb-4">
        Last 12 months • Total: {commitData.total_commits} commits
      </p>

      {data.length === 0 ? (
        <p className="text-gray-500 text-center py-8">No commit data available</p>
      ) : (
        <ResponsiveContainer width="100%" height={250}>
          <AreaChart data={data}>
            <defs>
              <linearGradient id="colorCommits" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.8} />
                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis
              dataKey="month"
              tick={{ fontSize: 12 }}
              tickLine={false}
            />
            <YAxis tick={{ fontSize: 12 }} tickLine={false} />
            <Tooltip
              contentStyle={{
                backgroundColor: 'white',
                border: '1px solid #e5e7eb',
                borderRadius: '8px',
              }}
            />
            <Area
              type="monotone"
              dataKey="commits"
              stroke="#3b82f6"
              fillOpacity={1}
              fill="url(#colorCommits)"
            />
          </AreaChart>
        </ResponsiveContainer>
      )}

      <div className="mt-4 grid grid-cols-2 gap-4 text-sm">
        <div className="bg-blue-50 rounded-lg p-3">
          <p className="text-gray-600">Active Days</p>
          <p className="text-xl font-bold text-blue-600">{commitData.active_days}</p>
        </div>
        <div className="bg-green-50 rounded-lg p-3">
          <p className="text-gray-600">Avg per Month</p>
          <p className="text-xl font-bold text-green-600">
            {(commitData.total_commits / 12).toFixed(1)}
          </p>
        </div>
      </div>
    </div>
  );
}

