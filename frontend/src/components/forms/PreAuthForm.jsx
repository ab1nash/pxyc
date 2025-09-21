import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Grid,
  Typography,
  IconButton,
  Paper,
  Snackbar,
  Alert,
} from '@mui/material';
import { Add as AddIcon, Delete as DeleteIcon } from '@mui/icons-material';

const PreAuthForm = ({ onSubmit, initialData }) => {
  const [preAuths, setPreAuths] = useState(initialData || []);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });

  const addPreAuth = () => {
    setPreAuths([...preAuths, {
      auth_number: '',
      service_type: '',
      approved_sessions: 0,
      used_sessions: 0,
      start_date: '',
      end_date: '',
      is_active: true,
    }]);
  };

  const removePreAuth = (index) => {
    setPreAuths(preAuths.filter((_, i) => i !== index));
  };

  const updatePreAuth = (index, field, value) => {
    const updated = [...preAuths];
    updated[index] = { ...updated[index], [field]: value };
    setPreAuths(updated);
  };

  const validatePreAuths = () => {
    if (preAuths.length === 0) {
      return false;
    }

    return preAuths.some(preAuth =>
      preAuth.auth_number.trim() !== '' ||
      preAuth.service_type.trim() !== '' ||
      preAuth.approved_sessions > 0 ||
      preAuth.used_sessions >= 0 ||
      preAuth.start_date !== '' ||
      preAuth.end_date !== ''
    );
  };

  const handleSubmit = (event) => {
    event.preventDefault();

    if (!validatePreAuths()) {
      setSnackbar({
        open: true,
        message: 'Please add at least one pre-authorization with required information',
        severity: 'warning'
      });
      return;
    }

    try {
      onSubmit(preAuths);
      setSnackbar({
        open: true,
        message: 'Pre-auth set successfully',
        severity: 'success'
      });
    } catch (error) {
      setSnackbar({
        open: true,
        message: 'Failed to set pre-auth',
        severity: 'error'
      });
    }
  };

  const handleCloseSnackbar = () => {
    setSnackbar(prev => ({ ...prev, open: false }));
  };

  return (
    <Box component="form" onSubmit={handleSubmit} sx={{ mt: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">Pre-Authorizations</Typography>
        <Button
          startIcon={<AddIcon />}
          onClick={addPreAuth}
          variant="outlined"
        >
          Add Pre-Auth
        </Button>
      </Box>

      {preAuths.map((preAuth, index) => (
        <Paper key={index} sx={{ p: 2, mb: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="subtitle1">Pre-Authorization {index + 1}</Typography>
            <IconButton onClick={() => removePreAuth(index)} color="error">
              <DeleteIcon />
            </IconButton>
          </Box>
          
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Authorization Number"
                value={preAuth.auth_number}
                onChange={(e) => updatePreAuth(index, 'auth_number', e.target.value)}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Treatment"
                value={preAuth.service_type}
                onChange={(e) => updatePreAuth(index, 'service_type', e.target.value)}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Approved Sessions"
                type="number"
                value={preAuth.approved_sessions}
                onChange={(e) => updatePreAuth(index, 'approved_sessions', parseInt(e.target.value) || 0)}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Used Sessions"
                type="number"
                value={preAuth.used_sessions}
                onChange={(e) => updatePreAuth(index, 'used_sessions', parseInt(e.target.value) || 0)}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="Start Date"
                type="date"
                value={preAuth.start_date}
                onChange={(e) => updatePreAuth(index, 'start_date', e.target.value)}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                fullWidth
                label="End Date"
                type="date"
                value={preAuth.end_date}
                onChange={(e) => updatePreAuth(index, 'end_date', e.target.value)}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
          </Grid>
        </Paper>
      ))}

      <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end' }}>
        <Button
          type="submit"
          variant="contained"
          disabled={!validatePreAuths()}
        >
          Set Pre-auth
        </Button>
      </Box>

      <Snackbar
        open={snackbar.open}
        autoHideDuration={4000}
        onClose={handleCloseSnackbar}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert onClose={handleCloseSnackbar} severity={snackbar.severity}>
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default PreAuthForm;
