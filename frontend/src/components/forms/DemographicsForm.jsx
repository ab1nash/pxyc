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

const DemographicsForm = ({
  formData = {},
  onDataChange,
  behavior = 'default',
  config = {},
  validateOnChange = false,
  ...props
}) => {
  const [errors, setErrors] = useState({});

  // Initialize form data with defaults
  const defaultData = {
    first_name: '',
    last_name: '',
    date_of_birth: '',
    gender: 'M',
    phone: '',
    email: '',
    address: '',
    city: '',
    state: '',
    zip_code: '',
  };

  const currentData = { ...defaultData, ...formData };

  // Validation functions
  const validatePhone = (phone) => {
    if (!phone || phone.trim() === '') return null; // Empty is allowed
    const phoneRegex = /^\+?1?\d{9,15}$/;
    return phoneRegex.test(phone) ? null : 'Phone number must be 10-15 digits, optionally prefixed with +1';
  };

  const validateEmail = (email) => {
    if (!email || email.trim() === '') return null; // Empty is allowed
    const emailRegex = /^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}$/;
    return emailRegex.test(email) ? null : 'Invalid email format';
  };

  const validateZipCode = (zipCode) => {
    if (!zipCode || zipCode.trim() === '') return null; // Empty is allowed
    const zipRegex = /^\d{5}(-\d{4})?$/;
    return zipRegex.test(zipCode) ? null : 'ZIP code must be 5 digits or 5+4 format (12345-6789)';
  };

  const validateState = (state) => {
    const validStates = [
      'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
      'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
      'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
      'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
      'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'
    ];
    return validStates.includes(state?.toUpperCase()) ? null : 'Invalid state code';
  };

  const handleChange = (field) => (event) => {
    const value = event.target.value;
    const newData = {
      ...currentData,
      [field]: value,
    };

    // Clear error when user starts typing
    if (errors[field]) {
      setErrors({
        ...errors,
        [field]: null,
      });
    }

    // Notify parent of changes
    if (onDataChange) {
      onDataChange(newData);
    }

    // Validate on change if enabled
    if (validateOnChange) {
      validateField(field, value);
    }
  };

  const validateField = (field, value) => {
    let error = null;

    switch (field) {
      case 'phone':
        error = validatePhone(value);
        break;
      case 'email':
        error = validateEmail(value);
        break;
      case 'zip_code':
        error = validateZipCode(value);
        break;
      case 'state':
        error = validateState(value);
        break;
      default:
        break;
    }

    if (error) {
      setErrors(prev => ({ ...prev, [field]: error }));
    } else {
      setErrors(prev => ({ ...prev, [field]: null }));
    }
  };

  const validateForm = () => {
    const newErrors = {};

    // Required field validations
    if (!currentData.first_name.trim()) {
      newErrors.first_name = 'First name is required';
    }
    if (!currentData.last_name.trim()) {
      newErrors.last_name = 'Last name is required';
    }
    if (!currentData.date_of_birth) {
      newErrors.date_of_birth = 'Date of birth is required';
    }
    if (!currentData.state) {
      newErrors.state = 'State is required';
    } else {
      const stateError = validateState(currentData.state);
      if (stateError) newErrors.state = stateError;
    }

    // Optional field validations
    const phoneError = validatePhone(currentData.phone);
    if (phoneError) newErrors.phone = phoneError;

    const emailError = validateEmail(currentData.email);
    if (emailError) newErrors.email = emailError;

    const zipError = validateZipCode(currentData.zip_code);
    if (zipError) newErrors.zip_code = zipError;

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  return (
    <Box sx={{ mt: 2 }}>
      <Grid container spacing={2}>
        <Grid item xs={12} sm={6}>
          <TextField
            required
            fullWidth
            label="First Name"
            value={currentData.first_name}
            onChange={handleChange('first_name')}
            error={!!errors.first_name}
            helperText={errors.first_name}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            required
            fullWidth
            label="Last Name"
            value={currentData.last_name}
            onChange={handleChange('last_name')}
            error={!!errors.last_name}
            helperText={errors.last_name}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            required
            fullWidth
            label="Date of Birth"
            type="date"
            value={currentData.date_of_birth}
            onChange={handleChange('date_of_birth')}
            InputLabelProps={{ shrink: true }}
            error={!!errors.date_of_birth}
            helperText={errors.date_of_birth}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth required>
            <InputLabel>Gender</InputLabel>
            <Select
              value={currentData.gender}
              onChange={handleChange('gender')}
              label="Gender"
              disabled={behavior === 'view-only'}
            >
              <MenuItem value="M">Male</MenuItem>
              <MenuItem value="F">Female</MenuItem>
              <MenuItem value="O">Other</MenuItem>
              <MenuItem value="U">Unknown</MenuItem>
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Phone"
            value={currentData.phone}
            onChange={handleChange('phone')}
            error={!!errors.phone}
            helperText={errors.phone}
            placeholder="e.g., 15551234567 or +15551234567"
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Email"
            type="email"
            value={currentData.email}
            onChange={handleChange('email')}
            error={!!errors.email}
            helperText={errors.email}
            placeholder="e.g., john@example.com"
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12}>
          <TextField
            fullWidth
            label="Address"
            value={currentData.address}
            onChange={handleChange('address')}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <TextField
            fullWidth
            label="City"
            value={currentData.city}
            onChange={handleChange('city')}
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <TextField
            required
            fullWidth
            label="State"
            value={currentData.state}
            onChange={handleChange('state')}
            error={!!errors.state}
            helperText={errors.state}
            placeholder="e.g., CA, NY, TX"
            disabled={behavior === 'view-only'}
          />
        </Grid>
        <Grid item xs={12} sm={4}>
          <TextField
            fullWidth
            label="ZIP Code"
            value={currentData.zip_code}
            onChange={handleChange('zip_code')}
            error={!!errors.zip_code}
            helperText={errors.zip_code}
            placeholder="e.g., 12345 or 12345-6789"
            disabled={behavior === 'view-only'}
          />
        </Grid>
      </Grid>
    </Box>
  );
};

export default DemographicsForm;
