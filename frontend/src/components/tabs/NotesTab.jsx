import React from 'react';
import { Box, Grid, TextField } from '@mui/material';

const NotesTab = ({ formData, onFormChange }) => {
  return (
    <div role="tabpanel" id="documentation-tabpanel-3" aria-labelledby="documentation-tab-3">
      <Box sx={{ p: 3 }}>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Session Notes"
              multiline
              rows={6}
              value={formData.notes}
              onChange={(e) => onFormChange('notes', e.target.value)}
              data-testid="session-notes"
              helperText="Additional notes about the session"
            />
          </Grid>
        </Grid>
      </Box>
    </div>
  );
};

export default React.memo(NotesTab);
