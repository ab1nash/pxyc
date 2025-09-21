import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Button,
  Alert,
  Snackbar,
  CircularProgress,
} from '@mui/material';
import { useDispatch, useSelector } from 'react-redux';
import { useParams, useNavigate } from 'react-router-dom';
import { fetchPatient, updatePatient, clearCurrentPatient } from '../store/slices/patientSlice';
import FormWrapper from '../components/forms/FormWrapper';
import DemographicsForm from '../components/forms/DemographicsForm';
import InsuranceForm from '../components/forms/InsuranceForm';
import PreAuthForm from '../components/forms/PreAuthForm';
import { getBehaviorConfig } from '../components/forms/behaviors';

const steps = ['Demographics', 'Insurance Information', 'Pre-Authorizations'];

const EditPatient = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { patientId } = useParams();
  const { currentPatient, loading, error } = useSelector((state) => state.patients);
  
  const [activeStep, setActiveStep] = useState(0);
  const [demographics, setDemographics] = useState(null);
  const [insurance, setInsurance] = useState(null);
  const [preAuths, setPreAuths] = useState([]);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });
  const [isDataLoaded, setIsDataLoaded] = useState(false);

  // Load patient data when component mounts
  useEffect(() => {
    if (patientId) {
      dispatch(fetchPatient(patientId));
    }
    
    // Cleanup function to clear current patient when component unmounts
    return () => {
      dispatch(clearCurrentPatient());
    };
  }, [dispatch, patientId]);

  // Initialize form data when patient data is loaded
  useEffect(() => {
    if (currentPatient && !isDataLoaded) {
      console.log('Loading patient data for edit:', currentPatient);
      console.log('Pre-auths from API:', currentPatient.pre_auths);
      setDemographics(currentPatient.demographics || {});
      setInsurance(currentPatient.insurance || {});
      setPreAuths(currentPatient.pre_auths || []);
      setIsDataLoaded(true);
    }
  }, [currentPatient, isDataLoaded]);

  const handleStepClick = (step) => {
    setActiveStep(step);
  };

  const handleDemographicsSubmit = (data) => {
    setDemographics(data);
  };

  const handleInsuranceSubmit = (data) => {
    setInsurance(data);
  };

  const handlePreAuthSubmit = (data) => {
    setPreAuths(data);
  };

  const handleFinalSubmit = async () => {
    try {
      await dispatch(updatePatient({
        patientId,
        patientData: {
          demographics,
          insurance,
          notes: currentPatient?.notes || '',
        }
      })).unwrap();
      
      // Show success notification
      setSnackbar({
        open: true,
        message: 'Patient updated successfully',
        severity: 'success'
      });

      // Navigate back to dashboard after a short delay
      setTimeout(() => {
        navigate('/');
      }, 1500);
    } catch (error) {
      console.error('Error updating patient:', error);
      setSnackbar({
        open: true,
        message: 'Failed to update patient',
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
            initialData={demographics || {}}
            onDataChange={setDemographics}
            onSubmit={handleDemographicsSubmit}
            {...getBehaviorConfig('AUTO_SAVE')}
          >
            <DemographicsForm />
          </FormWrapper>
        );
      case 1:
        return (
          <FormWrapper
            initialData={insurance || {}}
            onDataChange={setInsurance}
            onSubmit={handleInsuranceSubmit}
            {...getBehaviorConfig('AUTO_SAVE')}
          >
            <InsuranceForm />
          </FormWrapper>
        );
      case 2:
        return (
          <FormWrapper
            initialData={preAuths || []}
            onDataChange={setPreAuths}
            onSubmit={handlePreAuthSubmit}
            {...getBehaviorConfig('AUTO_SAVE')}
          >
            <PreAuthForm />
          </FormWrapper>
        );
      default:
        return null;
    }
  };

  // Show loading spinner while fetching patient data
  if (loading && !isDataLoaded) {
    return (
      <Container maxWidth="md" sx={{ mt: 4, mb: 4, display: 'flex', justifyContent: 'center' }}>
        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2 }}>
          <CircularProgress />
          <Typography>Loading patient data...</Typography>
        </Box>
      </Container>
    );
  }

  // Show error if patient not found
  if (error && !currentPatient) {
    return (
      <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
        <Paper sx={{ p: 3 }}>
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
          <Button variant="contained" onClick={() => navigate('/')}>
            Back to Dashboard
          </Button>
        </Paper>
      </Container>
    );
  }

  return (
    <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Edit Patient
        </Typography>
        
        {currentPatient && (
          <Typography variant="h6" color="text.secondary" gutterBottom>
            {currentPatient.demographics?.first_name} {currentPatient.demographics?.last_name}
          </Typography>
        )}
        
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

        <Box sx={{ display: 'flex', justifyContent: 'flex-end', mt: 3 }}>
          <Button
            variant="contained"
            onClick={handleFinalSubmit}
            disabled={loading || !demographics || !insurance}
            size="large"
          >
            {loading ? 'Updating...' : 'Update Patient'}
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
      </Paper>
    </Container>
  );
};

export default EditPatient;
