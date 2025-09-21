import React, { useEffect, useState } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  Button,
  TextField,
  InputAdornment,
  Pagination,
  List,
  ListItem,
  ListItemText,
  ListItemButton,
  Chip,
  Alert,
  AlertTitle,
  Divider,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  IconButton,
} from '@mui/material';
import {
  People as PeopleIcon,
  Schedule as ScheduleIcon,
  Warning as WarningIcon,
  Search as SearchIcon,
  Person as PersonIcon,
  Block as BlockIcon,
  Edit as EditIcon,
  Close as CloseIcon,
} from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { fetchPatients } from '../store/slices/patientSlice';
import { useNavigate } from 'react-router-dom';

const Dashboard = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { patients, loading } = useSelector((state) => state.patients);

  // State for search and pagination
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const patientsPerPage = 5;

  // State for patient details dialog
  const [patientDetails, setPatientDetails] = useState(null);
  const [patientDialog, setPatientDialog] = useState(false);

  useEffect(() => {
    dispatch(fetchPatients('default_clinic'));
  }, [dispatch]);

  // Filter patients based on search term
  const filteredPatients = patients.filter(patient => {
    const fullName = `${patient.demographics.first_name} ${patient.demographics.last_name}`.toLowerCase();
    return fullName.includes(searchTerm.toLowerCase());
  });

  // Calculate pagination
  const totalPages = Math.ceil(filteredPatients.length / patientsPerPage);
  const startIndex = (currentPage - 1) * patientsPerPage;
  const paginatedPatients = filteredPatients.slice(startIndex, startIndex + patientsPerPage);

  // Calculate statistics
  const totalPatients = patients.length;

  // Helper function to calculate days between dates
  const calculateDaysDifference = (endDate, startDate) => {
    const end = new Date(endDate);
    const start = new Date(startDate);
    const timeDiff = end.getTime() - start.getTime();
    return Math.floor(timeDiff / (1000 * 60 * 60 * 24));
  };

  // Get all pre-auths from all patients
  const getAllPreAuths = () => {
    const allPreAuths = [];
    patients.forEach(patient => {
      patient.pre_auths.forEach(pa => {
        allPreAuths.push({
          ...pa,
          patient: patient
        });
      });
    });
    return allPreAuths;
  };

  const allPreAuths = getAllPreAuths();

  // Categorize pre-auths by status
  const categorizePreAuths = () => {
    const today = new Date();
    const expired = [];
    const expiring = [];
    const active = [];

    allPreAuths.forEach(pa => {
      if (!pa.is_active) return; // Skip inactive pre-auths

      const daysUntilExpiry = calculateDaysDifference(pa.end_date, today);

      if (daysUntilExpiry < 0) {
        expired.push(pa);
      } else if (daysUntilExpiry <= 30) {
        expiring.push(pa);
      } else {
        active.push(pa);
      }
    });

    return { expired, expiring, active };
  };

  const { expired: expiredPreAuths, expiring: expiringPreAuths, active: activePreAuths } = categorizePreAuths();

  // Get unique patients with expiring pre-auths (currently unused but kept for future use)
  // const patientsWithExpiringPreAuths = [...new Set(expiringPreAuths.map(pa => pa.patient.id))].map(id =>
  //   patients.find(p => p.id === id)
  // );

  // Get unique patients with expired pre-auths (currently unused but kept for future use)
  // const patientsWithExpiredPreAuths = [...new Set(expiredPreAuths.map(pa => pa.patient.id))].map(id =>
  //   patients.find(p => p.id === id)
  // );

  // Get detailed pre-auth alerts
  const getPreAuthAlerts = () => {
    const alerts = [];
    const today = new Date();

    // Add expired pre-auths
    expiredPreAuths.forEach(pa => {
      const daysUntilExpiry = calculateDaysDifference(pa.end_date, today);
      alerts.push({
        type: 'expired',
        patient: pa.patient,
        preAuth: pa,
        daysOverdue: Math.abs(daysUntilExpiry),
        severity: 'critical'
      });
    });

    // Add expiring pre-auths
    expiringPreAuths.forEach(pa => {
      const daysUntilExpiry = calculateDaysDifference(pa.end_date, today);
      alerts.push({
        type: 'expiring',
        patient: pa.patient,
        preAuth: pa,
        daysUntilExpiry: daysUntilExpiry,
        severity: daysUntilExpiry <= 7 ? 'high' : daysUntilExpiry <= 14 ? 'medium' : 'low'
      });
    });

    return alerts.sort((a, b) => {
      if (a.type === 'expired' && b.type === 'expiring') return -1;
      if (a.type === 'expiring' && b.type === 'expired') return 1;
      return a.daysUntilExpiry || a.daysOverdue - (b.daysUntilExpiry || b.daysOverdue);
    });
  };

  const preAuthAlerts = getPreAuthAlerts();

  const handlePatientClick = (patientId) => {
    const patient = patients.find(p => p.id === patientId);
    if (patient) {
      setPatientDetails(patient);
      setPatientDialog(true);
    }
  };

  const handlePageChange = (event, page) => {
    setCurrentPage(page);
  };

  const handleSearchChange = (event) => {
    setSearchTerm(event.target.value);
    setCurrentPage(1); // Reset to first page when searching
  };

  const stats = [
    {
      title: 'Total Patients',
      value: totalPatients,
      icon: <PeopleIcon sx={{ fontSize: 40 }} />,
      color: '#1976d2',
    },
    {
      title: 'Expiring Pre-Auths',
      value: expiringPreAuths.length,
      icon: <WarningIcon sx={{ fontSize: 40 }} />,
      color: '#d32f2f',
    },
    {
      title: 'Expired Pre-Auths',
      value: expiredPreAuths.length,
      icon: <BlockIcon sx={{ fontSize: 40 }} />,
      color: '#f44336',
    },
    {
      title: 'Active Pre-Auths',
      value: activePreAuths.length,
      icon: <ScheduleIcon sx={{ fontSize: 40 }} />,
      color: '#388e3c',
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
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
              <Typography variant="h6">
                Patients
              </Typography>
              <Button
                variant="contained"
                onClick={() => navigate('/patients')}
                startIcon={<PersonIcon />}
              >
                Add Patient
              </Button>
            </Box>

            <TextField
              fullWidth
              placeholder="Search patients..."
              value={searchTerm}
              onChange={handleSearchChange}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon />
                  </InputAdornment>
                ),
              }}
              sx={{ mb: 2 }}
            />

            {loading ? (
              <Typography>Loading...</Typography>
            ) : filteredPatients.length === 0 ? (
              <Typography color="text.secondary">
                  {searchTerm ? 'No patients found matching your search.' : 'No patients found. Start by adding a new patient.'}
              </Typography>
            ) : (
              <Box>
                    <List sx={{ maxHeight: 400, overflow: 'auto' }}>
                      {paginatedPatients.map((patient) => (
                        <ListItem key={patient.id} disablePadding>
                          <ListItemButton
                            onClick={() => handlePatientClick(patient.id)}
                            sx={{
                              border: '1px solid #e0e0e0',
                              borderRadius: 1,
                              mb: 1,
                              '&:hover': {
                                backgroundColor: '#f5f5f5',
                                borderColor: '#1976d2'
                              }
                            }}
                          >
                            <ListItemText
                              primary={`${patient.demographics.first_name} ${patient.demographics.last_name}`}
                              secondary={
                                <Box>
                                  <Typography variant="body2" color="text.secondary">
                                    DOB: {patient.demographics.date_of_birth}
                                  </Typography>
                                  <Typography variant="body2" color="text.secondary">
                                    Insurance: {patient.insurance.insurance_name}
                                  </Typography>
                                </Box>
                          }
                            />
                          </ListItemButton>
                        </ListItem>
                      ))}
                    </List>

                    {totalPages > 1 && (
                      <Box sx={{ display: 'flex', justifyContent: 'center', mt: 2 }}>
                        <Pagination
                          count={totalPages}
                          page={currentPage}
                          onChange={handlePageChange}
                          color="primary"
                        />
                      </Box>
                    )}
              </Box>
            )}
          </Paper>
        </Grid>

        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Alerts & Notifications
            </Typography>
            {preAuthAlerts.length > 0 ? (
              <Box sx={{ maxHeight: 400, overflow: 'auto' }}>
                {preAuthAlerts.map((alert, index) => (
                  <Alert
                    key={index}
                    severity={alert.type === 'expired' ? 'error' : 'warning'}
                    sx={{ mb: 2 }}
                  >
                    <AlertTitle>
                      {alert.type === 'expired' ? 'Expired Pre-Authorization' : 'Expiring Pre-Authorization'}
                    </AlertTitle>
                    <Box>
                      <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
                        {alert.patient.demographics.first_name} {alert.patient.demographics.last_name}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Auth #: {alert.preAuth.auth_number}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Service: {alert.preAuth.service_type}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Sessions: {alert.preAuth.used_sessions}/{alert.preAuth.approved_sessions}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        End Date: {new Date(alert.preAuth.end_date).toLocaleDateString()}
                      </Typography>
                      <Box sx={{ mt: 1 }}>
                        <Chip
                          label={alert.type === 'expired'
                            ? `Expired ${alert.daysOverdue} day${alert.daysOverdue !== 1 ? 's' : ''} ago`
                            : `Expires in ${alert.daysUntilExpiry} day${alert.daysUntilExpiry !== 1 ? 's' : ''}`
                          }
                          color={alert.type === 'expired' ? 'error' : 'warning'}
                          size="small"
                        />
                      </Box>
                    </Box>
                    <Button
                      size="small"
                      onClick={() => handlePatientClick(alert.patient.id)}
                      sx={{ mt: 1 }}
                    >
                      View Patient
                    </Button>
                  </Alert>
                ))}
              </Box>
            ) : (
              <Typography color="text.secondary">
                No alerts at this time.
              </Typography>
            )}
          </Paper>
        </Grid>
      </Grid>

      {/* Patient Details Dialog */}
      <Dialog
        open={patientDialog}
        onClose={() => setPatientDialog(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            Patient Details
            <Box>
              <IconButton
                onClick={() => navigate(`/patients/${patientDetails.id}/edit`)}
                color="primary"
                sx={{ mr: 1 }}
              >
                <EditIcon />
              </IconButton>
              <IconButton
                onClick={() => setPatientDialog(false)}
                color="inherit"
              >
                <CloseIcon />
              </IconButton>
            </Box>
          </Box>
        </DialogTitle>
        <DialogContent>
          {patientDetails && (
            <Grid container spacing={3} sx={{ mt: 1 }}>
              {/* Demographics Section */}
              <Grid item xs={12}>
                <Typography variant="h6" gutterBottom sx={{ color: 'primary.main' }}>
                  Demographics
                </Typography>
                <Divider sx={{ mb: 2 }} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Full Name
                </Typography>
                <Typography variant="body1">
                  {patientDetails.demographics.first_name} {patientDetails.demographics.last_name}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Date of Birth
                </Typography>
                <Typography variant="body1">
                  {patientDetails.demographics.date_of_birth}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Gender
                </Typography>
                <Typography variant="body1">
                  {patientDetails.demographics.gender}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Phone
                </Typography>
                <Typography variant="body1">
                  {patientDetails.demographics.phone || 'Not provided'}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Email
                </Typography>
                <Typography variant="body1">
                  {patientDetails.demographics.email || 'Not provided'}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Address
                </Typography>
                <Typography variant="body1">
                  {patientDetails.demographics.address || 'Not provided'}
                </Typography>
              </Grid>

              {/* Insurance Section */}
              <Grid item xs={12}>
                <Typography variant="h6" gutterBottom sx={{ color: 'primary.main', mt: 2 }}>
                  Insurance Information
                </Typography>
                <Divider sx={{ mb: 2 }} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Insurance Name
                </Typography>
                <Typography variant="body1">
                  {patientDetails.insurance.insurance_name || 'Not provided'}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Policy Number
                </Typography>
                <Typography variant="body1">
                  {patientDetails.insurance.policy_number || 'Not provided'}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Group Number
                </Typography>
                <Typography variant="body1">
                  {patientDetails.insurance.group_number || 'Not provided'}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Subscriber ID
                </Typography>
                <Typography variant="body1">
                  {patientDetails.insurance.subscriber_id || 'Not provided'}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Effective Date
                </Typography>
                <Typography variant="body1">
                  {patientDetails.insurance.effective_date || 'Not provided'}
                </Typography>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Typography variant="subtitle2" color="textSecondary">
                  Expiration Date
                </Typography>
                <Typography variant="body1">
                  {patientDetails.insurance.expiration_date || 'Not provided'}
                </Typography>
              </Grid>

              {/* Pre-Authorizations Section */}
              <Grid item xs={12}>
                <Typography variant="h6" gutterBottom sx={{ color: 'primary.main', mt: 2 }}>
                  Pre-Authorizations ({patientDetails.pre_auths.length})
                </Typography>
                <Divider sx={{ mb: 2 }} />
              </Grid>
              {patientDetails.pre_auths.length > 0 ? (
                patientDetails.pre_auths.map((preAuth, index) => {
                  const today = new Date();
                  const daysUntilExpiry = calculateDaysDifference(preAuth.end_date, today);
                  const isExpired = daysUntilExpiry < 0;
                  const isExpiring = daysUntilExpiry <= 30 && daysUntilExpiry >= 0;

                  return (
                    <Grid item xs={12} key={index}>
                      <Card sx={{ mb: 2, border: isExpired ? '2px solid #f44336' : isExpiring ? '2px solid #ff9800' : '1px solid #e0e0e0' }}>
                        <CardContent>
                          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1 }}>
                            <Typography variant="h6">
                              Auth #{preAuth.auth_number}
                            </Typography>
                            <Chip
                              label={isExpired ? 'Expired' : isExpiring ? 'Expiring Soon' : 'Active'}
                              color={isExpired ? 'error' : isExpiring ? 'warning' : 'success'}
                              size="small"
                            />
                          </Box>
                          <Grid container spacing={2}>
                            <Grid item xs={12} sm={6}>
                              <Typography variant="subtitle2" color="textSecondary">
                                Service Type
                              </Typography>
                              <Typography variant="body2">
                                {preAuth.service_type}
                              </Typography>
                            </Grid>
                            <Grid item xs={12} sm={6}>
                              <Typography variant="subtitle2" color="textSecondary">
                                Sessions
                              </Typography>
                              <Typography variant="body2">
                                {preAuth.used_sessions} / {preAuth.approved_sessions} used
                              </Typography>
                            </Grid>
                            <Grid item xs={12} sm={6}>
                              <Typography variant="subtitle2" color="textSecondary">
                                Start Date
                              </Typography>
                              <Typography variant="body2">
                                {new Date(preAuth.start_date).toLocaleDateString()}
                              </Typography>
                            </Grid>
                            <Grid item xs={12} sm={6}>
                              <Typography variant="subtitle2" color="textSecondary">
                                End Date
                              </Typography>
                              <Typography variant="body2">
                                {new Date(preAuth.end_date).toLocaleDateString()}
                                {isExpired && (
                                  <Chip
                                    label={`${Math.abs(daysUntilExpiry)} days overdue`}
                                    color="error"
                                    size="small"
                                    sx={{ ml: 1 }}
                                  />
                                )}
                                {isExpiring && !isExpired && (
                                  <Chip
                                    label={`${daysUntilExpiry} days left`}
                                    color="warning"
                                    size="small"
                                    sx={{ ml: 1 }}
                                  />
                                )}
                              </Typography>
                            </Grid>
                            <Grid item xs={12} sm={6}>
                              <Typography variant="subtitle2" color="textSecondary">
                                Status
                              </Typography>
                              <Typography variant="body2">
                                {preAuth.is_active ? 'Active' : 'Inactive'}
                              </Typography>
                            </Grid>
                          </Grid>
                        </CardContent>
                      </Card>
                    </Grid>
                  );
                })
              ) : (
                <Grid item xs={12}>
                  <Typography color="text.secondary">
                    No pre-authorizations on file.
                  </Typography>
                </Grid>
              )}

              {/* Notes Section */}
              {patientDetails.notes && (
                <>
                  <Grid item xs={12}>
                    <Typography variant="h6" gutterBottom sx={{ color: 'primary.main', mt: 2 }}>
                      Notes
                    </Typography>
                    <Divider sx={{ mb: 2 }} />
                  </Grid>
                  <Grid item xs={12}>
                    <Typography variant="body1">
                      {patientDetails.notes}
                    </Typography>
                  </Grid>
                </>
              )}
            </Grid>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setPatientDialog(false)}>
            Close
          </Button>
          <Button
            onClick={() => navigate(`/patients/${patientDetails.id}/edit`)}
            variant="contained"
            startIcon={<EditIcon />}
          >
            Edit Patient
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default Dashboard;
