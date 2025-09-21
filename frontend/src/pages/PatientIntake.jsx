import React, { useState } from 'react';
import {
  Container,
  Paper,
  Typography,
  Stepper,
  Step,
  StepLabel,
  Box,
  Button,
  Alert,
  Snackbar,
} from '@mui/material';
import { useDispatch, useSelector } from 'react-redux';
import { createPatient } from '../store/slices/patientSlice';
import FormWrapper from '../components/forms/FormWrapper';
import DemographicsForm from '../components/forms/DemographicsForm';
import InsuranceForm from '../components/forms/InsuranceForm';
import PreAuthForm from '../components/forms/PreAuthForm';
import { getBehaviorConfig } from '../components/forms/behaviors';

const steps = ['Demographics', 'Insurance Information', 'Pre-Authorizations'];

const PatientIntake = () => {
  const dispatch = useDispatch();
  const { loading, error } = useSelector((state) => state.patients);
  
  const [activeStep, setActiveStep] = useState(0);
  const [demographics, setDemographics] = useState(null);
  const [insurance, setInsurance] = useState(null);
  const [preAuths, setPreAuths] = useState([]);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });

  const handleNext = () => {
    setActiveStep((prevActiveStep) => prevActiveStep + 1);
  };

  const handleBack = () => {
    setActiveStep((prevActiveStep) => prevActiveStep - 1);
  };

  const handleDemographicsSubmit = (data) => {
    setDemographics(data);
    handleNext();
  };

  const handleInsuranceSubmit = (data) => {
    setInsurance(data);
    handleNext();
  };

  const handlePreAuthSubmit = (data) => {
    setPreAuths(data);
  };

  const handleFinalSubmit = async () => {
    if (!demographics || !insurance) {
      return;
    }

    try {
      await dispatch(createPatient({
        demographics,
        insurance,
        notes: '',
      })).unwrap();
      
      // Show success notification
      setSnackbar({
        open: true,
        message: 'Patient added successfully',
        severity: 'success'
      });

      // Reset form
      setActiveStep(0);
      setDemographics(null);
      setInsurance(null);
      setPreAuths([]);
    } catch (error) {
      console.error('Error creating patient:', error);
      setSnackbar({
        open: true,
        message: 'Failed to create patient',
        severity: 'error'
      });
    }
  };

  const handleCloseSnackbar = () => {
    setSnackbar(prev => ({ ...prev, open: false }));
  };

  const renderStepContent = (step) => {
    switch (step) {
      case 0:
        return (
          <FormWrapper
            initialData={demographics}
            onDataChange={setDemographics}
            onSubmit={handleDemographicsSubmit}
            {...getBehaviorConfig('STEP_BY_STEP')}
          >
            <DemographicsForm />
          </FormWrapper>
        );
      case 1:
        return (
          <FormWrapper
            initialData={insurance}
            onDataChange={setInsurance}
            onSubmit={handleInsuranceSubmit}
            {...getBehaviorConfig('STEP_BY_STEP')}
          >
            <InsuranceForm />
          </FormWrapper>
        );
      case 2:
        return (
          <FormWrapper
            initialData={preAuths}
            onDataChange={setPreAuths}
            onSubmit={handlePreAuthSubmit}
            {...getBehaviorConfig('STEP_BY_STEP')}
          >
            <PreAuthForm />
          </FormWrapper>
        );
      default:
        return null;
    }
  };

  return (
    <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Patient Intake
        </Typography>
        
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <Stepper activeStep={activeStep} sx={{ mb: 4 }}>
          {steps.map((label) => (
            <Step key={label}>
              <StepLabel>{label}</StepLabel>
            </Step>
          ))}
        </Stepper>

        <Box sx={{ mb: 3 }}>
          {renderStepContent(activeStep)}
        </Box>

        <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
          <Button
            disabled={activeStep === 0}
            onClick={handleBack}
            sx={{ mr: 1 }}
          >
            Back
          </Button>
          
          <Box>
            {activeStep === steps.length - 1 ? (
              <Button
                variant="contained"
                onClick={handleFinalSubmit}
                disabled={loading || !demographics || !insurance}
              >
                {loading ? 'Creating...' : 'Create Patient'}
              </Button>
            ) : (
              <Button
                variant="contained"
                onClick={handleNext}
                disabled={
                  (activeStep === 0 && !demographics) ||
                  (activeStep === 1 && !insurance)
                }
              >
                Next
              </Button>
            )}
          </Box>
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
      </Paper>
    </Container>
  );
};

export default PatientIntake;
