import React from 'react';
import { Box, Grid, TextField } from '@mui/material';

const TreatmentTab = ({ formData, onFormChange }) => {
  return (
    <div role="tabpanel" id="documentation-tabpanel-1" aria-labelledby="documentation-tab-1">
      <Box sx={{ p: 3 }}>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Treatment Plan"
              multiline
              rows={6}
              value={formData.treatment_plan}
              onChange={(e) => onFormChange('treatment_plan', e.target.value)}
              required
              data-testid="treatment-plan"
              helperText="Describe the treatment approach, goals, and next steps"
            />
          </Grid>
        </Grid>
      </Box>
    </div>
  );
};

export default React.memo(TreatmentTab);
