import { configureStore } from '@reduxjs/toolkit';
import patientReducer from './slices/patientSlice';
import sessionReducer from './slices/sessionSlice';
import claimReducer from './slices/claimSlice';
import authReducer from './slices/authSlice';
import userReducer from './slices/userSlice';

export const store = configureStore({
  reducer: {
    patients: patientReducer,
    sessions: sessionReducer,
    claims: claimReducer,
    auth: authReducer,
    users: userReducer,
  },
});

// Export types for use in components (converted from TypeScript types)
export const getRootState = () => store.getState();
export const getAppDispatch = () => store.dispatch;
