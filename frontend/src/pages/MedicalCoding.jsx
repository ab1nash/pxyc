import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Grid,
  Card,
  CardContent,
  Chip,
  Alert,
  Snackbar,
  Divider,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Tabs,
  Tab,
  Accordion,
  AccordionSummary,
  AccordionDetails,
} from '@mui/material';
import {
  Add,
  Edit,
  Save,
  Cancel,
  CheckCircle,
  Warning,
  Info,
  ExpandMore,
  Code,
  Psychology,
  MedicalServices,
} from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { fetchPatients } from '../store/slices/patientSlice';
import { fetchUsers } from '../store/slices/userSlice';
import { clinicalDocumentationApi } from '../services/api';

const MedicalCoding = () => {
  const dispatch = useDispatch();
  const { patients } = useSelector((state) => state.patients);
  const { users } = useSelector((state) => state.users);

  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedSession, setSelectedSession] = useState(null);
  const [documentationDialog, setDocumentationDialog] = useState(false);
  const [tabValue, setTabValue] = useState(0);

  // Form states
  const [formData, setFormData] = useState({
    assessment: '',
    diagnosis: '',
    treatment_plan: '',
    notes: '',
    dsm_codes: [],
    icd_codes: [],
    cpt_codes: [],
    modifiers: [],
  });

  const [suggestedCptCodes, setSuggestedCptCodes] = useState([]);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });

  // Load initial data
  useEffect(() => {
    loadSessions();
    dispatch(fetchPatients());
    dispatch(fetchUsers());
  }, [dispatch]);

  const loadSessions = async () => {
    try {
      setLoading(true);
      const response = await clinicalDocumentationApi.getSessions();
      setSessions(response.data || []);
    } catch (err) {
      setError('Failed to load sessions');
      console.error('Error loading sessions:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSessionSelect = async (session) => {
    try {
      setLoading(true);
      const response = await clinicalDocumentationApi.getDocumentation(session.id);
      setSelectedSession(response.data);
      setFormData({
        assessment: response.data.assessment || '',
        diagnosis: response.data.diagnosis || '',
        treatment_plan: response.data.treatment_plan || '',
        notes: response.data.notes || '',
        dsm_codes: response.data.dsm_codes || [],
        icd_codes: response.data.icd_codes || [],
        cpt_codes: response.data.cpt_codes || [],
        modifiers: response.data.modifiers || [],
      });
      setSuggestedCptCodes(response.data.suggested_cpt_codes || []);
      setDocumentationDialog(true);
    } catch (err) {
      setError('Failed to load session documentation');
      console.error('Error loading documentation:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleFormChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleAddDsmCode = () => {
    setFormData(prev => ({
      ...prev,
      dsm_codes: [...prev.dsm_codes, { code: '', description: '' }]
    }));
  };

  const handleUpdateDsmCode = (index, field, value) => {
    setFormData(prev => ({
      ...prev,
      dsm_codes: prev.dsm_codes.map((item, i) =>
        i === index ? { ...item, [field]: value } : item
      )
    }));
  };

  const handleRemoveDsmCode = (index) => {
    setFormData(prev => ({
      ...prev,
      dsm_codes: prev.dsm_codes.filter((_, i) => i !== index)
    }));
  };

  const handleAddIcdCode = () => {
    setFormData(prev => ({
      ...prev,
      icd_codes: [...prev.icd_codes, { code: '', description: '' }]
    }));
  };

  const handleUpdateIcdCode = (index, field, value) => {
    setFormData(prev => ({
      ...prev,
      icd_codes: prev.icd_codes.map((item, i) =>
        i === index ? { ...item, [field]: value } : item
      )
    }));
  };

  const handleRemoveIcdCode = (index) => {
    setFormData(prev => ({
      ...prev,
      icd_codes: prev.icd_codes.filter((_, i) => i !== index)
    }));
  };

  const handleSelectCptCode = (cptCode) => {
    setFormData(prev => ({
      ...prev,
      cpt_codes: [cptCode.code],
      modifiers: cptCode.modifiers || []
    }));
  };

  const handleSubmit = async () => {
    try {
      setLoading(true);

      if (selectedSession) {
        await clinicalDocumentationApi.updateDocumentation(selectedSession.id, formData);
        setSnackbar({ open: true, message: 'Clinical documentation updated successfully', severity: 'success' });
      } else {
        // This shouldn't happen in this context, but handle it gracefully
        setError('No session selected');
        return;
      }

      setDocumentationDialog(false);
      loadSessions();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save clinical documentation');
      console.error('Error saving documentation:', err);
    } finally {
      setLoading(false);
    }
  };

  const getSessionStatus = (session) => {
    if (session.is_ready_for_claim) {
      return { status: 'Ready for Claim', color: 'success', icon: <CheckCircle /> };
    } else if (session.is_coded) {
      return { status: 'Coded', color: 'info', icon: <Code /> };
    } else {
      return { status: 'Needs Documentation', color: 'warning', icon: <Warning /> };
    }
  };

  const TabPanel = ({ children, value, index, ...other }) => (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`documentation-tabpanel-${index}`}
      aria-labelledby={`documentation-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          <Psychology sx={{ mr: 1, verticalAlign: 'middle' }} />
          Medical Coding
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        <Grid container spacing={3}>
          {sessions.map((session) => {
            const status = getSessionStatus(session);
            return (
              <Grid item xs={12} md={6} lg={4} key={session.id}>
                <Card
                  sx={{
                    height: '100%',
                    cursor: 'pointer',
                    '&:hover': { boxShadow: 4 }
                  }}
                  onClick={() => handleSessionSelect(session)}
                >
                  <CardContent>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
                      <Typography variant="h6" component="div">
                        {session.patient_name}
                      </Typography>
                      <Chip
                        icon={status.icon}
                        label={status.status}
                        color={status.color}
                        size="small"
                      />
                    </Box>

                    <Typography variant="body2" color="textSecondary" gutterBottom>
                      {new Date(`${session.session_date}T${session.session_time}`).toLocaleString()}
                    </Typography>

                    <Typography variant="body2" color="textSecondary" gutterBottom>
                      {session.service_type.replace('_', ' ').toUpperCase()} • {session.duration} minutes
                    </Typography>

                    {session.is_telehealth && (
                      <Chip label="Telehealth" size="small" color="secondary" sx={{ mt: 1 }} />
                    )}

                    {session.cpt_codes && session.cpt_codes.length > 0 && (
                      <Box sx={{ mt: 1 }}>
                        <Typography variant="body2" color="textSecondary">
                          CPT: {session.cpt_codes.join(', ')}
                        </Typography>
                      </Box>
                    )}
                  </CardContent>
                </Card>
              </Grid>
            );
          })}
        </Grid>

        {/* Clinical Documentation Dialog */}
        <Dialog
          open={documentationDialog}
          onClose={() => setDocumentationDialog(false)}
          maxWidth="lg"
          fullWidth
        >
          <DialogTitle>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              Clinical Documentation
              {selectedSession && (
                <Typography variant="subtitle1" color="textSecondary">
                  {selectedSession.patient_name} • {new Date(`${selectedSession.session_date}T${selectedSession.session_time}`).toLocaleString()}
                </Typography>
              )}
            </Box>
          </DialogTitle>
          <DialogContent>
            <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
              <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
                <Tab label="Assessment & Diagnosis" />
                <Tab label="Treatment Plan" />
                <Tab label="Medical Codes" />
                <Tab label="Notes" />
              </Tabs>
            </Box>

            <TabPanel value={tabValue} index={0}>
              <Grid container spacing={2}>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Assessment"
                    multiline
                    rows={4}
                    value={formData.assessment}
                    onChange={(e) => handleFormChange('assessment', e.target.value)}
                    required
                    data-testid="assessment"
                    helperText="Describe the patient's current condition, symptoms, and clinical observations"
                  />
                </Grid>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Diagnosis"
                    multiline
                    rows={3}
                    value={formData.diagnosis}
                    onChange={(e) => handleFormChange('diagnosis', e.target.value)}
                    required
                    data-testid="diagnosis"
                    helperText="Primary and secondary diagnoses with ICD-10 codes if known"
                  />
                </Grid>
              </Grid>
            </TabPanel>

            <TabPanel value={tabValue} index={1}>
              <Grid container spacing={2}>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Treatment Plan"
                    multiline
                    rows={6}
                    value={formData.treatment_plan}
                    onChange={(e) => handleFormChange('treatment_plan', e.target.value)}
                    required
                    data-testid="treatment-plan"
                    helperText="Describe the treatment approach, goals, and next steps"
                  />
                </Grid>
              </Grid>
            </TabPanel>

            <TabPanel value={tabValue} index={2}>
              <Grid container spacing={3}>
                {/* DSM Codes */}
                <Grid item xs={12} md={6}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                    <Typography variant="h6">DSM Codes</Typography>
                    <Button
                      startIcon={<Add />}
                      onClick={handleAddDsmCode}
                      size="small"
                      data-testid="add-dsm-code-btn"
                    >
                      Add DSM Code
                    </Button>
                  </Box>
                  {formData.dsm_codes.map((dsmCode, index) => (
                    <Card key={index} sx={{ mb: 2 }}>
                      <CardContent>
                        <Grid container spacing={2}>
                          <Grid item xs={6}>
                            <TextField
                              fullWidth
                              label="DSM Code"
                              value={dsmCode.code}
                              onChange={(e) => handleUpdateDsmCode(index, 'code', e.target.value)}
                              size="small"
                              data-testid={`dsm-code-${index}`}
                            />
                          </Grid>
                          <Grid item xs={6}>
                            <TextField
                              fullWidth
                              label="Description"
                              value={dsmCode.description}
                              onChange={(e) => handleUpdateDsmCode(index, 'description', e.target.value)}
                              size="small"
                              data-testid={`dsm-description-${index}`}
                            />
                          </Grid>
                          <Grid item xs={12}>
                            <Button
                              onClick={() => handleRemoveDsmCode(index)}
                              color="error"
                              size="small"
                              startIcon={<Cancel />}
                            >
                              Remove
                            </Button>
                          </Grid>
                        </Grid>
                      </CardContent>
                    </Card>
                  ))}
                </Grid>

                {/* ICD Codes */}
                <Grid item xs={12} md={6}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                    <Typography variant="h6">ICD Codes</Typography>
                    <Button
                      startIcon={<Add />}
                      onClick={handleAddIcdCode}
                      size="small"
                      data-testid="add-icd-code-btn"
                    >
                      Add ICD Code
                    </Button>
                  </Box>
                  {formData.icd_codes.map((icdCode, index) => (
                    <Card key={index} sx={{ mb: 2 }}>
                      <CardContent>
                        <Grid container spacing={2}>
                          <Grid item xs={6}>
                            <TextField
                              fullWidth
                              label="ICD Code"
                              value={icdCode.code}
                              onChange={(e) => handleUpdateIcdCode(index, 'code', e.target.value)}
                              size="small"
                              data-testid={`icd-code-${index}`}
                            />
                          </Grid>
                          <Grid item xs={6}>
                            <TextField
                              fullWidth
                              label="Description"
                              value={icdCode.description}
                              onChange={(e) => handleUpdateIcdCode(index, 'description', e.target.value)}
                              size="small"
                              data-testid={`icd-description-${index}`}
                            />
                          </Grid>
                          <Grid item xs={12}>
                            <Button
                              onClick={() => handleRemoveIcdCode(index)}
                              color="error"
                              size="small"
                              startIcon={<Cancel />}
                            >
                              Remove
                            </Button>
                          </Grid>
                        </Grid>
                      </CardContent>
                    </Card>
                  ))}
                </Grid>

                {/* CPT Code Suggestions */}
                <Grid item xs={12}>
                  <Typography variant="h6" gutterBottom>
                    Suggested CPT Codes
                  </Typography>
                  {suggestedCptCodes.length > 0 ? (
                    <Grid container spacing={2}>
                      {suggestedCptCodes.map((suggestion, index) => (
                        <Grid item xs={12} md={6} key={index}>
                          <Card
                            sx={{
                              cursor: 'pointer',
                              '&:hover': { boxShadow: 2 },
                              border: formData.cpt_codes.includes(suggestion.code) ? '2px solid #1976d2' : '1px solid #e0e0e0'
                            }}
                            onClick={() => handleSelectCptCode(suggestion)}
                            data-testid={`suggested-cpt-${suggestion.code}`}
                          >
                            <CardContent>
                              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
                                <Typography variant="h6">{suggestion.code}</Typography>
                                <Chip
                                  label={suggestion.confidence}
                                  color={suggestion.confidence === 'high' ? 'success' : 'default'}
                                  size="small"
                                />
                              </Box>
                              <Typography variant="body2" color="textSecondary" gutterBottom>
                                {suggestion.description}
                              </Typography>
                              <Typography variant="body2" color="textSecondary">
                                Duration: {suggestion.duration_range}
                              </Typography>
                              {suggestion.modifiers && suggestion.modifiers.length > 0 && (
                                <Box sx={{ mt: 1 }}>
                                  <Typography variant="body2" color="textSecondary">
                                    Modifiers: {suggestion.modifiers.join(', ')}
                                  </Typography>
                                </Box>
                              )}
                            </CardContent>
                          </Card>
                        </Grid>
                      ))}
                    </Grid>
                  ) : (
                    <Alert severity="info">
                      No CPT code suggestions available. Please check session details.
                    </Alert>
                  )}
                </Grid>
              </Grid>
            </TabPanel>

            <TabPanel value={tabValue} index={3}>
              <Grid container spacing={2}>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Session Notes"
                    multiline
                    rows={6}
                    value={formData.notes}
                    onChange={(e) => handleFormChange('notes', e.target.value)}
                    data-testid="session-notes"
                    helperText="Additional notes about the session"
                  />
                </Grid>
              </Grid>
            </TabPanel>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setDocumentationDialog(false)}>
              Cancel
            </Button>
            <Button
              onClick={handleSubmit}
              variant="contained"
              disabled={loading}
              data-testid="save-clinical-docs-btn"
            >
              Save Documentation
            </Button>
          </DialogActions>
        </Dialog>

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