import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { sessionApi } from '../../services/api';

const initialState = {
  sessions: [],
  currentSession: null,
  loading: false,
  error: null,
};

// Async thunks
export const fetchSessions = createAsyncThunk(
  'sessions/fetchSessions',
  async (clinicId) => {
    const response = await sessionApi.getSessions(clinicId);
    return response.data;
  }
);

export const createSession = createAsyncThunk(
  'sessions/createSession',
  async (sessionData) => {
    const response = await sessionApi.createSession(sessionData);
    return response.data;
  }
);

export const updateSession = createAsyncThunk(
  'sessions/updateSession',
  async ({ sessionId, sessionData }) => {
    const response = await sessionApi.updateSession(sessionId, sessionData);
    return response.data;
  }
);

export const deleteSession = createAsyncThunk(
  'sessions/deleteSession',
  async (sessionId) => {
    await sessionApi.deleteSession(sessionId);
    return sessionId;
  }
);

const sessionSlice = createSlice({
  name: 'sessions',
  initialState,
  reducers: {
    setCurrentSession: (state, action) => {
      state.currentSession = action.payload;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch sessions
      .addCase(fetchSessions.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchSessions.fulfilled, (state, action) => {
        state.loading = false;
        state.sessions = action.payload;
      })
      .addCase(fetchSessions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to fetch sessions';
      })
      // Create session
      .addCase(createSession.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createSession.fulfilled, (state, action) => {
        state.loading = false;
        state.sessions.push(action.payload);
      })
      .addCase(createSession.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to create session';
      })
      // Update session
      .addCase(updateSession.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateSession.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.sessions.findIndex(s => s.id === action.payload.id);
        if (index !== -1) {
          state.sessions[index] = action.payload;
        }
        if (state.currentSession?.id === action.payload.id) {
          state.currentSession = action.payload;
        }
      })
      .addCase(updateSession.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to update session';
      })
      // Delete session
      .addCase(deleteSession.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(deleteSession.fulfilled, (state, action) => {
        state.loading = false;
        state.sessions = state.sessions.filter(s => s.id !== action.payload);
        if (state.currentSession?.id === action.payload) {
          state.currentSession = null;
        }
      })
      .addCase(deleteSession.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || 'Failed to delete session';
      });
  },
});

export const { setCurrentSession, clearError } = sessionSlice.actions;
export default sessionSlice.reducer;
