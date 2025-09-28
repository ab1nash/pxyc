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
import { clinicalDocumentationApi, sessionApi } from '../services/enhancedApi';
import SessionsList from '../components/SessionsList';
import ClinicalDocumentationDialog from '../components/ClinicalDocumentationDialog';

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
  // const [tabValue, setTabValue] = useState(0);

  // Form states
  const [formData, setFormData] = useState({
    assessment: '',
    diagnosis: '',
    treatment_plan: '',
    notes: '',
    dsm_code: '',
    dsm_description: '',
    icd_code: '',
    icd_description: '',
    cpt_codes: [],
    modifiers: [],
    dsm_codes: [],
    icd_codes: [],
  });

  const [suggestedCptCodes, setSuggestedCptCodes] = useState([]);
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
      setFormData({
        assessment: response.data.assessment || '',
        diagnosis: response.data.diagnosis || '',
        treatment_plan: response.data.treatment_plan || '',
        notes: response.data.notes || '',
        dsm_code: '',
        dsm_description: '',
        icd_code: '',
        icd_description: '',
        cpt_codes: response.data.cpt_codes || [],
        modifiers: response.data.modifiers || [],
        dsm_codes: response.data.dsm_codes || [],
        icd_codes: response.data.icd_codes || [],
      });
      setSuggestedCptCodes(response.data.suggested_cpt_codes || []);
      setDocumentationDialog(true);
    } catch (err) {
      console.error('Error loading documentation:', err);
    } finally {
      setLoadingDocumentation(false);
    }
  };

  const handleFormChange = useCallback((field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  }, []);

  const handleAddDsmCode = useCallback(() => {
    if (!formData.dsm_code.trim()) return;

    const newDsmCode = {
      code: formData.dsm_code.trim(),
      description: formData.dsm_description.trim(),
      id: Date.now() // Simple ID for React key
    };

    setFormData(prev => ({
      ...prev,
      dsm_codes: [...(prev.dsm_codes || []), newDsmCode],
      dsm_code: '',
      dsm_description: ''
    }));
  }, [formData.dsm_code, formData.dsm_description]);

  const handleAddIcdCode = useCallback(() => {
    if (!formData.icd_code.trim()) return;

    const newIcdCode = {
      code: formData.icd_code.trim(),
      description: formData.icd_description.trim(),
      id: Date.now() // Simple ID for React key
    };

    setFormData(prev => ({
      ...prev,
      icd_codes: [...(prev.icd_codes || []), newIcdCode],
      icd_code: '',
      icd_description: ''
    }));
  }, [formData.icd_code, formData.icd_description]);

  const handleSelectCptCode = useCallback((cptCode) => {
    setFormData(prev => ({
      ...prev,
      cpt_codes: [cptCode.code],
      modifiers: cptCode.modifiers || []
    }));
  }, []);

  const handleRemoveDsmCode = useCallback((codeId) => {
    setFormData(prev => ({
      ...prev,
      dsm_codes: (prev.dsm_codes || []).filter(code => code.id !== codeId)
    }));
  }, []);

  const handleRemoveIcdCode = useCallback((codeId) => {
    setFormData(prev => ({
      ...prev,
      icd_codes: (prev.icd_codes || []).filter(code => code.id !== codeId)
    }));
  }, []);

  const handleSubmit = async () => {
    try {
      setLoadingDocumentation(true);

      if (selectedSession) {
        await clinicalDocumentationApi.updateDocumentation(selectedSession.id, formData);
        setSnackbar({ open: true, message: 'Clinical documentation updated successfully', severity: 'success' });

        // Close dialog after successful save
        setDocumentationDialog(false);

        // Reload sessions after a short delay to allow dialog to close smoothly
        setTimeout(() => {
          loadSessions(true); // Use refresh mode to avoid full loading state
        }, 300);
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
          Medical Coding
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

        <ClinicalDocumentationDialog
          open={documentationDialog}
          onClose={() => setDocumentationDialog(false)}
          selectedSession={selectedSession}
          formData={formData}
          onFormChange={handleFormChange}
          onAddDsmCode={handleAddDsmCode}
          onAddIcdCode={handleAddIcdCode}
          onRemoveDsmCode={handleRemoveDsmCode}
          onRemoveIcdCode={handleRemoveIcdCode}
          onSelectCptCode={handleSelectCptCode}
          suggestedCptCodes={suggestedCptCodes}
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