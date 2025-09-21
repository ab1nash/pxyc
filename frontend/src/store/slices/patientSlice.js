import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { Patient, Demographics, InsuranceInfo, PreAuthorization } from '../../types/patient';
import { patientApi } from '../../services/api';

const initialState = {
  patients: [],
  currentPatient: null,
  loading: false,
  error: null,
};

// Async thunks
export const fetchPatients = createAsyncThunk(
  'patients/fetchPatients',
  async (clinicId) => {
    const response = await patientApi.getPatients(clinicId);
    return response.data;
  }
);

export const fetchPatient = createAsyncThunk(
  'patients/fetchPatient',
  async (patientId) => {
    const response = await patientApi.getPatient(patientId);
    return response.data;
  }
);

export const createPatient = createAsyncThunk(
  'patients/createPatient',
  async (patientData) => {
    const response = await patientApi.createPatient(patientData);
    return response.data;
  }
);

export const updatePatient = createAsyncThunk(
  'patients/updatePatient',
  async ({ patientId, patientData }) => {
    const response = await patientApi.updatePatient(patientId, patientData);
    return response.data;
  }
);

export const deletePatient = createAsyncThunk(
  'patients/deletePatient',
  async (patientId) => {
    await patientApi.deletePatient(patientId);
    return patientId;
  }
);

export const addPreAuth = createAsyncThunk(
  'patients/addPreAuth',
  async ({ patientId, preAuth }) => {
    const response = await patientApi.addPreAuth(patientId, preAuth);
    return response.data;
  }
);

const patientSlice = createSlice({
  name: 'patients',
  initialState,
  reducers: {
    setCurrentPatient: (state, action) => {
      state.currentPatient = action.payload;
    },
    clearCurrentPatient: (state) => {
      state.currentPatient = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch patients
      .addCase(fetchPatients.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchPatients.fulfilled, (state, action) => {
        state.loading = false;
        state.patients = action.payload;
      })
      .addCase(fetchPatients.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to fetch patients';
      })
      // Fetch single patient
      .addCase(fetchPatient.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchPatient.fulfilled, (state, action) => {
        state.loading = false;
        state.currentPatient = action.payload;
      })
      .addCase(fetchPatient.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to fetch patient';
      })
      // Create patient
      .addCase(createPatient.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createPatient.fulfilled, (state, action) => {
        state.loading = false;
        state.patients.push(action.payload);
      })
      .addCase(createPatient.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to create patient';
      })
      // Update patient
      .addCase(updatePatient.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updatePatient.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.patients.findIndex(p => p.id === action.payload.id);
        if (index !== -1) {
          state.patients[index] = action.payload;
        }
        if (state.currentPatient?.id === action.payload.id) {
          state.currentPatient = action.payload;
        }
      })
      .addCase(updatePatient.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to update patient';
      })
      // Delete patient
      .addCase(deletePatient.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(deletePatient.fulfilled, (state, action) => {
        state.loading = false;
        state.patients = state.patients.filter(p => p.id !== action.payload);
        if (state.currentPatient?.id === action.payload) {
          state.currentPatient = null;
        }
      })
      .addCase(deletePatient.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to delete patient';
      })
      // Add pre-auth
      .addCase(addPreAuth.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(addPreAuth.fulfilled, (state, action) => {
        state.loading = false;
        const patient = state.patients.find(p => p.id === action.payload.patientId);
        if (patient) {
          patient.pre_auths.push(action.payload);
        }
        if (state.currentPatient?.id === action.payload.patientId) {
          state.currentPatient.pre_auths.push(action.payload);
        }
      })
      .addCase(addPreAuth.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to add pre-authorization';
      });
  },
});

export const { setCurrentPatient, clearCurrentPatient, clearError } = patientSlice.actions;
export default patientSlice.reducer;
