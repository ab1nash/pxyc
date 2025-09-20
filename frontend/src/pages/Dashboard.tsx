import React, { useEffect } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  CardActions,
  Button,
} from '@mui/material';
import {
  People as PeopleIcon,
  Schedule as ScheduleIcon,
  Receipt as ClaimsIcon,
  Warning as WarningIcon,
} from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { fetchPatients } from '../store/slices/patientSlice';
import { RootState } from '../store/store';

const Dashboard: React.FC = () => {
  const dispatch = useDispatch();
  const { patients, loading } = useSelector((state: RootState) => state.patients);

  useEffect(() => {
    dispatch(fetchPatients('default_clinic'));
  }, [dispatch]);

  // Calculate statistics
  const totalPatients = patients.length;
  const patientsWithExpiringPreAuths = patients.filter(patient => 
    patient.pre_auths.some(pa => {
      const endDate = new Date(pa.end_date);
      const today = new Date();
      const daysUntilExpiry = Math.ceil((endDate.getTime() - today.getTime()) / (1000 * 60 * 60 * 24));
      return pa.is_active && daysUntilExpiry <= 30 && daysUntilExpiry >= 0;
    })
  ).length;

  const stats = [
    {
      title: 'Total Patients',
      value: totalPatients,
      icon: <PeopleIcon sx={{ fontSize: 40 }} />,
      color: '#1976d2',
    },
    {
      title: 'Expiring Pre-Auths',
      value: patientsWithExpiringPreAuths,
      icon: <WarningIcon sx={{ fontSize: 40 }} />,
      color: '#d32f2f',
    },
    {
      title: 'Scheduled Sessions',
      value: 0, // TODO: Implement session counting
      icon: <ScheduleIcon sx={{ fontSize: 40 }} />,
      color: '#388e3c',
    },
    {
      title: 'Pending Claims',
      value: 0, // TODO: Implement claim counting
      icon: <ClaimsIcon sx={{ fontSize: 40 }} />,
      color: '#f57c00',
    },
  ];

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Dashboard
      </Typography>
      
      <Grid container spacing={3}>
        {stats.map((stat, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Box sx={{ color: stat.color, mr: 2 }}>
                    {stat.icon}
                  </Box>
                  <Typography variant="h4" component="div">
                    {stat.value}
                  </Typography>
                </Box>
                <Typography color="text.secondary">
                  {stat.title}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Recent Patients
            </Typography>
            {loading ? (
              <Typography>Loading...</Typography>
            ) : patients.length === 0 ? (
              <Typography color="text.secondary">
                No patients found. Start by adding a new patient.
              </Typography>
            ) : (
              <Box>
                {patients.slice(0, 5).map((patient) => (
                  <Box key={patient.id} sx={{ mb: 2, p: 2, border: '1px solid #e0e0e0', borderRadius: 1 }}>
                    <Typography variant="subtitle1">
                      {patient.demographics.first_name} {patient.demographics.last_name}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      DOB: {patient.demographics.date_of_birth}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Insurance: {patient.insurance.insurance_name}
                    </Typography>
                  </Box>
                ))}
                <Button variant="outlined" fullWidth sx={{ mt: 2 }}>
                  View All Patients
                </Button>
              </Box>
            )}
          </Paper>
        </Grid>

        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Alerts & Notifications
            </Typography>
            {patientsWithExpiringPreAuths > 0 ? (
              <Box>
                <Typography color="error" sx={{ mb: 2 }}>
                  {patientsWithExpiringPreAuths} patient(s) have pre-authorizations expiring within 30 days
                </Typography>
                <Button variant="contained" color="error">
                  Review Pre-Auths
                </Button>
              </Box>
            ) : (
              <Typography color="text.secondary">
                No alerts at this time.
              </Typography>
            )}
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default Dashboard;
