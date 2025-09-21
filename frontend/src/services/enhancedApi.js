/**
 * Enhanced API Service with Error Handling and Data Consolidation
 * Wraps the base API with retry mechanisms, offline support, and graceful degradation
 */

import axios from 'axios';
import errorService from './errorService';
import dataConsolidationService from './dataConsolidationService';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 second timeout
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

/**
 * Enhanced API call wrapper
 */
const enhancedApiCall = (apiCall, options = {}) => {
  return errorService.makeApiCall(apiCall, {
    context: options.context || 'API_CALL',
    fallbackData: options.fallbackData,
    onRetry: options.onRetry
  });
};

/**
 * Enhanced API with data consolidation
 */
const enhancedApiWithFallback = (apiCall, key, options = {}) => {
  return dataConsolidationService.getDataWithFallback(key, apiCall, {
    context: options.context || `API_${key.toUpperCase()}`,
    fallbackData: options.fallbackData,
    useCache: options.useCache !== false,
    cacheKey: options.cacheKey || key
  });
};

// Patient API with enhanced error handling
export const patientApi = {
  getPatients: (clinicId, options = {}) => 
    enhancedApiWithFallback(
      () => api.get(`/api/v1/patients?clinic_id=${clinicId}`),
      'patients',
      { context: 'GET_PATIENTS', ...options }
    ),
    
  getPatient: (patientId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/patients/${patientId}`),
      { context: 'GET_PATIENT', ...options }
    ),
    
  createPatient: (patientData, options = {}) => 
    enhancedApiCall(
      () => api.post('/api/v1/patients/', patientData),
      { context: 'CREATE_PATIENT', ...options }
    ),
    
  updatePatient: (patientId, patientData, options = {}) => 
    enhancedApiCall(
      () => api.put(`/api/v1/patients/${patientId}`, patientData),
      { context: 'UPDATE_PATIENT', ...options }
    ),
    
  deletePatient: (patientId, options = {}) => 
    enhancedApiCall(
      () => api.delete(`/api/v1/patients/${patientId}`),
      { context: 'DELETE_PATIENT', ...options }
    ),
    
  getPreAuths: (patientId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/patients/${patientId}/pre-auths`),
      { context: 'GET_PRE_AUTHS', ...options }
    ),
    
  addPreAuth: (patientId, preAuth, options = {}) => 
    enhancedApiCall(
      () => api.post(`/api/v1/patients/${patientId}/pre-auths`, preAuth),
      { context: 'ADD_PRE_AUTH', ...options }
    ),
    
  updatePreAuth: (patientId, preAuthId, preAuth, options = {}) => 
    enhancedApiCall(
      () => api.put(`/api/v1/patients/${patientId}/pre-auths/${preAuthId}`, preAuth),
      { context: 'UPDATE_PRE_AUTH', ...options }
    ),
    
  deletePreAuth: (patientId, preAuthId, options = {}) => 
    enhancedApiCall(
      () => api.delete(`/api/v1/patients/${patientId}/pre-auths/${preAuthId}`),
      { context: 'DELETE_PRE_AUTH', ...options }
    ),
};

// Session API with enhanced error handling
export const sessionApi = {
  getSessions: (clinicId, options = {}) => 
    enhancedApiWithFallback(
      () => api.get(`/api/v1/sessions?clinic_id=${clinicId}`),
      'sessions',
      { context: 'GET_SESSIONS', ...options }
    ),
    
  getSession: (sessionId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/sessions/${sessionId}`),
      { context: 'GET_SESSION', ...options }
    ),
    
  createSession: (sessionData, options = {}) => 
    enhancedApiCall(
      () => api.post('/api/v1/sessions/', sessionData),
      { context: 'CREATE_SESSION', ...options }
    ),
    
  updateSession: (sessionId, sessionData, options = {}) => 
    enhancedApiCall(
      () => api.put(`/api/v1/sessions/${sessionId}`, sessionData),
      { context: 'UPDATE_SESSION', ...options }
    ),
    
  deleteSession: (sessionId, options = {}) => 
    enhancedApiCall(
      () => api.delete(`/api/v1/sessions/${sessionId}`),
      { context: 'DELETE_SESSION', ...options }
    ),
};

// Claims API with enhanced error handling
export const claimApi = {
  getClaims: (clinicId, options = {}) => 
    enhancedApiWithFallback(
      () => api.get(`/api/v1/claims?clinic_id=${clinicId}`),
      'claims',
      { context: 'GET_CLAIMS', ...options }
    ),
    
  getClaim: (claimId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/claims/${claimId}`),
      { context: 'GET_CLAIM', ...options }
    ),
    
  createClaim: (claimData, options = {}) => 
    enhancedApiCall(
      () => api.post('/api/v1/claims/', claimData),
      { context: 'CREATE_CLAIM', ...options }
    ),
    
  updateClaim: (claimId, claimData, options = {}) => 
    enhancedApiCall(
      () => api.put(`/api/v1/claims/${claimId}`, claimData),
      { context: 'UPDATE_CLAIM', ...options }
    ),
    
  submitClaim: (claimId, options = {}) => 
    enhancedApiCall(
      () => api.post(`/api/v1/claims/${claimId}/submit`),
      { context: 'SUBMIT_CLAIM', ...options }
    ),
    
  approveClaim: (claimId, approvedAmount, options = {}) => 
    enhancedApiCall(
      () => api.post(`/api/v1/claims/${claimId}/approve`, { approved_amount: approvedAmount }),
      { context: 'APPROVE_CLAIM', ...options }
    ),
    
  denyClaim: (claimId, reason, options = {}) => 
    enhancedApiCall(
      () => api.post(`/api/v1/claims/${claimId}/deny`, { reason }),
      { context: 'DENY_CLAIM', ...options }
    ),
    
  // Analytics endpoint with fallback
  getClaimsAnalytics: (clinicId, options = {}) => 
    enhancedApiWithFallback(
      () => api.get(`/api/v1/claims/analytics?clinic_id=${clinicId}`),
      'analytics',
      { context: 'GET_CLAIMS_ANALYTICS', ...options }
    ),
};

