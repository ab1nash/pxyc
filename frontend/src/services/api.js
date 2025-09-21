import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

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
  getPatients: (clinicId) => api.get(`/api/v1/patients?clinic_id=${clinicId}`),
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
  getSessions: (clinicId) => api.get(`/api/v1/sessions?clinic_id=${clinicId}`),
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
  getSessions: () => api.get('/api/v1/sessions'),
  getDocumentation: (sessionId) => api.get(`/api/v1/clinical-documentation/sessions/${sessionId}/documentation`),
  addDocumentation: (sessionId, documentation) => api.post(`/api/v1/clinical-documentation/sessions/${sessionId}/documentation`, documentation),
  updateDocumentation: (sessionId, documentation) => api.put(`/api/v1/clinical-documentation/sessions/${sessionId}/documentation`, documentation),
  suggestCptCodes: (request) => api.post('/api/v1/clinical-documentation/suggest-cpt-codes', request),
  getPatientDocumentation: (patientId) => api.get(`/api/v1/clinical-documentation/patients/${patientId}/documentation`),
};

// Claims API
export const claimApi = {
  getClaims: (clinicId) => api.get(`/api/v1/claims?clinic_id=${clinicId}`),
  getClaim: (claimId) => api.get(`/api/v1/claims/${claimId}`),
  createClaim: (claimData) => api.post('/api/v1/claims/', claimData),
  updateClaim: (claimId, claimData) => api.put(`/api/v1/claims/${claimId}`, claimData),
  submitClaim: (claimId) => api.post(`/api/v1/claims/${claimId}/submit`),
  approveClaim: (claimId, approvedAmount) => api.post(`/api/v1/claims/${claimId}/approve`, { approved_amount: approvedAmount }),
  denyClaim: (claimId, reason) => api.post(`/api/v1/claims/${claimId}/deny`, { reason }),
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
  getUsers: (clinicId) => api.get(`/api/v1/users?clinic_id=${clinicId}`),
  getUser: (userId) => api.get(`/api/v1/users/${userId}`),
  createUser: (userData) => api.post('/api/v1/users/', userData),
  updateUser: (userId, userData) => api.put(`/api/v1/users/${userId}`, userData),
  deleteUser: (userId) => api.delete(`/api/v1/users/${userId}`),
  getDoctors: (clinicId) => api.get(`/api/v1/users/role/doctors?clinic_id=${clinicId}`),
  getAdmins: (clinicId) => api.get(`/api/v1/users/role/admins?clinic_id=${clinicId}`),
  getBillers: (clinicId) => api.get(`/api/v1/users/role/billers?clinic_id=${clinicId}`),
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
};

export default api;
