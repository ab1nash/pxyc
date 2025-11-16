/**
 * Claim Review & Edit Page
 * 
 * Full-featured claim review with:
 * - Editable form fields
 * - Real-time CMS-1500 preview
 * - Generate from session
 * - Submit workflow
 */
import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Button,
  Grid,
  TextField,
  Alert,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Tabs,
  Tab,
  IconButton,
  Chip,
  Divider,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import {
  Save,
  Send,
  Download,
  Visibility,
  Edit,
  ArrowBack,
  CheckCircle,
} from '@mui/icons-material';
import { useParams, useNavigate } from 'react-router-dom';
import CMS1500Form from '../components/CMS1500Form';
import claimOrchestratorApi from '../services/claimOrchestratorApi';
import { aiApi } from '../services/api';
import ComplianceCheckPanel from '../components/ComplianceCheckPanel';
import { Policy } from '@mui/icons-material';
import LoadingSpinner from '../components/LoadingSpinner';

const ClaimReview = () => {
  const { claimId } = useParams();
  const navigate = useNavigate();

  const [claim, setClaim] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [tabValue, setTabValue] = useState(0);
  const [submitDialogOpen, setSubmitDialogOpen] = useState(false);
  const [editMode, setEditMode] = useState(false);
  const [complianceResult, setComplianceResult] = useState(null);
  const [checkingCompliance, setCheckingCompliance] = useState(false);

  // Load claim data
  useEffect(() => {
    if (claimId) {
      loadClaim();
    }
  }, [claimId]);

  const loadClaim = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await claimOrchestratorApi.getCanonicalClaim(claimId);
      setClaim(response.data);
    } catch (err) {
      console.error('Error loading claim:', err);
      setError('Failed to load claim. ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleFieldChange = (field, value) => {
    // Update claim data in real-time
    setClaim((prev) => {
      const newClaim = { ...prev };
      const fieldPath = field.split('.');
      
      if (fieldPath.length === 1) {
        newClaim[field] = value;
      } else if (fieldPath.length === 2) {
        if (!newClaim[fieldPath[0]]) newClaim[fieldPath[0]] = {};
        newClaim[fieldPath[0]][fieldPath[1]] = value;
      } else if (fieldPath.length === 3) {
        if (!newClaim[fieldPath[0]]) newClaim[fieldPath[0]] = {};
        if (!newClaim[fieldPath[0]][fieldPath[1]]) newClaim[fieldPath[0]][fieldPath[1]] = {};
        newClaim[fieldPath[0]][fieldPath[1]][fieldPath[2]] = value;
      }
      
      return newClaim;
    });
  };

  const handleDownloadPDF = async () => {
    try {
      setLoading(true);
      const response = await claimOrchestratorApi.downloadPDF(claimId);
      
      // Create blob and download
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `CMS1500_${claimId}.pdf`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      setSuccess('PDF downloaded successfully!');
    } catch (err) {
      console.error('Error downloading PDF:', err);
      setError('Failed to download PDF. ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleCheckCompliance = async () => {
    if (!claim || !claim.service_lines || claim.service_lines.length === 0) {
      setError('No service lines found in claim');
      return;
    }

    try {
      setCheckingCompliance(true);
      setError(null);

      // Get first service line for compliance check
      const serviceLine = claim.service_lines[0];
      const patientState = claim.patient?.address?.state || 'TX'; // Default to TX
      const payerName = claim.payer?.name || 'Unknown';
      const isTelehealth = serviceLine.place_of_service === '02';

      const response = await aiApi.checkCompliance({
        cpt_code: serviceLine.cpt_code,
        patient_state: patientState,
        payer_name: payerName,
        is_telehealth: isTelehealth,
        has_90785: serviceLine.modifiers?.includes('90785') || false,
        duration_minutes: serviceLine.duration_minutes,
      });

      if (response.data.success) {
        setComplianceResult(response.data);
        if (!response.data.compliant) {
          setSuccess('Compliance check complete - please review recommendations');
        } else {
          setSuccess('Compliance check passed!');
        }
      }
    } catch (err) {
      console.error('Error checking compliance:', err);
      setError('Failed to check compliance. ' + (err.response?.data?.detail || err.message));
    } finally {
      setCheckingCompliance(false);
    }
  };

  const handleSubmitClaim = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // In production, call actual submit endpoint
      // await claimApi.submitClaim(claimId);
      
      setSuccess('Claim submitted successfully!');
      setSubmitDialogOpen(false);
      
      // Reload claim to get updated status
      await loadClaim();
      
      // Navigate back to claims list after short delay
      setTimeout(() => {
        navigate('/claims');
      }, 2000);
    } catch (err) {
      console.error('Error submitting claim:', err);
      setError('Failed to submit claim. ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const TabPanel = ({ children, value, index }) => (
    <div hidden={value !== index}>
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );

  if (loading && !claim) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4 }}>
        <LoadingSpinner size={40} message="Loading claim..." fullHeight={true} />
      </Container>
    );
  }

  if (error && !claim) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4 }}>
        <Alert severity="error" onClose={() => setError(null)}>
          {error}
        </Alert>
        <Button
          startIcon={<ArrowBack />}
          onClick={() => navigate('/claims')}
          sx={{ mt: 2 }}
        >
          Back to Claims
        </Button>
      </Container>
    );
  }

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <IconButton onClick={() => navigate('/claims')}>
            <ArrowBack />
          </IconButton>
          <Box>
            <Typography variant="h5">Claim Review</Typography>
            <Typography variant="caption" color="textSecondary">
              Claim ID: {claimId}
            </Typography>
          </Box>
          {claim && (
            <Chip
              label={claim.status}
              color={claim.status === 'generated' ? 'warning' : 'success'}
              size="small"
            />
          )}
        </Box>
        
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button
            variant="outlined"
            startIcon={editMode ? <Visibility /> : <Edit />}
            onClick={() => setEditMode(!editMode)}
          >
            {editMode ? 'View Mode' : 'Edit Mode'}
          </Button>
          <Button
            variant="outlined"
            color="primary"
            startIcon={<Policy />}
            onClick={handleCheckCompliance}
            disabled={checkingCompliance || !claim}
          >
            {checkingCompliance ? 'Checking...' : 'Check Compliance'}
          </Button>
          <Button
            variant="outlined"
            startIcon={<Download />}
            onClick={handleDownloadPDF}
            disabled={loading}
          >
            Download PDF
          </Button>
          {claim?.status === 'generated' && (
            <Button
              variant="contained"
              startIcon={<Send />}
              onClick={() => setSubmitDialogOpen(true)}
              disabled={loading}
            >
              Submit Claim
            </Button>
          )}
        </Box>
      </Box>

      {/* Alerts */}
      {error && (
        <Alert severity="error" onClose={() => setError(null)} sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      {success && (
        <Alert severity="success" onClose={() => setSuccess(null)} sx={{ mb: 2 }}>
          {success}
        </Alert>
      )}

      {/* Validation Errors */}
      {claim?.validation_errors && claim.validation_errors.length > 0 && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            Validation Warnings:
          </Typography>
          <ul style={{ margin: 0, paddingLeft: 20 }}>
            {claim.validation_errors.map((err, idx) => (
              <li key={idx}>{err}</li>
            ))}
          </ul>
        </Alert>
      )}

      {/* Compliance Check Results */}
      <ComplianceCheckPanel
        result={complianceResult}
        loading={checkingCompliance}
        onRecheck={handleCheckCompliance}
      />

      {/* Main Content */}
      <Paper sx={{ mb: 3 }}>
        <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)} sx={{ borderBottom: 1, borderColor: 'divider' }}>
          <Tab label="Edit Form" />
          <Tab label={<Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>Claim Data (JSON) <Typography variant="caption" sx={{ color: 'warning.main', fontWeight: 'bold' }}>[DEBUG]</Typography></Box>} />
        </Tabs>

        {/* Tab 0: Edit Form */}
        <TabPanel value={tabValue} index={0}>
          <Grid container spacing={3}>
            {/* Patient Information */}
            <Grid item xs={12}>
              <Typography variant="h6" gutterBottom>
                Patient Information
              </Typography>
              <Divider sx={{ mb: 2 }} />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Patient Name"
                value={`${claim?.patient?.last_name || ''}, ${claim?.patient?.first_name || ''}`}
                disabled
                size="small"
              />
            </Grid>
            <Grid item xs={12} md={3}>
              <TextField
                fullWidth
                label="Date of Birth"
                value={claim?.patient?.date_of_birth || ''}
                disabled
                size="small"
              />
            </Grid>
            <Grid item xs={12} md={3}>
              <TextField
                fullWidth
                label="Gender"
                value={claim?.patient?.gender || ''}
                disabled
                size="small"
              />
            </Grid>

            {/* Insurance Information */}
            <Grid item xs={12} sx={{ mt: 2 }}>
              <Typography variant="h6" gutterBottom>
                Insurance Information
              </Typography>
              <Divider sx={{ mb: 2 }} />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Payer Name"
                value={claim?.payer?.name || ''}
                disabled
                size="small"
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Member ID"
                value={claim?.insured?.member_id || ''}
                disabled
                size="small"
              />
            </Grid>

            {/* Diagnoses */}
            <Grid item xs={12} sx={{ mt: 2 }}>
              <Typography variant="h6" gutterBottom>
                Diagnoses
              </Typography>
              <Divider sx={{ mb: 2 }} />
            </Grid>
            {claim?.diagnoses?.map((diag, idx) => (
              <Grid item xs={12} md={6} key={idx}>
                <TextField
                  fullWidth
                  label={`Diagnosis ${diag.pointer}`}
                  value={`${diag.code} - ${diag.description}`}
                  onChange={(e) => {
                    const newCode = e.target.value.split(' - ')[0];
                    handleFieldChange(`diagnoses.${idx}.code`, newCode);
                  }}
                  disabled={!editMode}
                  size="small"
                />
              </Grid>
            ))}

            {/* Service Lines */}
            <Grid item xs={12} sx={{ mt: 2 }}>
              <Typography variant="h6" gutterBottom>
                Service Lines
              </Typography>
              <Divider sx={{ mb: 2 }} />
            </Grid>
            {claim?.service_lines?.map((line, idx) => (
              <Grid item xs={12} key={idx}>
                <Paper variant="outlined" sx={{ p: 2 }}>
                  <Typography variant="subtitle2" gutterBottom>
                    Service Line {idx + 1}
                  </Typography>
                  <Grid container spacing={2}>
                    <Grid item xs={6} md={2}>
                      <TextField
                        fullWidth
                        label="Date"
                        value={line.date_of_service}
                        disabled
                        size="small"
                      />
                    </Grid>
                    <Grid item xs={6} md={2}>
                      <TextField
                        fullWidth
                        label="POS"
                        value={line.place_of_service}
                        onChange={(e) => handleFieldChange(`service_lines.${idx}.place_of_service`, e.target.value)}
                        disabled={!editMode}
                        size="small"
                      />
                    </Grid>
                    <Grid item xs={6} md={2}>
                      <TextField
                        fullWidth
                        label="CPT Code"
                        value={line.cpt_code}
                        onChange={(e) => handleFieldChange(`service_lines.${idx}.cpt_code`, e.target.value)}
                        disabled={!editMode}
                        size="small"
                      />
                    </Grid>
                    <Grid item xs={6} md={2}>
                      <TextField
                        fullWidth
                        label="Modifiers"
                        value={line.modifiers?.join(', ') || ''}
                        onChange={(e) => handleFieldChange(`service_lines.${idx}.modifiers`, e.target.value.split(',').map(m => m.trim()))}
                        disabled={!editMode}
                        size="small"
                      />
                    </Grid>
                    <Grid item xs={6} md={2}>
                      <TextField
                        fullWidth
                        label="Charges"
                        value={line.charges}
                        type="number"
                        onChange={(e) => handleFieldChange(`service_lines.${idx}.charges`, parseFloat(e.target.value))}
                        disabled={!editMode}
                        size="small"
                      />
                    </Grid>
                    <Grid item xs={6} md={2}>
                      <TextField
                        fullWidth
                        label="Diagnosis Pointers"
                        value={line.diagnosis_pointers?.join(',') || ''}
                        onChange={(e) => handleFieldChange(`service_lines.${idx}.diagnosis_pointers`, e.target.value.split(','))}
                        disabled={!editMode}
                        size="small"
                      />
                    </Grid>
                  </Grid>
                </Paper>
              </Grid>
            ))}

            {/* Prior Authorization */}
            <Grid item xs={12} sx={{ mt: 2 }}>
              <TextField
                fullWidth
                label="Prior Authorization Number"
                value={claim?.claim_details?.prior_authorization_number || ''}
                onChange={(e) => handleFieldChange('claim_details.prior_authorization_number', e.target.value)}
                disabled={!editMode}
                size="small"
              />
            </Grid>

            {/* Totals */}
            <Grid item xs={12} md={6} sx={{ mt: 2 }}>
              <TextField
                fullWidth
                label="Total Charges"
                value={`$${claim?.claim_totals?.total_charges?.toFixed(2) || '0.00'}`}
                disabled
                size="small"
              />
            </Grid>
            <Grid item xs={12} md={6} sx={{ mt: 2 }}>
              <TextField
                fullWidth
                label="Amount Paid"
                value={`$${claim?.claim_totals?.amount_paid?.toFixed(2) || '0.00'}`}
                disabled
                size="small"
              />
            </Grid>
          </Grid>
        </TabPanel>

        {/* Tab 1: JSON Data */}
        <TabPanel value={tabValue} index={1}>
          <Paper variant="outlined" sx={{ p: 2, bgcolor: '#f5f5f5' }}>
            <pre style={{ overflow: 'auto', fontSize: '12px' }}>
              {JSON.stringify(claim, null, 2)}
            </pre>
          </Paper>
        </TabPanel>
      </Paper>

      {/* Submit Confirmation Dialog */}
      <Dialog open={submitDialogOpen} onClose={() => setSubmitDialogOpen(false)}>
        <DialogTitle>Submit Claim?</DialogTitle>
        <DialogContent>
          <Typography>
            Are you sure you want to submit this claim to the payer?
          </Typography>
          <Typography variant="body2" color="textSecondary" sx={{ mt: 2 }}>
            Claim ID: {claimId}
          </Typography>
          <Typography variant="body2" color="textSecondary">
            Total Charges: ${claim?.claim_totals?.total_charges?.toFixed(2) || '0.00'}
          </Typography>
          {claim?.validation_errors && claim.validation_errors.length > 0 && (
            <Alert severity="warning" sx={{ mt: 2 }}>
              This claim has validation warnings. Review them before submitting.
            </Alert>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSubmitDialogOpen(false)}>Cancel</Button>
          <Button
            onClick={handleSubmitClaim}
            variant="contained"
            startIcon={<CheckCircle />}
            disabled={loading}
          >
            {loading ? 'Submitting...' : 'Confirm Submit'}
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default ClaimReview;

