import axios from 'axios';

const API_BASE_URL = ''; // Use relative path for API calls

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling and token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // If 401 and we haven't retried yet, try to refresh token
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        try {
          const response = await axios.post('/api/v1/auth/refresh', {
            refresh_token: refreshToken,
          });
          const { access_token } = response.data;
          localStorage.setItem('access_token', access_token);

          // Retry original request with new token
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return axios(originalRequest);
        } catch (refreshError) {
          // Refresh failed, logout user
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          // Don't redirect here - let the component handle it
          return Promise.reject(refreshError);
        }
      } else {
        // No refresh token, clear tokens
        localStorage.removeItem('access_token');
        // Don't redirect here - let the component handle it
      }
    }

    return Promise.reject(error);
  }
);

// Patient API
export const patientApi = {
  getPatients: () => api.get('/api/v1/patients/'),
  getPatient: (patientId) => api.get(`/api/v1/patients/${patientId}`),
  createPatient: (patientData) => api.post('/api/v1/patients/', patientData),
  updatePatient: (patientId, patientData) => api.put(`/api/v1/patients/${patientId}`, patientData),
  deletePatient: (patientId) => api.delete(`/api/v1/patients/${patientId}`),
  getPreAuths: (patientId) => api.get(`/api/v1/patients/${patientId}/pre-auths`),
  addPreAuth: (patientId, preAuth) => api.post(`/api/v1/patients/${patientId}/pre-auths`, preAuth),
  updatePreAuth: (patientId, preAuthId, preAuth) => api.put(`/api/v1/patients/${patientId}/pre-auths/${preAuthId}`, preAuth),
  deletePreAuth: (patientId, preAuthId) => api.delete(`/api/v1/patients/${patientId}/pre-auths/${preAuthId}`),
};

// Session API
export const sessionApi = {
  getSessions: () => api.get('/api/v1/sessions/'),
  getSession: (sessionId) => api.get(`/api/v1/sessions/${sessionId}`),
  createSession: (sessionData) => api.post('/api/v1/sessions/', sessionData),
  updateSession: (sessionId, sessionData) => api.put(`/api/v1/sessions/${sessionId}`, sessionData),
  deleteSession: (sessionId) => api.delete(`/api/v1/sessions/${sessionId}`),
};

// Scheduler API
export const schedulerApi = {
  getAppointments: (params) => api.get('/api/v1/scheduler/appointments', { params }),
  getAppointment: (appointmentId) => api.get(`/api/v1/scheduler/appointments/${appointmentId}`),
  createAppointment: (appointmentData) => api.post('/api/v1/scheduler/appointments', appointmentData),
  updateAppointment: (appointmentId, appointmentData) => api.put(`/api/v1/scheduler/appointments/${appointmentId}`, appointmentData),
  deleteAppointment: (appointmentId) => api.delete(`/api/v1/scheduler/appointments/${appointmentId}`),
};

// Clinical Documentation API
export const clinicalDocumentationApi = {
  getSessions: () => api.get('/api/v1/sessions/'),
  getDocumentation: (sessionId) => api.get(`/api/v1/clinical-documentation/sessions/${sessionId}/documentation`),
  addDocumentation: (sessionId, documentation) => api.post(`/api/v1/clinical-documentation/sessions/${sessionId}/documentation`, documentation),
  updateDocumentation: (sessionId, documentation) => api.put(`/api/v1/clinical-documentation/sessions/${sessionId}/documentation`, documentation),
  suggestCptCodes: (request) => api.post('/api/v1/clinical-documentation/suggest-cpt-codes', request),
  getPatientDocumentation: (patientId) => api.get(`/api/v1/clinical-documentation/patients/${patientId}/documentation`),
};

// Claims API
export const claimApi = {
  getClaims: () => api.get('/api/v1/claims/'),
  getClaim: (claimId) => api.get(`/api/v1/claims/${claimId}`),
  createClaim: (claimData) => api.post('/api/v1/claims/', claimData),
  updateClaim: (claimId, claimData) => api.put(`/api/v1/claims/${claimId}`, claimData),
  deleteClaim: (claimId) => api.delete(`/api/v1/claims/${claimId}`),
  submitClaim: (claimId) => api.post(`/api/v1/claims/${claimId}/submit`),
  approveClaim: (claimId, approvedAmount) => api.post(`/api/v1/claims/${claimId}/approve`, { approved_amount: approvedAmount }),
  denyClaim: (claimId, reason) => api.post(`/api/v1/claims/${claimId}/deny`, { reason }),
  getClaimsAnalytics: (clinicId) => api.get('/api/v1/claims/analytics'),
};

