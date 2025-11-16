import React, { useState } from 'react';
import {
  Container,
  Paper,
  Typography,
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

  const handleStepClick = (step) => {
    setActiveStep(step);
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
            submitButtonText="Save Partial"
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
            submitButtonText="Save Partial"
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
            submitButtonText="Save Partial"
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

        <Box sx={{ mb: 4 }}>
          <Box sx={{ display: 'flex', justifyContent: 'center', gap: 2 }}>
            {steps.map((label, index) => (
              <Box
                key={label}
                onClick={() => handleStepClick(index)}
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  cursor: 'pointer',
                  px: 3,
                  py: 2,
                  borderRadius: 2,
                  border: activeStep === index ? '2px solid' : '2px solid transparent',
                  borderColor: activeStep === index ? 'primary.main' : 'transparent',
                  backgroundColor: activeStep === index ? 'primary.50' : 'transparent',
                  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                  position: 'relative',
                  overflow: 'hidden',
                  '&:hover': {
                    backgroundColor: activeStep === index ? 'primary.100' : 'action.hover',
                    transform: 'translateY(-2px)',
                    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
                    borderColor: activeStep === index ? 'primary.main' : 'primary.light',
                  },
                  '&:active': {
                    transform: 'translateY(0px)',
                    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
                  },
                  '&::before': {
                    content: '""',
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    right: 0,
                    bottom: 0,
                    background: 'linear-gradient(45deg, transparent 30%, rgba(255, 255, 255, 0.1) 50%, transparent 70%)',
                    transform: 'translateX(-100%)',
                    transition: 'transform 0.6s',
                  },
                  '&:hover::before': {
                    transform: 'translateX(100%)',
                  }
                }}
              >
                <Typography
                  variant="body1"
                  sx={{
                    fontWeight: activeStep === index ? 600 : 500,
                    color: activeStep === index ? 'primary.main' : 'text.primary',
                    transition: 'all 0.3s ease',
                    position: 'relative',
                    zIndex: 1,
                  }}
                >
                  {label}
                </Typography>
              </Box>
            ))}
          </Box>
        </Box>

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
