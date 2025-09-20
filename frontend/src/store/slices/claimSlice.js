import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { claimApi } from '../../services/api';

const initialState = {
  claims: [],
  currentClaim: null,
  loading: false,
  error: null,
};

// Async thunks
export const fetchClaims = createAsyncThunk(
  'claims/fetchClaims',
  async (clinicId) => {
    const response = await claimApi.getClaims(clinicId);
    return response.data;
  }
);

export const createClaim = createAsyncThunk(
  'claims/createClaim',
  async (claimData) => {
    const response = await claimApi.createClaim(claimData);
    return response.data;
  }
);

export const updateClaim = createAsyncThunk(
  'claims/updateClaim',
  async ({ claimId, claimData }) => {
    const response = await claimApi.updateClaim(claimId, claimData);
    return response.data;
  }
);

export const deleteClaim = createAsyncThunk(
  'claims/deleteClaim',
  async (claimId) => {
    await claimApi.deleteClaim(claimId);
    return claimId;
  }
);

export const submitClaim = createAsyncThunk(
  'claims/submitClaim',
  async (claimId) => {
    const response = await claimApi.submitClaim(claimId);
    return response.data;
  }
);

export const approveClaim = createAsyncThunk(
  'claims/approveClaim',
  async ({ claimId, approvedAmount }) => {
    const response = await claimApi.approveClaim(claimId, approvedAmount);
    return response.data;
  }
);

export const denyClaim = createAsyncThunk(
  'claims/denyClaim',
  async ({ claimId, reason }) => {
    const response = await claimApi.denyClaim(claimId, reason);
    return response.data;
  }
);

const claimSlice = createSlice({
  name: 'claims',
  initialState,
  reducers: {
    setCurrentClaim: (state, action) => {
      state.currentClaim = action.payload;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch claims
      .addCase(fetchClaims.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchClaims.fulfilled, (state, action) => {
        state.loading = false;
        state.claims = action.payload;
      })
      .addCase(fetchClaims.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to fetch claims';
      })
      // Create claim
      .addCase(createClaim.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createClaim.fulfilled, (state, action) => {
        state.loading = false;
        state.claims.push(action.payload);
      })
      .addCase(createClaim.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to create claim';
      })
      // Update claim
      .addCase(updateClaim.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateClaim.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.claims.findIndex(c => c.id === action.payload.id);
        if (index !== -1) {
          state.claims[index] = action.payload;
        }
        if (state.currentClaim?.id === action.payload.id) {
          state.currentClaim = action.payload;
        }
      })
      .addCase(updateClaim.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to update claim';
      })
      // Delete claim
      .addCase(deleteClaim.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(deleteClaim.fulfilled, (state, action) => {
        state.loading = false;
        state.claims = state.claims.filter(c => c.id !== action.payload);
        if (state.currentClaim?.id === action.payload) {
          state.currentClaim = null;
        }
      })
      .addCase(deleteClaim.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to delete claim';
      })
      // Submit claim
      .addCase(submitClaim.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(submitClaim.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.claims.findIndex(c => c.id === action.payload.id);
        if (index !== -1) {
          state.claims[index] = action.payload;
        }
        if (state.currentClaim?.id === action.payload.id) {
          state.currentClaim = action.payload;
        }
      })
      .addCase(submitClaim.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to submit claim';
      })
      // Approve claim
      .addCase(approveClaim.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(approveClaim.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.claims.findIndex(c => c.id === action.payload.id);
        if (index !== -1) {
          state.claims[index] = action.payload;
        }
        if (state.currentClaim?.id === action.payload.id) {
          state.currentClaim = action.payload;
        }
      })
      .addCase(approveClaim.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to approve claim';
      })
      // Deny claim
      .addCase(denyClaim.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(denyClaim.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.claims.findIndex(c => c.id === action.payload.id);
        if (index !== -1) {
          state.claims[index] = action.payload;
        }
        if (state.currentClaim?.id === action.payload.id) {
          state.currentClaim = action.payload;
        }
      })
      .addCase(denyClaim.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to deny claim';
      });
  },
});

export const { setCurrentClaim, clearError } = claimSlice.actions;
export default claimSlice.reducer;
