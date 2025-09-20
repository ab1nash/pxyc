import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { Patient, Demographics, InsuranceInfo, PreAuthorization } from '../../types/patient';
import { patientApi } from '../../services/api';

interface PatientState {
  patients: Patient[];
  currentPatient: Patient | null;
  loading: boolean;
  error: string | null;
}

const initialState: PatientState = {
  patients: [],
  currentPatient: null,
  loading: false,
  error: null,
};

// Async thunks
export const fetchPatients = createAsyncThunk(
  'patients/fetchPatients',
  async (clinicId: string) => {
    const response = await patientApi.getPatients(clinicId);
    return response.data;
  }
);

export const createPatient = createAsyncThunk(
  'patients/createPatient',
  async (patientData: { demographics: Demographics; insurance: InsuranceInfo; notes?: string }) => {
    const response = await patientApi.createPatient(patientData);
    return response.data;
  }
);

export const updatePatient = createAsyncThunk(
  'patients/updatePatient',
  async ({ patientId, patientData }: { patientId: string; patientData: Partial<Patient> }) => {
    const response = await patientApi.updatePatient(patientId, patientData);
    return response.data;
  }
);

export const deletePatient = createAsyncThunk(
  'patients/deletePatient',
  async (patientId: string) => {
    await patientApi.deletePatient(patientId);
    return patientId;
  }
);

export const addPreAuth = createAsyncThunk(
  'patients/addPreAuth',
  async ({ patientId, preAuth }: { patientId: string; preAuth: PreAuthorization }) => {
    const response = await patientApi.addPreAuth(patientId, preAuth);
    return response.data;
  }
);

const patientSlice = createSlice({
  name: 'patients',
  initialState,
  reducers: {
    setCurrentPatient: (state, action: PayloadAction<Patient | null>) => {
      state.currentPatient = action.payload;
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

export const { setCurrentPatient, clearError } = patientSlice.actions;
export default patientSlice.reducer;
