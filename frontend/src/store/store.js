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

// Export types for use in components (converted from TypeScript types)
export const getRootState = () => store.getState();
export const getAppDispatch = () => store.dispatch;
