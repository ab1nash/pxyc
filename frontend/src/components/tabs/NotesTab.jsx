import React from 'react';
import { Box, Grid, TextField } from '@mui/material';

const NotesTab = ({ formData, onFormChange }) => {
  return (
    <Box sx={{ p: 2 }}>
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
  );
};

export default React.memo(NotesTab);
