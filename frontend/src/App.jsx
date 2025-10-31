import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Provider } from 'react-redux';
import { store } from './store/store';
import { ThemeProvider as CustomThemeProvider, useTheme } from './contexts/ThemeContext';
import CSSThemeProvider from './components/ThemeProvider';
import { ErrorBoundary } from './components/ErrorBoundary';

// Import pages
import Dashboard from './pages/Dashboard';
import PatientIntake from './pages/PatientIntake';
import EditPatient from './pages/EditPatient';
import Schedule from './pages/Schedule';
import MedicalCoding from './pages/MedicalCoding';
import Claims from './pages/Claims';
import ClaimReview from './pages/ClaimReview';
import Login from './pages/Login';
import UserManagement from './pages/UserManagement';
import AIManagement from './pages/AIManagement';
import RulesManagement from './pages/RulesManagement';
import Layout from './components/Layout';
import ProtectedRoute from './components/ProtectedRoute';

// Create dynamic theme based on custom colors
const createDynamicTheme = (colors) => createTheme({
  palette: {
    primary: {
      main: colors.primary,
      light: colors.primary + '20',
      dark: colors.secondary,
    },
    secondary: {
      main: colors.secondary,
    },
    background: {
      default: '#f8fafc',
    },
    text: {
      primary: colors.text,
      secondary: colors.textSecondary,
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          textTransform: 'none',
          fontWeight: 600,
        },
        contained: {
          background: colors.gradient,
          color: '#ffffff',
          textShadow: '0 1px 2px rgba(0, 0, 0, 0.3)',
          '&:hover': {
            background: colors.gradient,
            filter: 'brightness(1.1)',
            textShadow: '0 1px 3px rgba(0, 0, 0, 0.4)',
          },
          '&.Mui-disabled': {
            background: colors.gradient,
            color: '#ffffff',
            filter: 'grayscale(1) opacity(0.6)',
          },
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          boxShadow: '0 4px 20px rgba(0, 0, 0, 0.1)',
        },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        root: {
          background: colors.gradient,
          boxShadow: '0 4px 20px rgba(0, 0, 0, 0.1)',
        },
      },
    },
  },
});

// Component that uses the theme context
const ThemedApp = () => {
  const { colors } = useTheme();
  const theme = createDynamicTheme(colors);

  return (
    <CSSThemeProvider>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <ErrorBoundary>
          <Router>
            <Routes>
            {/* Public routes */}
            <Route path="/login" element={<Login />} />

            {/* Protected routes with Layout */}
            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Dashboard />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Dashboard />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/patients"
              element={
                <ProtectedRoute>
                  <Layout>
                    <PatientIntake />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/patients/:patientId/edit"
              element={
                <ProtectedRoute>
                  <Layout>
                    <EditPatient />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/schedule"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Schedule />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/medical-coding"
              element={
                <ProtectedRoute>
                  <Layout>
                    <MedicalCoding />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/claims"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Claims />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/claims/review/:claimId"
              element={
                <ProtectedRoute>
                  <Layout>
                    <ClaimReview />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/user-management"
              element={
                <ProtectedRoute requireRole="admin">
                  <Layout>
                    <UserManagement />
                  </Layout>
                </ProtectedRoute>
              }
            />
              <Route
                path="/ai-management"
                element={
                  <ProtectedRoute requireRole="admin">
                    <Layout>
                      <AIManagement />
                    </Layout>
                  </ProtectedRoute>
                }
              />
              <Route
                path="/rules-management"
                element={
                  <ProtectedRoute requireRole="admin">
                    <Layout>
                      <RulesManagement />
                    </Layout>
                  </ProtectedRoute>
                }
              />
            </Routes>
          </Router>
        </ErrorBoundary>
      </ThemeProvider>
    </CSSThemeProvider>
  );
};

function App() {
  return (
    <Provider store={store}>
      <CustomThemeProvider>
        <ThemedApp />
      </CustomThemeProvider>
    </Provider>
  );
}

export default App;
