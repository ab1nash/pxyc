import React, { useState, useEffect } from 'react';
import {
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
  Typography,
  IconButton,
  Alert,
  Chip,
  Divider,
} from '@mui/material';
import {
  Add,
  Edit,
  Delete,
  Warning,
  CheckCircle,
  Info,
} from '@mui/icons-material';
import { patientApi, enumsApi } from '../services/api';

const PreAuthManagement = ({ patientId, onPreAuthUpdate }) => {
  const [preAuths, setPreAuths] = useState([]);
  const [serviceTypes, setServiceTypes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editingPreAuth, setEditingPreAuth] = useState(null);
  const [formData, setFormData] = useState({
    auth_number: '',
    service_type: '',
    approved_sessions: 8,
    start_date: '',
    end_date: '',
    payer_name: '',
    notes: '',
  });

  useEffect(() => {
    if (patientId) {
      loadPreAuths();
    }
    loadServiceTypes();
  }, [patientId]);

  const loadServiceTypes = async () => {
    try {
      const response = await enumsApi.getServiceTypes();
      setServiceTypes(response.data.service_types || []);
    } catch (err) {
      console.error('Error loading service types:', err);
    }
  };

  const loadPreAuths = async () => {
    try {
      setLoading(true);
      const response = await patientApi.getPreAuths(patientId);
      // Handle both old APIResponse format and new direct array format
      const preAuthsData = response.data?.data || response.data || response || [];
      setPreAuths(Array.isArray(preAuthsData) ? preAuthsData : []);
    } catch (err) {
      setError('Failed to load pre-authorizations');
      console.error('Error loading pre-auths:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddPreAuth = () => {
    setEditingPreAuth(null);
    setFormData({
      auth_number: '',
      service_type: 'INDIVIDUAL_THERAPY',
      approved_sessions: 8,
      start_date: '',
      end_date: '',
      payer_name: '',
      notes: '',
    });
    setDialogOpen(true);
  };

  const handleEditPreAuth = (preAuth) => {
    setEditingPreAuth(preAuth);
    setFormData({
      auth_number: preAuth.auth_number,
      service_type: preAuth.service_type,
      approved_sessions: preAuth.approved_sessions,
      start_date: preAuth.start_date,
      end_date: preAuth.end_date,
      payer_name: preAuth.payer_name || '',
      notes: preAuth.notes || '',
    });
    setDialogOpen(true);
  };

  const handleFormChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async () => {
    try {
      setLoading(true);
      
      if (editingPreAuth) {
        // Update existing pre-auth
        await patientApi.updatePreAuth(patientId, editingPreAuth.id, formData);
      } else {
        // Create new pre-auth
        await patientApi.addPreAuth(patientId, formData);
      }
      
      setDialogOpen(false);
      loadPreAuths();
      if (onPreAuthUpdate) {
        onPreAuthUpdate();
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save pre-authorization');
      console.error('Error saving pre-auth:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeletePreAuth = async (preAuthId) => {
    if (window.confirm('Are you sure you want to delete this pre-authorization?')) {
      try {
        await patientApi.deletePreAuth(patientId, preAuthId);
        loadPreAuths();
        if (onPreAuthUpdate) {
          onPreAuthUpdate();
        }
      } catch (err) {
        setError('Failed to delete pre-authorization');
        console.error('Error deleting pre-auth:', err);
      }
    }
  };

  const getServiceTypeLabel = (serviceType) => {
    const type = serviceTypes.find(st => st.value === serviceType);
    return type ? type.label : serviceType;
  };

  const getStatusInfo = (preAuth) => {
    const now = new Date();
    const endDate = new Date(preAuth.end_date);
    const isExpired = endDate < now;
    const remainingSessions = preAuth.approved_sessions - preAuth.used_sessions;
    const isLow = remainingSessions <= 2;
    
    return { isExpired, remainingSessions, isLow };
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">Pre-Authorizations</Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={handleAddPreAuth}
          data-testid="add-pre-auth-btn"
        >
          Add Pre-Auth
        </Button>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {preAuths.length === 0 ? (
        <Card>
          <CardContent>
            <Typography color="textSecondary" align="center">
              No pre-authorizations found. Add one to get started.
            </Typography>
          </CardContent>
        </Card>
      ) : (
        <Grid container spacing={2}>
          {preAuths.map((preAuth) => {
            const { isExpired, remainingSessions, isLow } = getStatusInfo(preAuth);
            
            return (
              <Grid item xs={12} md={6} key={preAuth.id}>
                <Card 
                  sx={{ 
                    border: isExpired ? '2px solid #d32f2f' : isLow ? '2px solid #ff9800' : '1px solid #e0e0e0',
                    '&:hover': { boxShadow: 2 }
                  }}
                >
                  <CardContent>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
                      <Typography variant="h6" component="div">
                        {preAuth.auth_number}
                      </Typography>
                      <Box>
                        <IconButton
                          size="small"
                          onClick={() => handleEditPreAuth(preAuth)}
                          data-testid={`edit-pre-auth-${preAuth.auth_number}`}
                        >
                          <Edit />
                        </IconButton>
                        <IconButton
                          size="small"
                          onClick={() => handleDeletePreAuth(preAuth.id)}
                          color="error"
                        >
                          <Delete />
                        </IconButton>
                      </Box>
                    </Box>
                    
                    <Typography variant="body2" color="textSecondary" gutterBottom>
                      {getServiceTypeLabel(preAuth.service_type)}
                    </Typography>
                    
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                      <Typography variant="body2" sx={{ mr: 1 }}>
                        Sessions: {preAuth.used_sessions} / {preAuth.approved_sessions}
                      </Typography>
                      <Chip
                        label={`${remainingSessions} remaining`}
                        size="small"
                        color={isLow ? 'warning' : 'default'}
                        icon={isLow ? <Warning /> : <CheckCircle />}
                      />
                    </Box>
                    
                    <Typography variant="body2" color="textSecondary" gutterBottom>
                      Valid: {new Date(preAuth.start_date).toLocaleDateString()} - {new Date(preAuth.end_date).toLocaleDateString()}
                    </Typography>
                    
                    {preAuth.payer_name && (
                      <Typography variant="body2" color="textSecondary" gutterBottom>
                        Payer: {preAuth.payer_name}
                      </Typography>
                    )}
                    
                    {preAuth.notes && (
                      <>
                        <Divider sx={{ my: 1 }} />
                        <Typography variant="body2" color="textSecondary">
                          {preAuth.notes}
                        </Typography>
                      </>
                    )}
                    
                    {isExpired && (
                      <Alert severity="error" sx={{ mt: 1 }}>
                        <Warning sx={{ mr: 1 }} />
                        This authorization has expired
                      </Alert>
                    )}
                    
                    {!isExpired && isLow && (
                      <Alert severity="warning" sx={{ mt: 1 }}>
                        <Warning sx={{ mr: 1 }} />
                        Only {remainingSessions} sessions remaining
                      </Alert>
                    )}
                  </CardContent>
                </Card>
              </Grid>
            );
          })}
        </Grid>
      )}

      {/* Pre-Auth Form Dialog */}
      <Dialog
        open={dialogOpen}
        onClose={() => setDialogOpen(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>
          {editingPreAuth ? 'Edit Pre-Authorization' : 'Add Pre-Authorization'}
        </DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Authorization Number"
                  value={formData.auth_number}
                  onChange={(e) => handleFormChange('auth_number', e.target.value)}
                  required
                  data-testid="auth-number"
                />
              </Grid>
              <Grid item xs={12}>
                <FormControl fullWidth>
                  <InputLabel>Service Type</InputLabel>
                  <Select
                    value={formData.service_type}
                    onChange={(e) => handleFormChange('service_type', e.target.value)}
                    data-testid="service-type"
                  >
                    {serviceTypes.map((serviceType) => (
                      <MenuItem key={serviceType.value} value={serviceType.value}>
                        {serviceType.label}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Approved Sessions"
                  type="number"
                  value={formData.approved_sessions}
                  onChange={(e) => handleFormChange('approved_sessions', parseInt(e.target.value))}
                  required
                  data-testid="approved-sessions"
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Used Sessions"
                  type="number"
                  value={editingPreAuth?.used_sessions || 0}
                  disabled
                  helperText="This will be updated automatically"
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Start Date"
                  type="date"
                  value={formData.start_date}
                  onChange={(e) => handleFormChange('start_date', e.target.value)}
                  InputLabelProps={{ shrink: true }}
                  required
                  data-testid="start-date"
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="End Date"
                  type="date"
                  value={formData.end_date}
                  onChange={(e) => handleFormChange('end_date', e.target.value)}
                  InputLabelProps={{ shrink: true }}
                  required
                  data-testid="end-date"
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Payer Name"
                  value={formData.payer_name}
                  onChange={(e) => handleFormChange('payer_name', e.target.value)}
                  data-testid="payer-name"
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Notes"
                  multiline
                  rows={3}
                  value={formData.notes}
                  onChange={(e) => handleFormChange('notes', e.target.value)}
                  data-testid="notes"
                />
              </Grid>
            </Grid>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>
            Cancel
          </Button>
          <Button
            onClick={handleSubmit}
            variant="contained"
            disabled={loading}
            data-testid="save-pre-auth-btn"
          >
            {editingPreAuth ? 'Update' : 'Add'} Pre-Auth
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default PreAuthManagement;
