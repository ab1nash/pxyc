import React, { useState, useEffect } from 'react';
import {
  Box,
  TextField,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import BruceBanner from '../BruceBanner';

const InsuranceForm = ({
  formData = {},
  onDataChange,
  behavior = 'default',
  config = {},
  validateOnChange = false,
  ...props
}) => {
  // Initialize form data with defaults
  const defaultData = {
    insurance_name: '',
    policy_number: '',
    group_number: '',
    subscriber_id: '',
    relationship_to_subscriber: 'self',
    effective_date: '',
    expiration_date: '',
  };

  const currentData = { ...defaultData, ...formData };

  const handleChange = (field) => (event) => {
    const value = event.target.value;
    const newData = {
      ...currentData,
      [field]: value,
    };

    // Notify parent of changes
    if (onDataChange) {
      onDataChange(newData);
    }
  };

  return (
    <Box sx={{ mt: 2 }}>
      <BruceBanner
        title="Add documents here"
        message="Upload insurance cards and related documents in this section."
      />
      <Grid container spacing={2}>
        <Grid item xs={12}>
          <TextField
            required
            fullWidth
            label="Insurance Company Name"
            value={currentData.insurance_name}
            onChange={handleChange('insurance_name')}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            required
            fullWidth
            label="Policy Number"
            value={currentData.policy_number}
            onChange={handleChange('policy_number')}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Group Number"
            value={currentData.group_number}
            onChange={handleChange('group_number')}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            required
            fullWidth
            label="Subscriber ID"
            value={currentData.subscriber_id}
            onChange={handleChange('subscriber_id')}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth required>
            <InputLabel>Relationship to Subscriber</InputLabel>
            <Select
              value={currentData.relationship_to_subscriber}
              onChange={handleChange('relationship_to_subscriber')}
              label="Relationship to Subscriber"
              disabled={behavior === 'view-only'}
            >
              <MenuItem value="self">Self</MenuItem>
              <MenuItem value="spouse">Spouse</MenuItem>
              <MenuItem value="child">Child</MenuItem>
              <MenuItem value="other">Other</MenuItem>
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            required
            fullWidth
            label="Effective Date"
            type="date"
            value={currentData.effective_date}
            onChange={handleChange('effective_date')}
            InputLabelProps={{ shrink: true }}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Expiration Date"
            type="date"
            value={currentData.expiration_date}
            onChange={handleChange('expiration_date')}
            InputLabelProps={{ shrink: true }}
            disabled={behavior === 'view-only'}
          />
        </Grid>
      </Grid>
    </Box>
  );
};

export default InsuranceForm;