// Medical Codes API
export const medicalCodeApi = {
  getMedicalCodes: (codeType, state) => {
    const params = new URLSearchParams();
    if (codeType) params.append('code_type', codeType);
    if (state) params.append('state', state);
    return api.get(`/api/v1/medical-codes?${params.toString()}`);
  },
  getCPTCodes: () => api.get('/api/v1/medical-codes?code_type=CPT'),
  getDSMCodes: () => api.get('/api/v1/medical-codes?code_type=DSM'),
  getICDCodes: () => api.get('/api/v1/medical-codes?code_type=ICD'),
  getStateRules: (state) => api.get(`/api/v1/medical-codes/state-rules/${state}`),
};

// User API
export const userApi = {
  getUsers: () => api.get('/api/v1/users/'),
  getUser: (userId) => api.get(`/api/v1/users/${userId}`),
  createUser: (userData) => api.post('/api/v1/users/', userData),
  updateUser: (userId, userData) => api.put(`/api/v1/users/${userId}`, userData),
  deleteUser: (userId) => api.delete(`/api/v1/users/${userId}`),
  getDoctors: () => api.get('/api/v1/users/role/doctors'),
  getAdmins: () => api.get('/api/v1/users/role/admins'),
  getBillers: () => api.get('/api/v1/users/role/billers'),
};

// Enums API
export const enumsApi = {
  getServiceTypes: () => api.get('/api/v1/enums/service-types'),
  getCodeTypes: () => api.get('/api/v1/enums/code-types'),
  getClaimStatuses: () => api.get('/api/v1/enums/claim-statuses'),
  getAllEnums: () => api.get('/api/v1/enums/all'),
};

// Auth API
export const authApi = {
  login: (credentials) => api.post('/api/v1/auth/login', credentials),
  logout: () => api.post('/api/v1/auth/logout'),
  getCurrentUser: () => api.get('/api/v1/auth/me'),
  refreshToken: (data) => api.post('/api/v1/auth/refresh', data),
  validateToken: () => api.post('/api/v1/auth/validate-token'),
  changePassword: (data) => api.post('/api/v1/auth/change-password', data),
  forgotPassword: (data) => api.post('/api/v1/auth/forgot-password', data),
  resetPassword: (data) => api.post('/api/v1/auth/reset-password', data),
};

// AI Services API
export const aiApi = {
  // CPT Prediction
  predictCPT: (request) => api.post('/api/v1/ai/cpt/predict', request),
  recordCPTFeedback: (feedback) => api.post('/api/v1/ai/cpt/feedback', feedback),
  getCPTStats: (days = 30) => api.get(`/api/v1/ai/cpt/stats?days=${days}`),
  
  // Diagnosis Prediction (ICD-10/DSM-5)
  predictDiagnosis: (request) => api.post('/api/v1/ai/diagnosis/predict', request),
  getSupportedDiagnoses: () => api.get('/api/v1/ai/diagnosis/supported'),
  
  // Rules Engine
  checkCompliance: (request) => api.post('/api/v1/ai/rules/check-compliance', request),
  
  // Billing Rules Management
  generateBillingRule: (request) => api.post('/api/v1/ai/rules/generate', request),
  getAllBillingRules: (ruleType = null) => {
    const params = ruleType ? `?rule_type=${ruleType}` : '';
    return api.get(`/api/v1/ai/rules/all${params}`);
  },
  deleteBillingRule: (ruleId) => api.delete(`/api/v1/ai/rules/${ruleId}`),
  
  // Medical Code Updates
  fetchMedicalCodeUpdates: () => api.post('/api/v1/ai/medical-codes/fetch-updates'),

  // Denial Prediction
  predictDenialRisk: (request) => api.post('/api/v1/ai/denial/predict-risk', request),
  
  // AI Management
  getConfig: () => api.get('/api/v1/ai/config'),
  updateConfig: (updates) => api.put('/api/v1/ai/config', updates),
  getUsageSummary: (days = 30) => api.get(`/api/v1/ai/usage/summary?days=${days}`),
  getDetailedUsage: (serviceName = null, days = 7, limit = 100) => {
    const params = new URLSearchParams({ days, limit });
    if (serviceName) params.append('service_name', serviceName);
    return api.get(`/api/v1/ai/usage/detailed?${params.toString()}`);
  },
};

export default api;
