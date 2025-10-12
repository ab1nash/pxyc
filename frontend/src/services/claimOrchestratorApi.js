/**
 * Claim Orchestrator API Service
 * 
 * Handles new orchestrator-based claim generation endpoints
 */
import axios from 'axios';

const API_BASE_URL = '';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth interceptor
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

export const claimOrchestratorApi = {
  /**
   * Generate claim using orchestrator
   */
  generateClaim: (claimRequest) => 
    api.post('/api/v1/claims/generate', claimRequest),

  /**
   * Get canonical claim (full JSON)
   */
  getCanonicalClaim: (claimId) => 
    api.get(`/api/v1/claims/${claimId}/canonical`),

  /**
   * Download CMS-1500 PDF
   */
  downloadPDF: (claimId) => 
    api.get(`/api/v1/claims/${claimId}/pdf`, { responseType: 'blob' }),

  /**
   * Get analytics - status funnel
   */
  getStatusFunnel: () => 
    api.get('/api/v1/analytics/claims/status-funnel'),

  /**
   * Get KPIs
   */
  getKPIs: (days = 30) => 
    api.get(`/api/v1/analytics/claims/kpis?days=${days}`),

  /**
   * Get top denial reasons
   */
  getDenialReasons: (limit = 10, days = 90) => 
    api.get(`/api/v1/analytics/claims/denial-reasons?limit=${limit}&days=${days}`),

  /**
   * Get revenue snapshot
   */
  getRevenueSnapshot: (days = 30) => 
    api.get(`/api/v1/analytics/claims/revenue-snapshot?days=${days}`),

  /**
   * Get claim trends
   */
  getTrends: (metric = 'volume', days = 90, interval = 'week') => 
    api.get(`/api/v1/analytics/claims/trends?metric=${metric}&days=${days}&interval=${interval}`),

  /**
   * Get comprehensive summary
   */
  getSummary: () => 
    api.get('/api/v1/analytics/claims/summary'),
};

export default claimOrchestratorApi;