// User API with enhanced error handling
export const userApi = {
  getUsers: (clinicId, options = {}) => 
    enhancedApiWithFallback(
      () => api.get(`/api/v1/users?clinic_id=${clinicId}`),
      'users',
      { context: 'GET_USERS', ...options }
    ),
    
  getUser: (userId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/users/${userId}`),
      { context: 'GET_USER', ...options }
    ),
    
  createUser: (userData, options = {}) => 
    enhancedApiCall(
      () => api.post('/api/v1/users/', userData),
      { context: 'CREATE_USER', ...options }
    ),
    
  updateUser: (userId, userData, options = {}) => 
    enhancedApiCall(
      () => api.put(`/api/v1/users/${userId}`, userData),
      { context: 'UPDATE_USER', ...options }
    ),
    
  deleteUser: (userId, options = {}) => 
    enhancedApiCall(
      () => api.delete(`/api/v1/users/${userId}`),
      { context: 'DELETE_USER', ...options }
    ),
    
  getDoctors: (clinicId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/users/role/doctors?clinic_id=${clinicId}`),
      { context: 'GET_DOCTORS', ...options }
    ),
    
  getAdmins: (clinicId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/users/role/admins?clinic_id=${clinicId}`),
      { context: 'GET_ADMINS', ...options }
    ),
    
  getBillers: (clinicId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/users/role/billers?clinic_id=${clinicId}`),
      { context: 'GET_BILLERS', ...options }
    ),
};

// Enums API with enhanced error handling
export const enumsApi = {
  getServiceTypes: (options = {}) => 
    enhancedApiWithFallback(
      () => api.get('/api/v1/enums/service-types'),
      'serviceTypes',
      { context: 'GET_SERVICE_TYPES', ...options }
    ),
    
  getCodeTypes: (options = {}) => 
    enhancedApiCall(
      () => api.get('/api/v1/enums/code-types'),
      { context: 'GET_CODE_TYPES', ...options }
    ),
    
  getClaimStatuses: (options = {}) => 
    enhancedApiWithFallback(
      () => api.get('/api/v1/enums/claim-statuses'),
      'claimStatuses',
      { context: 'GET_CLAIM_STATUSES', ...options }
    ),
    
  getAllEnums: (options = {}) => 
    enhancedApiCall(
      () => api.get('/api/v1/enums/all'),
      { context: 'GET_ALL_ENUMS', ...options }
    ),
};

