import React, { useState } from 'react';
import { Container, Typography, Box, Paper, Button } from '@mui/material';
import FormWrapper from './FormWrapper';
import DemographicsForm from './DemographicsForm';
import { getBehaviorConfig } from './behaviors';

/**
 * Examples showing how to use the new scalable form architecture
 */
const FormExamples = () => {
  const [patientData, setPatientData] = useState({
    first_name: 'John',
    last_name: 'Doe',
    date_of_birth: '1990-01-01',
    gender: 'M',
    phone: '555-1234',
    email: 'john@example.com'
  });

  const handleDataChange = (newData) => {
    setPatientData(newData);
    console.log('Data changed:', newData);
  };

  const handleSubmit = (data) => {
    console.log('Form submitted:', data);
    alert('Form submitted successfully!');
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" gutterBottom>
        Scalable Form Architecture Examples
      </Typography>

      {/* Example 1: Traditional Step-by-Step Form */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          1. Traditional Step-by-Step Form (Patient Intake)
        </Typography>
        <FormWrapper
          initialData={patientData}
          onDataChange={handleDataChange}
          onSubmit={handleSubmit}
          {...getBehaviorConfig('STEP_BY_STEP')}
        >
          <DemographicsForm />
        </FormWrapper>
      </Paper>

      {/* Example 2: Auto-Save Form */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          2. Auto-Save Form (Edit Patient)
        </Typography>
        <FormWrapper
          initialData={patientData}
          onDataChange={handleDataChange}
          onSubmit={handleSubmit}
          {...getBehaviorConfig('AUTO_SAVE')}
        >
          <DemographicsForm />
        </FormWrapper>
      </Paper>

      {/* Example 3: View-Only Form */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          3. View-Only Form (Read-only Display)
        </Typography>
        <FormWrapper
          initialData={patientData}
          {...getBehaviorConfig('VIEW_ONLY')}
        >
          <DemographicsForm />
        </FormWrapper>
      </Paper>

      {/* Example 4: Quick Edit Form */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          4. Quick Edit Form (Inline Editing)
        </Typography>
        <FormWrapper
          initialData={patientData}
          onDataChange={handleDataChange}
          onSubmit={handleSubmit}
          {...getBehaviorConfig('QUICK_EDIT')}
        >
          <DemographicsForm />
        </FormWrapper>
      </Paper>

      {/* Example 5: Custom Configuration */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          5. Custom Configuration
        </Typography>
        <FormWrapper
          initialData={patientData}
          onDataChange={handleDataChange}
          onSubmit={handleSubmit}
          behavior="auto-save"
          config={{
            showSubmitButton: true,
            submitButtonText: 'Save Changes',
            autoSaveDelay: 2000,
            buttonSize: 'large'
          }}
        >
          <DemographicsForm />
        </FormWrapper>
      </Paper>

      {/* Example 6: Multiple Forms in One Page */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          6. Multiple Forms (Bulk Edit)
        </Typography>
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Box sx={{ flex: 1 }}>
            <Typography variant="subtitle2" gutterBottom>Patient 1</Typography>
            <FormWrapper
              initialData={{ ...patientData, first_name: 'John' }}
              onDataChange={(data) => console.log('Patient 1:', data)}
              onSubmit={(data) => console.log('Patient 1 submitted:', data)}
              {...getBehaviorConfig('BULK_EDIT')}
            >
              <DemographicsForm />
            </FormWrapper>
          </Box>
          <Box sx={{ flex: 1 }}>
            <Typography variant="subtitle2" gutterBottom>Patient 2</Typography>
            <FormWrapper
              initialData={{ ...patientData, first_name: 'Jane' }}
              onDataChange={(data) => console.log('Patient 2:', data)}
              onSubmit={(data) => console.log('Patient 2 submitted:', data)}
              {...getBehaviorConfig('BULK_EDIT')}
            >
              <DemographicsForm />
            </FormWrapper>
          </Box>
        </Box>
      </Paper>
    </Container>
  );
};

export default FormExamples;
