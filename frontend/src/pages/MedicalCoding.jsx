import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Container,
  Paper,
  Typography,
  Alert,
  Snackbar,
  Button
} from '@mui/material';
import { Psychology } from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { fetchPatients } from '../store/slices/patientSlice';
import { fetchUsers } from '../store/slices/userSlice';
import { clinicalDocumentationApi, sessionApi } from '../services/api';
import SessionsList from '../components/SessionsList';
import EnhancedClinicalDocumentationDialog from '../components/EnhancedClinicalDocumentationDialog';
import LoadingSpinner from '../components/LoadingSpinner';

const MedicalCoding = () => {
  const dispatch = useDispatch();
  const [searchParams] = useSearchParams();
  const { patients } = useSelector((state) => state.patients);
  // const { users } = useSelector((state) => state.users);

  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [loadingDocumentation, setLoadingDocumentation] = useState(false);
  const [error, setError] = useState(null);
  const [selectedSession, setSelectedSession] = useState(null);
  const [documentationDialog, setDocumentationDialog] = useState(false);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });

  // Load initial data
  useEffect(() => {
    dispatch(fetchPatients('default_clinic'));
    // dispatch(fetchUsers());
    loadSessions();
  }, [dispatch]);



  // Handle sessionId from URL parameters
  useEffect(() => {
    const sessionId = searchParams.get('sessionId');
    if (sessionId && sessions.length > 0) {
      const session = sessions.find(s => s.id === sessionId);
      if (session) {
        handleSessionSelect(session);
      }
    }
  }, [searchParams, sessions]);

  const loadSessions = async (isRefresh = false) => {
    try {
      if (isRefresh) {
        setRefreshing(true);
      } else {
        setLoading(true);
      }
      setError(null);
      const response = await sessionApi.getSessions('default_clinic');
      // Handle both old APIResponse format and new direct array format
      const sessionsData = response.data?.data || response.data || response || [];
      setSessions(Array.isArray(sessionsData) ? sessionsData : []);
    } catch (err) {
      console.error('Error loading sessions:', err);
      setError('Failed to load sessions. Please try again.');
      setSessions([]); // Fallback to empty array
    } finally {
      if (isRefresh) {
        setRefreshing(false);
      } else {
        setLoading(false);
      }
    }
  };

  // Add patient names to sessions
  const sessionsWithPatientNames = useMemo(() => {
    return sessions.map(session => {
      const patient = patients.find(p => p.id === session.patient_id);

      // Handle case where patient is not found or demographics is missing
      if (!patient) {
        return {
          ...session,
          patient_name: 'Unknown Patient'
        };
      }

      if (!patient.demographics || !patient.demographics.first_name || !patient.demographics.last_name) {
        return {
          ...session,
          patient_name: 'Incomplete Patient Data'
        };
      }

      return {
        ...session,
        patient_name: `${patient.demographics.first_name} ${patient.demographics.last_name}`
      };
    });
  }, [sessions, patients]);

  const handleSessionSelect = async (session) => {
    try {
      setLoadingDocumentation(true);
      const response = await clinicalDocumentationApi.getDocumentation(session.id);
      setSelectedSession(response.data);
      setDocumentationDialog(true);
    } catch (err) {
      console.error('Error loading documentation:', err);
    } finally {
      setLoadingDocumentation(false);
    }
  };

  const handleSubmit = async (compositeNoteData) => {
    try {
      setLoadingDocumentation(true);

      if (selectedSession) {
        await clinicalDocumentationApi.updateDocumentation(selectedSession.id, compositeNoteData);
        setSnackbar({ open: true, message: 'Clinical documentation updated successfully', severity: 'success' });

        // Close dialog after successful save
        setDocumentationDialog(false);

        // Reload sessions immediately to update the completion percentage
        await loadSessions(true); // Use refresh mode to avoid full loading state
      } else {
        console.error('No session selected');
        return;
      }
    } catch (err) {
      console.error('Error saving documentation:', err);
      setSnackbar({ open: true, message: 'Failed to save documentation', severity: 'error' });
    } finally {
      setLoadingDocumentation(false);
    }
  };



  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          <Psychology sx={{ mr: 1, verticalAlign: 'middle' }} />
          Session Coding
        </Typography>

        {error && (
          <Alert
            severity="error"
            sx={{ mb: 2 }}
            onClose={() => setError(null)}
            action={
              <Button color="inherit" size="small" onClick={loadSessions}>
                Retry
              </Button>
            }
          >
            {error}
          </Alert>
        )}

        <SessionsList
          sessions={sessionsWithPatientNames}
          loading={loading}
          refreshing={refreshing}
          onSessionSelect={handleSessionSelect}
          searchParams={searchParams}
        />

        <EnhancedClinicalDocumentationDialog
          open={documentationDialog}
          onClose={() => setDocumentationDialog(false)}
          selectedSession={selectedSession}
          onSubmit={handleSubmit}
          loadingDocumentation={loadingDocumentation}
        />

        {/* Snackbar for notifications */}
        <Snackbar
          open={snackbar.open}
          autoHideDuration={6000}
          onClose={() => setSnackbar(prev => ({ ...prev, open: false }))}
        >
          <Alert
            onClose={() => setSnackbar(prev => ({ ...prev, open: false }))}
            severity={snackbar.severity}
            sx={{ width: '100%' }}
          >
            {snackbar.message}
          </Alert>
        </Snackbar>
      </Paper>
    </Container>
  );
};

export default MedicalCoding;