// Clinical Documentation API with enhanced error handling
export const clinicalDocumentationApi = {
  getSessions: (options = {}) => 
    enhancedApiCall(
      () => api.get('/api/v1/sessions'),
      { context: 'GET_CLINICAL_SESSIONS', ...options }
    ),
    
  getDocumentation: (sessionId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/clinical-documentation/sessions/${sessionId}/documentation`),
      { context: 'GET_DOCUMENTATION', ...options }
    ),
    
  addDocumentation: (sessionId, documentation, options = {}) => 
    enhancedApiCall(
      () => api.post(`/api/v1/clinical-documentation/sessions/${sessionId}/documentation`, documentation),
      { context: 'ADD_DOCUMENTATION', ...options }
    ),
    
  updateDocumentation: (sessionId, documentation, options = {}) => 
    enhancedApiCall(
      () => api.put(`/api/v1/clinical-documentation/sessions/${sessionId}/documentation`, documentation),
      { context: 'UPDATE_DOCUMENTATION', ...options }
    ),
    
  suggestCptCodes: (request, options = {}) => 
    enhancedApiCall(
      () => api.post('/api/v1/clinical-documentation/suggest-cpt-codes', request),
      { context: 'SUGGEST_CPT_CODES', ...options }
    ),
    
  getPatientDocumentation: (patientId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/clinical-documentation/patients/${patientId}/documentation`),
      { context: 'GET_PATIENT_DOCUMENTATION', ...options }
    ),
};

// Medical Codes API with enhanced error handling
export const medicalCodeApi = {
  getMedicalCodes: (codeType, state, options = {}) => {
    const params = new URLSearchParams();
    if (codeType) params.append('code_type', codeType);
    if (state) params.append('state', state);
    return enhancedApiCall(
      () => api.get(`/api/v1/medical-codes?${params.toString()}`),
      { context: 'GET_MEDICAL_CODES', ...options }
    );
  },
  
  getCPTCodes: (options = {}) => 
    enhancedApiCall(
      () => api.get('/api/v1/medical-codes?code_type=CPT'),
      { context: 'GET_CPT_CODES', ...options }
    ),
    
  getDSMCodes: (options = {}) => 
    enhancedApiCall(
      () => api.get('/api/v1/medical-codes?code_type=DSM'),
      { context: 'GET_DSM_CODES', ...options }
    ),
    
  getICDCodes: (options = {}) => 
    enhancedApiCall(
      () => api.get('/api/v1/medical-codes?code_type=ICD'),
      { context: 'GET_ICD_CODES', ...options }
    ),
    
  getStateRules: (state, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/medical-codes/state-rules/${state}`),
      { context: 'GET_STATE_RULES', ...options }
    ),
};

// Scheduler API with enhanced error handling
export const schedulerApi = {
  getAppointments: (params, options = {}) => 
    enhancedApiCall(
      () => api.get('/api/v1/scheduler/appointments', { params }),
      { context: 'GET_APPOINTMENTS', ...options }
    ),
    
  getAppointment: (appointmentId, options = {}) => 
    enhancedApiCall(
      () => api.get(`/api/v1/scheduler/appointments/${appointmentId}`),
      { context: 'GET_APPOINTMENT', ...options }
    ),
    
  createAppointment: (appointmentData, options = {}) => 
    enhancedApiCall(
      () => api.post('/api/v1/scheduler/appointments', appointmentData),
      { context: 'CREATE_APPOINTMENT', ...options }
    ),
    
  updateAppointment: (appointmentId, appointmentData, options = {}) => 
    enhancedApiCall(
      () => api.put(`/api/v1/scheduler/appointments/${appointmentId}`, appointmentData),
      { context: 'UPDATE_APPOINTMENT', ...options }
    ),
    
  deleteAppointment: (appointmentId, options = {}) => 
    enhancedApiCall(
      () => api.delete(`/api/v1/scheduler/appointments/${appointmentId}`),
      { context: 'DELETE_APPOINTMENT', ...options }
    ),
};

// Auth API with enhanced error handling
export const authApi = {
  login: (credentials, options = {}) => 
    enhancedApiCall(
      () => api.post('/api/v1/auth/login', credentials),
      { context: 'LOGIN', ...options }
    ),
    
  logout: (options = {}) => 
    enhancedApiCall(
      () => api.post('/api/v1/auth/logout'),
      { context: 'LOGOUT', ...options }
    ),
    
  getCurrentUser: (options = {}) => 
    enhancedApiCall(
      () => api.get('/api/v1/auth/me'),
      { context: 'GET_CURRENT_USER', ...options }
    ),
};

// Data consolidation utilities
export const dataConsolidation = {
  // Load all critical data for a page
  loadPageData: (pageName, apiCalls, options = {}) => {
    return dataConsolidationService.consolidateApiCalls(apiCalls, {
      context: `PAGE_${pageName.toUpperCase()}`,
      ...options
    });
  },
  
  // Clear cache
  clearCache: (key = null) => {
    dataConsolidationService.clearCache(key);
  },
  
  // Get cache stats
  getCacheStats: () => {
    return dataConsolidationService.getCacheStats();
  },
  
  // Get error stats
  getErrorStats: () => {
    return errorService.getErrorStats();
  }
};

// Export services for direct access
export { errorService, dataConsolidationService };

export default api;
