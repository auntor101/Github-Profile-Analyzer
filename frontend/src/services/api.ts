// API service for making requests to the backend

import axios, { AxiosError } from 'axios';
import type {
  AnalyzeRequest,
  AnalysisResponse,
  ShareResponse,
  ReportResponse,
  LeaderboardResponse,
  ComparisonResponse,
} from '../types';
import { API_BASE_URL } from '../utils/constants';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds for GitHub API calls
  headers: {
    'Content-Type': 'application/json',
  },
});

// Error handler
function handleError(error: unknown): never {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<{ detail?: string; error?: string }>;
    const message =
      axiosError.response?.data?.detail ||
      axiosError.response?.data?.error ||
      axiosError.message ||
      'An unexpected error occurred';
    throw new Error(message);
  }
  throw error;
}

export const apiService = {
  // Analyze a GitHub profile
  async analyzeProfile(username: string): Promise<AnalysisResponse> {
    try {
      const response = await api.post<AnalysisResponse>('/api/analyze', {
        username,
      } as AnalyzeRequest);
      return response.data;
    } catch (error) {
      handleError(error);
    }
  },

  // Get cached analysis
  async getCachedAnalysis(username: string): Promise<AnalysisResponse> {
    try {
      const response = await api.get<AnalysisResponse>(`/api/analysis/${username}`);
      return response.data;
    } catch (error) {
      handleError(error);
    }
  },

  // Create shareable report
  async createShareableReport(username: string): Promise<ShareResponse> {
    try {
      const response = await api.post<ShareResponse>(`/api/share/${username}`);
      return response.data;
    } catch (error) {
      handleError(error);
    }
  },

  // Get shareable report
  async getShareableReport(slug: string): Promise<ReportResponse> {
    try {
      const response = await api.get<ReportResponse>(`/api/report/${slug}`);
      return response.data;
    } catch (error) {
      handleError(error);
    }
  },

  // Get leaderboard
  async getLeaderboard(limit: number = 50, language?: string): Promise<LeaderboardResponse> {
    try {
      const params: { limit: number; language?: string } = { limit };
      if (language) {
        params.language = language;
      }
      const response = await api.get<LeaderboardResponse>('/api/leaderboard', { params });
      return response.data;
    } catch (error) {
      handleError(error);
    }
  },

  // Compare two profiles
  async compareProfiles(user1: string, user2: string): Promise<ComparisonResponse> {
    try {
      const response = await api.get<ComparisonResponse>('/api/compare', {
        params: { user1, user2 },
      });
      return response.data;
    } catch (error) {
      handleError(error);
    }
  },

  // Health check
  async healthCheck(): Promise<{ status: string }> {
    try {
      const response = await api.get('/api/health');
      return response.data;
    } catch (error) {
      handleError(error);
    }
  },
};

