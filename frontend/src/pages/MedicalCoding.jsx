import React from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
} from '@mui/material';

const MedicalCoding = () => {
  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Medical Coding
        </Typography>
        <Box sx={{ mt: 2 }}>
          <Typography color="text.secondary">
            Medical coding functionality will be implemented here.
          </Typography>
        </Box>
      </Paper>
    </Container>
  );
};

export default MedicalCoding;
