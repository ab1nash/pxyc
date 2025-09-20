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
} from '@mui/material';
import { useDispatch, useSelector } from 'react-redux';
import { createPatient } from '../store/slices/patientSlice';
import DemographicsForm from '../components/forms/DemographicsForm';
import InsuranceForm from '../components/forms/InsuranceForm';
import PreAuthForm from '../components/forms/PreAuthForm';

const steps = ['Demographics', 'Insurance Information', 'Pre-Authorizations'];

const PatientIntake = () => {
  const dispatch = useDispatch();
  const { loading, error } = useSelector((state) => state.patients);
  
  const [activeStep, setActiveStep] = useState(0);
  const [demographics, setDemographics] = useState(null);
  const [insurance, setInsurance] = useState(null);
  const [preAuths, setPreAuths] = useState([]);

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
      
      // Reset form
      setActiveStep(0);
      setDemographics(null);
      setInsurance(null);
      setPreAuths([]);
    } catch (error) {
      console.error('Error creating patient:', error);
    }
  };

  const renderStepContent = (step) => {
    switch (step) {
      case 0:
        return (
          <DemographicsForm
            onSubmit={handleDemographicsSubmit}
            initialData={demographics}
          />
        );
      case 1:
        return (
          <InsuranceForm
            onSubmit={handleInsuranceSubmit}
            initialData={insurance}
          />
        );
      case 2:
        return (
          <PreAuthForm
            onSubmit={handlePreAuthSubmit}
            initialData={preAuths}
          />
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
      </Paper>
    </Container>
  );
};

export default PatientIntake;
