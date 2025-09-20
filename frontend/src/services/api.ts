import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Patient API
export const patientApi = {
  getPatients: (clinicId: string) => api.get(`/api/v1/patients?clinic_id=${clinicId}`),
  getPatient: (patientId: string) => api.get(`/api/v1/patients/${patientId}`),
  createPatient: (patientData: any) => api.post('/api/v1/patients/', patientData),
  updatePatient: (patientId: string, patientData: any) => api.put(`/api/v1/patients/${patientId}`, patientData),
  deletePatient: (patientId: string) => api.delete(`/api/v1/patients/${patientId}`),
  getPreAuths: (patientId: string) => api.get(`/api/v1/patients/${patientId}/pre-auths`),
  addPreAuth: (patientId: string, preAuth: any) => api.post(`/api/v1/patients/${patientId}/pre-auths`, preAuth),
};

// Session API
export const sessionApi = {
  getSessions: (clinicId: string) => api.get(`/api/v1/sessions?clinic_id=${clinicId}`),
  getSession: (sessionId: string) => api.get(`/api/v1/sessions/${sessionId}`),
  createSession: (sessionData: any) => api.post('/api/v1/sessions/', sessionData),
  updateSession: (sessionId: string, sessionData: any) => api.put(`/api/v1/sessions/${sessionId}`, sessionData),
  deleteSession: (sessionId: string) => api.delete(`/api/v1/sessions/${sessionId}`),
};

// Claims API
export const claimApi = {
  getClaims: (clinicId: string) => api.get(`/api/v1/claims?clinic_id=${clinicId}`),
  getClaim: (claimId: string) => api.get(`/api/v1/claims/${claimId}`),
  createClaim: (claimData: any) => api.post('/api/v1/claims/', claimData),
  updateClaim: (claimId: string, claimData: any) => api.put(`/api/v1/claims/${claimId}`, claimData),
  submitClaim: (claimId: string) => api.post(`/api/v1/claims/${claimId}/submit`),
  approveClaim: (claimId: string, approvedAmount?: number) => api.post(`/api/v1/claims/${claimId}/approve`, { approved_amount: approvedAmount }),
  denyClaim: (claimId: string, reason: string) => api.post(`/api/v1/claims/${claimId}/deny`, { reason }),
};

// Medical Codes API
export const medicalCodeApi = {
  getMedicalCodes: (codeType?: string, state?: string) => {
    const params = new URLSearchParams();
    if (codeType) params.append('code_type', codeType);
    if (state) params.append('state', state);
    return api.get(`/api/v1/medical-codes?${params.toString()}`);
  },
  getCPTCodes: () => api.get('/api/v1/medical-codes?code_type=CPT'),
  getDSMCodes: () => api.get('/api/v1/medical-codes?code_type=DSM'),
  getICDCodes: () => api.get('/api/v1/medical-codes?code_type=ICD'),
  getStateRules: (state: string) => api.get(`/api/v1/medical-codes/state-rules/${state}`),
};

// Auth API
export const authApi = {
  login: (credentials: { username: string; password: string }) => api.post('/api/v1/auth/login', credentials),
  logout: () => api.post('/api/v1/auth/logout'),
  getCurrentUser: () => api.get('/api/v1/auth/me'),
};

export default api;
