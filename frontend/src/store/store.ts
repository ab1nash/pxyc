import { configureStore } from '@reduxjs/toolkit';
import patientReducer from './slices/patientSlice';
import sessionReducer from './slices/sessionSlice';
import claimReducer from './slices/claimSlice';
import authReducer from './slices/authSlice';

export const store = configureStore({
  reducer: {
    patients: patientReducer,
    sessions: sessionReducer,
    claims: claimReducer,
    auth: authReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
