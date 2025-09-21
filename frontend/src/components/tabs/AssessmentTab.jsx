import React from 'react';
import { Box, Grid, TextField } from '@mui/material';

const AssessmentTab = ({ formData, onFormChange }) => {
  return (
    <div role="tabpanel" id="documentation-tabpanel-0" aria-labelledby="documentation-tab-0">
      <Box sx={{ p: 3 }}>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Assessment"
              multiline
              rows={4}
              value={formData.assessment}
              onChange={(e) => onFormChange('assessment', e.target.value)}
              required
              data-testid="assessment"
              helperText="Describe the patient's current condition, symptoms, and clinical observations"
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Diagnosis"
              multiline
              rows={3}
              value={formData.diagnosis}
              onChange={(e) => onFormChange('diagnosis', e.target.value)}
              required
              data-testid="diagnosis"
              helperText="Primary and secondary diagnoses with ICD-10 codes if known"
            />
          </Grid>
        </Grid>
      </Box>
    </div>
  );
};

export default React.memo(AssessmentTab);
