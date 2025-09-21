import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Provider } from 'react-redux';
import { store } from './store/store';

// Import pages
import Dashboard from './pages/Dashboard';
import PatientIntake from './pages/PatientIntake';
import EditPatient from './pages/EditPatient';
import Schedule from './pages/Schedule';
import MedicalCoding from './pages/MedicalCoding';
import Claims from './pages/Claims';
import Layout from './components/Layout';

// Create theme
const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#f5f5f5',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
  },
});

function App() {
  return (
    <Provider store={store}>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <Router>
          <Layout>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/patients" element={<PatientIntake />} />
              <Route path="/patients/:patientId/edit" element={<EditPatient />} />
              <Route path="/schedule" element={<Schedule />} />
              <Route path="/medical-coding" element={<MedicalCoding />} />
              <Route path="/claims" element={<Claims />} />
            </Routes>
          </Layout>
        </Router>
      </ThemeProvider>
    </Provider>
  );
}

export default App;
