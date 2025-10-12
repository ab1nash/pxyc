/**
 * Generate Claim Dialog
 * 
 * Smart dialog for generating claims:
 * 1. Select patient
 * 2. Select sessions to include
 * 3. Auto-populate provider info
 */
import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Grid,
  Alert,
  CircularProgress,
  Typography,
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Checkbox,
  FormControlLabel,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  Chip,
  InputAdornment,
} from '@mui/material';
import { CheckCircle, Person, CalendarToday, Search as SearchIcon } from '@mui/icons-material';
import { patientApi, sessionApi } from '../services/api';
import claimOrchestratorApi from '../services/claimOrchestratorApi';

const GenerateClaimDialog = ({ open, onClose, onSuccess }) => {
  const [loading, setLoading] = useState(false);
  const [loadingData, setLoadingData] = useState(false);
  const [error, setError] = useState(null);
  const [step, setStep] = useState(1); // 1: Select patient, 2: Select sessions, 3: Review
  
  // Data lists
  const [patients, setPatients] = useState([]);
  const [sessions, setSessions] = useState([]);
  
  // Selected data
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [selectedSessions, setSelectedSessions] = useState([]);
  const [priorAuthNumber, setPriorAuthNumber] = useState('');
  
  // Search state
  const [searchTerm, setSearchTerm] = useState('');

  // Load patients on open
  useEffect(() => {
    if (open) {
      loadPatients();
    } else {
      // Reset on close
      setStep(1);
      setSelectedPatient(null);
      setSelectedSessions([]);
      setSessions([]);
      setPriorAuthNumber('');
      setError(null);
      setSearchTerm('');
    }
  }, [open]);

  const loadPatients = async () => {
    try {
      setLoadingData(true);
      const response = await patientApi.getPatients();
      const patientData = response.data?.data || response.data || [];
      setPatients(Array.isArray(patientData) ? patientData : []);
    } catch (err) {
      console.error('Error loading patients:', err);
      setError('Failed to load patients: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoadingData(false);
    }
  };

  const loadSessionsForPatient = async (patientId) => {
    try {
      setLoadingData(true);
      // In production, this would be a dedicated endpoint to get unbilled sessions
      const response = await sessionApi.getSessions();
      const allSessions = response.data?.data || response.data || [];
      
      // Filter sessions for this patient that haven't been claimed yet
      const patientSessions = allSessions.filter(
        s => s.patient_id === patientId && !s.claim_id
      );
      
      setSessions(patientSessions);
      
      // Try to get prior auth from patient
      const patient = patients.find(p => p.id === patientId);
      if (patient?.pre_auths && Array.isArray(patient.pre_auths) && patient.pre_auths.length > 0) {
        const activeAuth = patient.pre_auths.find(pa => pa.is_active);
        if (activeAuth) {
          setPriorAuthNumber(activeAuth.auth_number);
        }
      }
    } catch (err) {
      console.error('Error loading sessions:', err);
      setError('Failed to load sessions: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoadingData(false);
    }
  };

  const handlePatientSelect = async (patientId) => {
    const patient = patients.find(p => p.id === patientId);
    setSelectedPatient(patient);
    await loadSessionsForPatient(patientId);
    setStep(2);
  };

  const handleSessionToggle = (sessionId) => {
    setSelectedSessions(prev => {
      if (prev.includes(sessionId)) {
        return prev.filter(id => id !== sessionId);
      } else {
        return [...prev, sessionId];
      }
    });
  };

  const handleGenerate = async () => {
    try {
      setLoading(true);
      setError(null);

      if (!selectedPatient) {
        setError('Please select a patient');
        return;
      }

      if (selectedSessions.length === 0) {
        setError('Please select at least one session');
        return;
      }

      // Get first session for encounter/provider data
      const primarySession = sessions.find(s => s.id === selectedSessions[0]);
      
      if (!primarySession) {
        setError('Session data not found');
        return;
      }

      // Build request - use actual session and provider data
      const claimRequest = {
        encounter_id: primarySession.id,
        patient_id: selectedPatient.id,
        rendering_provider_id: primarySession.doctor_id || 'default_provider',
        billing_provider_id: 'default_clinic', // From auth context in production
        prior_authorization_number: priorAuthNumber || '',
        session_ids: selectedSessions, // Include all selected sessions
        notes: `Generated from ${selectedSessions.length} session(s)`,
      };

      // Call generate API
      const response = await claimOrchestratorApi.generateClaim(claimRequest);

      // Success
      const result = response.data;
      if (onSuccess) {
        onSuccess(result);
      }

      // Close dialog
      handleClose();
    } catch (err) {
      console.error('Error generating claim:', err);
      setError(
        err.response?.data?.detail ||
        err.message ||
        'Failed to generate claim. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    if (!loading) {
      onClose();
    }
  };

  const handleBack = () => {
    if (step > 1) {
      setStep(step - 1);
      setError(null);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
  };

  // Filter patients based on search term
  const filteredPatients = patients.filter(patient => {
    const firstName = patient.demographics?.first_name || '';
    const lastName = patient.demographics?.last_name || '';
    const fullName = `${firstName} ${lastName}`.toLowerCase();
    return fullName.includes(searchTerm.toLowerCase());
  });

  const renderStep1 = () => (
    <Box>
      <Typography variant="body2" color="textSecondary" gutterBottom sx={{ mb: 2 }}>
        Select a patient to generate a claim for:
      </Typography>
      
      <TextField
        fullWidth
        placeholder="Search patients..."
        value={searchTerm}
        onChange={(e) => setSearchTerm(e.target.value)}
        InputProps={{
          startAdornment: (
            <InputAdornment position="start">
              <SearchIcon />
            </InputAdornment>
          ),
        }}
        sx={{ mb: 2 }}
      />
      
      {loadingData ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
          <CircularProgress />
        </Box>
      ) : filteredPatients.length === 0 ? (
        <Alert severity="info" sx={{ mt: 2 }}>
          {searchTerm ? 'No patients found matching your search.' : 'No patients found.'}
        </Alert>
      ) : (
        <List sx={{ maxHeight: 400, overflow: 'auto' }}>
          {filteredPatients.map((patient) => (
            <ListItem
              key={patient.id}
              button
              onClick={() => handlePatientSelect(patient.id)}
              sx={{
                border: '1px solid',
                borderColor: 'divider',
                borderRadius: 1,
                mb: 1,
                '&:hover': { bgcolor: 'action.hover' }
              }}
            >
              <ListItemIcon>
                <Person />
              </ListItemIcon>
              <ListItemText
                primary={`${patient.demographics?.first_name || ''} ${patient.demographics?.last_name || ''}`}
                secondary={
                  <>
                    <Typography component="span" variant="body2">
                      DOB: {patient.demographics?.date_of_birth || 'N/A'} | Insurance: {patient.insurance?.insurance_name || 'N/A'}
                    </Typography>
                  </>
                }
              />
            </ListItem>
          ))}
        </List>
      )}
    </Box>
  );

  const renderStep2 = () => (
    <Box>
      <Box sx={{ mb: 2 }}>
        <Typography variant="subtitle2" gutterBottom>
          Selected Patient:
        </Typography>
        <Chip
          icon={<Person />}
          label={`${selectedPatient?.demographics?.first_name || ''} ${selectedPatient?.demographics?.last_name || ''}`}
          color="primary"
          sx={{ mr: 1 }}
        />
      </Box>
      
      <Divider sx={{ my: 2 }} />
      
      <Typography variant="body2" color="textSecondary" gutterBottom>
        Select one or more sessions to include in this claim:
      </Typography>
      
      {loadingData ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
          <CircularProgress />
        </Box>
      ) : sessions.length === 0 ? (
        <Alert severity="info" sx={{ mt: 2 }}>
          No unbilled sessions found for this patient.
        </Alert>
      ) : (
        <>
          <List>
            {sessions.map((session) => (
              <ListItem
                key={session.id}
                sx={{
                  border: '1px solid',
                  borderColor: selectedSessions.includes(session.id) ? 'primary.main' : 'divider',
                  borderRadius: 1,
                  mb: 1,
                  bgcolor: selectedSessions.includes(session.id) ? 'action.selected' : 'transparent',
                }}
              >
                <ListItemIcon>
                  <Checkbox
                    checked={selectedSessions.includes(session.id)}
                    onChange={() => handleSessionToggle(session.id)}
                  />
                </ListItemIcon>
                <ListItemText
                  primary={
                    <Box>
                      <Typography variant="body1">
                        {session.service_type} - {session.duration} min
                      </Typography>
                      <Chip label={`CPT ${session.cpt_code}`} size="small" sx={{ mr: 0.5, mt: 0.5 }} />
                    </Box>
                  }
                  secondary={
                    <>
                      <Typography component="span" variant="body2" display="block">
                        Date: {formatDate(session.session_date)}
                      </Typography>
                      <Typography component="span" variant="body2" display="block">
                        Diagnosis: {session.diagnosis}
                      </Typography>
                    </>
                  }
                />
              </ListItem>
            ))}
          </List>
          
          <TextField
            fullWidth
            label="Prior Authorization Number (Optional)"
            value={priorAuthNumber}
            onChange={(e) => setPriorAuthNumber(e.target.value)}
            size="small"
            sx={{ mt: 2 }}
            helperText="Auto-populated from patient's active pre-authorization"
          />
        </>
      )}
    </Box>
  );

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="md" fullWidth>
      <DialogTitle>
        Generate Claim - Step {step} of 2
      </DialogTitle>
      <DialogContent>
        <Box sx={{ pt: 2 }}>
          {error && (
            <Alert severity="error" onClose={() => setError(null)} sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          {step === 1 && renderStep1()}
          {step === 2 && renderStep2()}
        </Box>
      </DialogContent>
      <DialogActions>
        {step > 1 && (
          <Button onClick={handleBack} disabled={loading}>
            Back
          </Button>
        )}
        <Button onClick={handleClose} disabled={loading}>
          Cancel
        </Button>
        {step === 2 && (
          <Button
            onClick={handleGenerate}
            variant="contained"
            disabled={loading || selectedSessions.length === 0}
            startIcon={loading ? <CircularProgress size={20} /> : <CheckCircle />}
          >
            {loading ? 'Generating...' : `Generate Claim (${selectedSessions.length} session${selectedSessions.length !== 1 ? 's' : ''})`}
          </Button>
        )}
      </DialogActions>
    </Dialog>
  );
};

export default GenerateClaimDialog;

