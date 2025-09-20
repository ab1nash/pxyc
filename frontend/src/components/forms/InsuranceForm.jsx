import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';

const InsuranceForm = ({ onSubmit, initialData }) => {
  const [formData, setFormData] = useState(initialData || {
    insurance_name: '',
    policy_number: '',
    group_number: '',
    subscriber_id: '',
    relationship_to_subscriber: 'self',
    effective_date: '',
    expiration_date: '',
  });

  const handleChange = (field) => (event) => {
    setFormData({
      ...formData,
      [field]: event.target.value,
    });
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    onSubmit(formData);
  };

  return (
    <Box component="form" onSubmit={handleSubmit} sx={{ mt: 2 }}>
      <Grid container spacing={2}>
        <Grid item xs={12}>
          <TextField
            required
            fullWidth
            label="Insurance Company Name"
            value={formData.insurance_name}
            onChange={handleChange('insurance_name')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            required
            fullWidth
            label="Policy Number"
            value={formData.policy_number}
            onChange={handleChange('policy_number')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Group Number"
            value={formData.group_number}
            onChange={handleChange('group_number')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            required
            fullWidth
            label="Subscriber ID"
            value={formData.subscriber_id}
            onChange={handleChange('subscriber_id')}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth required>
            <InputLabel>Relationship to Subscriber</InputLabel>
            <Select
              value={formData.relationship_to_subscriber}
              onChange={handleChange('relationship_to_subscriber')}
              label="Relationship to Subscriber"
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
            value={formData.effective_date}
            onChange={handleChange('effective_date')}
            InputLabelProps={{ shrink: true }}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Expiration Date"
            type="date"
            value={formData.expiration_date}
            onChange={handleChange('expiration_date')}
            InputLabelProps={{ shrink: true }}
          />
        </Grid>
      </Grid>
      <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end' }}>
        <Button type="submit" variant="contained">
          Continue
        </Button>
      </Box>
    </Box>
  );
};

export default InsuranceForm;
