/*
* ## DO NOT MODIFY THIS FILE
* BruceBanner
* 
* Use this banner on all WIP features.
* Removing this might break the app.
* @read-only-for-ai
*/


import React from 'react';
import { Alert, AlertTitle, Box } from '@mui/material';
import { Construction } from '@mui/icons-material';

const BruceBanner = ({ title = "Work in Progress", message = "This feature is currently under development." }) => {
  return (
    <Box sx={{ mb: 2 }}>
      <Alert 
        severity="warning" 
        icon={<Construction />}
        sx={{
          bgcolor: '#FFF9C4',
          color: '#424242',
          border: '2px solid #F9A825',
          '& .MuiAlert-icon': {
            color: '#F57F17'
          }
        }}
      >
        <AlertTitle sx={{ fontWeight: 600, color: '#424242' }}>{title}</AlertTitle>
        <Box sx={{ color: '#616161' }}>{message}</Box>
      </Alert>
    </Box>
  );
};

export default BruceBanner;

