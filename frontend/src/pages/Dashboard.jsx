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
  Collapse,
  LinearProgress,
  Tooltip,
  Menu,
  MenuItem,
  Checkbox,
  ListItemIcon,
  Popover,
} from '@mui/material';
import {
  People as PeopleIcon,
  Warning as WarningIcon,
  Search as SearchIcon,
  Person as PersonIcon,
  Edit as EditIcon,
  Close as CloseIcon,
  CalendarToday,
  Psychology,
  AttachMoney,
  TrendingUp,
  ExpandMore,
  ExpandLess,
  Info,
  CheckCircle,
  Settings as SettingsIcon,
  Visibility,
  VisibilityOff,
  Construction,
} from '@mui/icons-material';
import { useDispatch, useSelector } from 'react-redux';
import { fetchPatients } from '../store/slices/patientSlice';
import { useNavigate } from 'react-router-dom';
import { schedulerApi, sessionApi, claimApi } from '../services/api';
import claimOrchestratorApi from '../services/claimOrchestratorApi';
import { openDocs } from '../utils/docsHelper';
import moment from 'moment';
import LoadingSpinner from '../components/LoadingSpinner';
import { useTheme } from '../contexts/ThemeContext';

const Dashboard = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { patients, loading } = useSelector((state) => state.patients);
  const { colors } = useTheme();

  // State for search and pagination
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const patientsPerPage = 5;

  // State for patient details dialog
  const [patientDetails, setPatientDetails] = useState(null);
  const [patientDialog, setPatientDialog] = useState(false);

  // State for additional dashboard data
  const [upcomingAppointments, setUpcomingAppointments] = useState([]);
  const [recentSessions, setRecentSessions] = useState([]);
  const [claimsAnalytics, setClaimsAnalytics] = useState(null);
  const [infoExpanded, setInfoExpanded] = useState(false);

  // Loading states for each section
  const [appointmentsLoading, setAppointmentsLoading] = useState(false);
  const [sessionsLoading, setSessionsLoading] = useState(false);
  const [analyticsLoading, setAnalyticsLoading] = useState(false);

  // Dashboard customization
  const [settingsAnchor, setSettingsAnchor] = useState(null);
  const [wipAnchor, setWipAnchor] = useState(null);
  const [wipMessage, setWipMessage] = useState('');
  const [welcomeBannerDismissed, setWelcomeBannerDismissed] = useState(() => {
    return localStorage.getItem('dashboard_welcome_dismissed') === 'true';
  });
  const [visibleSections, setVisibleSections] = useState(() => {
    const saved = localStorage.getItem('dashboardSections');
    return saved ? JSON.parse(saved) : {
      quickInfo: true,
      upcomingAppointments: true,
      sessionsToCoding: true,
      claimsAnalytics: true,
      patients: true,
      alerts: true,
    };
  });

  useEffect(() => {
    dispatch(fetchPatients('default_clinic'));
    if (visibleSections.upcomingAppointments) loadUpcomingAppointments();
    if (visibleSections.sessionsToCoding) loadRecentSessions();
    if (visibleSections.claimsAnalytics) loadClaimsAnalytics();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dispatch]);

  const toggleSection = (section) => {
    const newSections = {
      ...visibleSections,
      [section]: !visibleSections[section],
    };
    setVisibleSections(newSections);
    localStorage.setItem('dashboardSections', JSON.stringify(newSections));
  };

  const handleSettingsOpen = (event) => {
    setSettingsAnchor(event.currentTarget);
  };

  const handleSettingsClose = () => {
    setSettingsAnchor(null);
  };

  const toggleAllSections = (show) => {
    const newSections = Object.keys(visibleSections).reduce((acc, key) => {
      acc[key] = show;
      return acc;
    }, {});
    setVisibleSections(newSections);
    localStorage.setItem('dashboardSections', JSON.stringify(newSections));
  };

  const handleWipClick = (event, message) => {
    setWipAnchor(event.currentTarget);
    setWipMessage(message);
  };

  const handleWipClose = () => {
    setWipAnchor(null);
    setWipMessage('');
  };

  const loadUpcomingAppointments = async () => {
    try {
      setAppointmentsLoading(true);
      const today = moment().format('YYYY-MM-DD');
      const nextWeek = moment().add(7, 'days').format('YYYY-MM-DD');
      const response = await schedulerApi.getAppointments({ start_date: today, end_date: nextWeek });
      const appointments = response.data.appointments || [];
      setUpcomingAppointments(appointments.slice(0, 5));
    } catch (err) {
      console.error('Error loading appointments:', err);
    } finally {
      setAppointmentsLoading(false);
    }
  };

  const loadRecentSessions = async () => {
    try {
      setSessionsLoading(true);
      const response = await sessionApi.getSessions('default_clinic');
      const sessionsData = response.data?.data || response.data || response || [];
      const sessions = Array.isArray(sessionsData) ? sessionsData : [];
      const incompleteSessions = sessions.filter(s => s.completion_percentage < 100).slice(0, 5);
      setRecentSessions(incompleteSessions);
    } catch (err) {
      console.error('Error loading sessions:', err);
    } finally {
      setSessionsLoading(false);
    }
  };

  const loadClaimsAnalytics = async () => {
    try {
      setAnalyticsLoading(true);
      const response = await claimOrchestratorApi.getSummary();
      setClaimsAnalytics(response.data);
    } catch (err) {
      console.error('Error loading claims analytics:', err);
      try {
        const response = await claimApi.getClaimsAnalytics('default_clinic');
        const analyticsData = response.data?.data || response.data || response || null;
        setClaimsAnalytics(analyticsData);
      } catch (fallbackErr) {
        console.error('Fallback analytics also failed:', fallbackErr);
      }
    } finally {
      setAnalyticsLoading(false);
    }
  };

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

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount || 0);
  };

  const stats = [
    {
      title: 'Total Patients',
      value: totalPatients,
      icon: <PeopleIcon sx={{ fontSize: 40 }} />,
      color: '#1976d2',
      wip: false,
    },
    {
      title: 'Upcoming Appointments',
      value: upcomingAppointments.length,
      icon: <CalendarToday sx={{ fontSize: 40 }} />,
      color: '#9c27b0',
      wip: false,
    },
    {
      title: 'Sessions to Code',
      value: recentSessions.length,
      icon: <Psychology sx={{ fontSize: 40 }} />,
      color: '#ff9800',
      wip: false,
    },
    {
      title: 'Expiring Pre-Auths',
      value: expiringPreAuths.length,
      icon: <WarningIcon sx={{ fontSize: 40 }} />,
      color: '#d32f2f',
      wip: false,
    },
  ];

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" component="h1">
          Dashboard
        </Typography>
        <Tooltip title="Customize Dashboard">
          <IconButton onClick={handleSettingsOpen} color="primary">
            <SettingsIcon />
          </IconButton>
        </Tooltip>
      </Box>

      {/* Welcome Banner */}
      {!welcomeBannerDismissed && (
        <Alert
          severity="info"
          icon={<Info />}
          sx={{
            mb: 3,
            background: colors.gradient,
            color: 'white',
            border: 'none',
            '& .MuiAlert-icon': {
              color: 'white'
            },
            '& .MuiAlert-message': {
              width: '100%'
            }
          }}
          onClose={() => {
            setWelcomeBannerDismissed(true);
            localStorage.setItem('dashboard_welcome_dismissed', 'true');
          }}
        >
          <Box>
            <Typography variant="h6" sx={{ fontWeight: 600, mb: 1, color: 'white' }}>
              👋 Welcome to TurtleRCM!
            </Typography>
            <Typography variant="body2" sx={{ mb: 2, color: 'rgba(255, 255, 255, 0.95)' }}>
              We're actively developing TurtleRCM with input from behavioral health professionals like you.
              Test features, explore the platform, and share your thoughts!
            </Typography>
            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', alignItems: 'center' }}>
              <Button
                variant="contained"
                size="small"
                href="https://discord.gg/SwE7zq8fbF"
                target="_blank"
                startIcon={<span>💬</span>}
                sx={{
                  bgcolor: 'rgba(255, 255, 255, 0.25)',
                  color: 'white',
                  fontWeight: 600,
                  border: '1px solid rgba(255, 255, 255, 0.3)',
                  backdropFilter: 'blur(10px)',
                  '&:hover': {
                    bgcolor: 'rgba(255, 255, 255, 0.35)',
                    border: '1px solid rgba(255, 255, 255, 0.5)',
                  }
                }}
              >
                Join our discussion forum @Discord
              </Button>
              <Typography variant="caption" sx={{ ml: 1, color: 'rgba(255, 255, 255, 0.9)' }}>
                💡 Or use the feedback button in the sidebar
              </Typography>
            </Box>
          </Box>
        </Alert>
      )}

      {/* Dashboard Settings Menu */}
      <Menu
        anchorEl={settingsAnchor}
        open={Boolean(settingsAnchor)}
        onClose={handleSettingsClose}
        PaperProps={{
          sx: { width: 280 }
        }}
      >
        <MenuItem disabled>
          <Typography variant="subtitle2" sx={{ fontWeight: 'bold' }}>
            Dashboard Sections
          </Typography>
        </MenuItem>
        <Divider />
        <Box sx={{ px: 2, py: 1, display: 'flex', gap: 1 }}>
          <Button
            size="small"
            variant="outlined"
            fullWidth
            onClick={() => toggleAllSections(true)}
          >
            Show All
          </Button>
          <Button
            size="small"
            variant="outlined"
            fullWidth
            onClick={() => toggleAllSections(false)}
          >
            Hide All
          </Button>
        </Box>
        <Divider sx={{ my: 1 }} />
        <MenuItem onClick={() => toggleSection('quickInfo')}>
          <ListItemIcon>
            {visibleSections.quickInfo ? <Visibility fontSize="small" /> : <VisibilityOff fontSize="small" />}
          </ListItemIcon>
          <ListItemText>Quick Info Panel</ListItemText>
          <Checkbox checked={visibleSections.quickInfo} size="small" />
        </MenuItem>
        <MenuItem onClick={() => toggleSection('claimsAnalytics')}>
          <ListItemIcon>
            {visibleSections.claimsAnalytics ? <Visibility fontSize="small" /> : <VisibilityOff fontSize="small" />}
          </ListItemIcon>
          <ListItemText>Claims Analytics</ListItemText>
          <Checkbox checked={visibleSections.claimsAnalytics} size="small" />
        </MenuItem>
        <MenuItem onClick={() => toggleSection('patients')}>
          <ListItemIcon>
            {visibleSections.patients ? <Visibility fontSize="small" /> : <VisibilityOff fontSize="small" />}
          </ListItemIcon>
          <ListItemText>Patients List</ListItemText>
          <Checkbox checked={visibleSections.patients} size="small" />
        </MenuItem>
        <MenuItem onClick={() => toggleSection('alerts')}>
          <ListItemIcon>
            {visibleSections.alerts ? <Visibility fontSize="small" /> : <VisibilityOff fontSize="small" />}
          </ListItemIcon>
          <ListItemText>Alerts & Notifications</ListItemText>
          <Checkbox checked={visibleSections.alerts} size="small" />
        </MenuItem>
        <MenuItem onClick={() => toggleSection('upcomingAppointments')}>
          <ListItemIcon>
            {visibleSections.upcomingAppointments ? <Visibility fontSize="small" /> : <VisibilityOff fontSize="small" />}
          </ListItemIcon>
          <ListItemText>Upcoming Appointments</ListItemText>
          <Checkbox checked={visibleSections.upcomingAppointments} size="small" />
        </MenuItem>
        <MenuItem onClick={() => toggleSection('sessionsToCoding')}>
          <ListItemIcon>
            {visibleSections.sessionsToCoding ? <Visibility fontSize="small" /> : <VisibilityOff fontSize="small" />}
          </ListItemIcon>
          <ListItemText>Sessions to Code</ListItemText>
          <Checkbox checked={visibleSections.sessionsToCoding} size="small" />
        </MenuItem>
      </Menu>

      {/* Collapsible Info Summary Section */}
      {visibleSections.quickInfo && (
        <Paper
          variant="outlined"
          sx={{
            mb: 3,
            overflow: 'hidden',
            border: '1px solid',
            borderColor: 'divider',
          }}
        >
          <Box
            sx={{
              p: 2,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              cursor: 'pointer',
              bgcolor: 'background.paper',
              borderBottom: infoExpanded ? '1px solid' : 'none',
              borderColor: 'divider',
              '&:hover': { bgcolor: 'action.hover' }
            }}
            onClick={() => setInfoExpanded(!infoExpanded)}
          >
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <Info sx={{ mr: 1, color: 'primary.main' }} />
              <Typography variant="h6" color="text.primary">
                Dashboard Quick Info
              </Typography>
            </Box>
            {infoExpanded ? <ExpandLess color="action" /> : <ExpandMore color="action" />}
          </Box>
          <Collapse in={infoExpanded}>
            <Box sx={{ p: 3, bgcolor: 'background.default' }}>
              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <Typography variant="subtitle1" sx={{ fontWeight: 'bold', mb: 1 }}>
                    Overview
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    This dashboard provides a real-time overview of your practice. Monitor patient pre-authorizations,
                    upcoming appointments, sessions requiring documentation, and claims analytics all in one place.
                  </Typography>
                  <Divider sx={{ my: 2 }} />
                  <Typography variant="subtitle1" sx={{ fontWeight: 'bold', mb: 1 }}>
                    Quick Actions
                  </Typography>
                  <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                    <Button size="small" variant="outlined" onClick={() => navigate('/patients')}>
                      Add Patient
                    </Button>
                    <Button size="small" variant="outlined" onClick={() => navigate('/schedule')}>
                      Schedule
                    </Button>
                    <Button size="small" variant="outlined" onClick={() => navigate('/medical-coding')}>
                      Session Coding
                    </Button>
                    <Button size="small" variant="outlined" onClick={() => navigate('/claims')}>
                      Claims
                    </Button>
                  </Box>
                </Grid>
                <Grid item xs={12} md={6}>
                  <Typography variant="subtitle1" sx={{ fontWeight: 'bold', mb: 1 }}>
                    Key Metrics
                  </Typography>
                  <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <Typography variant="body2">Active Pre-Auths:</Typography>
                      <Chip label={activePreAuths.length} color="success" size="small" />
                    </Box>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <Typography variant="body2">Expired Pre-Auths:</Typography>
                      <Chip label={expiredPreAuths.length} color="error" size="small" />
                    </Box>
                    {claimsAnalytics?.kpis && (
                      <>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <Typography variant="body2">First-Pass Acceptance:</Typography>
                          <Chip
                            label={`${claimsAnalytics.kpis.first_pass_acceptance_rate?.toFixed(1)}%`}
                            color={claimsAnalytics.kpis.first_pass_acceptance_rate >= 95 ? "success" : "warning"}
                            size="small"
                          />
                        </Box>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <Typography variant="body2">Denial Rate:</Typography>
                          <Chip
                            label={`${claimsAnalytics.kpis.denial_rate?.toFixed(1)}%`}
                            color={claimsAnalytics.kpis.denial_rate <= 5 ? "success" : "warning"}
                            size="small"
                          />
                        </Box>
                      </>
                    )}
                  </Box>
                </Grid>
              </Grid>
            </Box>
          </Collapse>
        </Paper>
      )}
      
      <Grid container spacing={3}>
        {stats.map((stat, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <Card
              sx={{
                transition: 'all 0.3s ease',
                '&:hover': {
                  transform: 'translateY(-4px)',
                  boxShadow: '0 8px 24px rgba(0, 0, 0, 0.15)',
                }
              }}
            >
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Box sx={{ color: stat.color, mr: 2 }}>
                    {stat.icon}
                  </Box>
                  <Typography variant="h4" component="div">
                    {stat.value}
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Typography color="text.secondary">
                    {stat.title}
                  </Typography>
                  {stat.wip && (
                    <Tooltip title="Work in Progress">
                      <IconButton
                        size="small"
                        onClick={(e) => handleWipClick(e, stat.wipMessage)}
                        sx={{
                          ml: 1,
                          color: '#424242',
                          bgcolor: '#FFF9C4',
                          border: '1px solid #F9A825',
                          '&:hover': {
                            bgcolor: '#FFF59D',
                            color: '#212121'
                          }
                        }}
                      >
                        <Construction fontSize="small" />
                      </IconButton>
                    </Tooltip>
                  )}
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Claims Analytics Summary */}
      {visibleSections.claimsAnalytics && (analyticsLoading ? (
        <Grid container spacing={3} sx={{ mt: 1 }}>
          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <LoadingSpinner size={30} message="Loading claims analytics..." />
            </Paper>
          </Grid>
        </Grid>
      ) : claimsAnalytics?.kpis && (
        <Grid container spacing={3} sx={{ mt: 1 }}>
          <Grid item xs={12} md={4}>
              <Card
                sx={{
                  background: colors.gradient,
                  color: 'white',
                  position: 'relative',
                  transition: 'all 0.3s ease',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: '0 12px 28px rgba(0, 0, 0, 0.25)',
                    filter: 'brightness(1.05)',
                  }
                }}
              >
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <CheckCircle fontSize="small" />
                    <Typography variant="body2" sx={{ fontWeight: 600 }}>
                      First-Pass Acceptance
                    </Typography>
                  </Box>
                  <Tooltip title="Connect Payer Modules">
                    <IconButton
                      size="small"
                      onClick={(e) => handleWipClick(e, 'Connect payer integration modules here to enable automated claims submission and real-time acceptance tracking.')}
                      sx={{
                        color: '#424242',
                        bgcolor: '#FFF9C4',
                        border: '1px solid #F9A825',
                        '&:hover': {
                          bgcolor: '#FFF59D',
                          color: '#212121'
                        }
                      }}
                    >
                      <Construction fontSize="small" />
                    </IconButton>
                  </Tooltip>
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 700 }}>
                  {claimsAnalytics.kpis.first_pass_acceptance_rate?.toFixed(1)}%
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
              <Card
                sx={{
                  background: colors.gradient,
                  color: 'white',
                  position: 'relative',
                  transition: 'all 0.3s ease',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: '0 12px 28px rgba(0, 0, 0, 0.25)',
                    filter: 'brightness(1.05)',
                  }
                }}
              >
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <AttachMoney fontSize="small" />
                    <Typography variant="body2" sx={{ fontWeight: 600 }}>
                      Total Charges (30d)
                    </Typography>
                  </Box>
                  <Tooltip title="Connect Payer Modules">
                    <IconButton
                      size="small"
                      onClick={(e) => handleWipClick(e, 'Connect payer integration modules here to sync billing data and track charges across all payers automatically.')}
                      sx={{
                        color: '#424242',
                        bgcolor: '#FFF9C4',
                        border: '1px solid #F9A825',
                        '&:hover': {
                          bgcolor: '#FFF59D',
                          color: '#212121'
                        }
                      }}
                    >
                      <Construction fontSize="small" />
                    </IconButton>
                  </Tooltip>
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 700 }}>
                  {formatCurrency(claimsAnalytics.kpis.total_charges_last_30_days)}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
              <Card
                sx={{
                  background: colors.gradient,
                  color: 'white',
                  position: 'relative',
                  transition: 'all 0.3s ease',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: '0 12px 28px rgba(0, 0, 0, 0.25)',
                    filter: 'brightness(1.05)',
                  }
                }}
              >
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <TrendingUp fontSize="small" />
                    <Typography variant="body2" sx={{ fontWeight: 600 }}>
                      Total Payments (30d)
                    </Typography>
                  </Box>
                  <Tooltip title="Connect Payer Modules">
                    <IconButton
                      size="small"
                      onClick={(e) => handleWipClick(e, 'Connect payer integration modules here to receive automated payment notifications and reconciliation updates.')}
                      sx={{
                        color: '#424242',
                        bgcolor: '#FFF9C4',
                        border: '1px solid #F9A825',
                        '&:hover': {
                          bgcolor: '#FFF59D',
                          color: '#212121'
                        }
                      }}
                    >
                      <Construction fontSize="small" />
                    </IconButton>
                  </Tooltip>
                </Box>
                <Typography variant="h4" sx={{ fontWeight: 700 }}>
                  {formatCurrency(claimsAnalytics.kpis.total_payments_last_30_days)}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      ))}

      <Grid container spacing={3} sx={{ mt: 2 }}>
        {visibleSections.patients && (
          <Grid item xs={12} md={visibleSections.alerts ? 6 : 12}>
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
                              border: `1px solid ${colors.border}`,
                              borderRadius: 1,
                              mb: 1,
                              '&:hover': {
                                backgroundColor: colors.hover,
                                borderColor: colors.primary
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
        )}

        {visibleSections.alerts && (
          <Grid item xs={12} md={visibleSections.patients ? 6 : 12}>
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
        )}
      </Grid>

      {/* Additional Dashboard Sections */}
      {(visibleSections.upcomingAppointments || visibleSections.sessionsToCoding) && (
        <Grid container spacing={3} sx={{ mt: 2 }}>
          {/* Upcoming Appointments */}
          {visibleSections.upcomingAppointments && (
            <Grid item xs={12} md={visibleSections.sessionsToCoding ? 6 : 12}>
              <Paper sx={{ p: 3 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                  <Typography variant="h6">
                    <CalendarToday sx={{ mr: 1, verticalAlign: 'middle', fontSize: 20 }} />
                    Upcoming Appointments
                  </Typography>
                  <Button
                    size="small"
                    onClick={() => navigate('/schedule')}
                  >
                    View All
                  </Button>
                </Box>
                {appointmentsLoading ? (
                  <LoadingSpinner size={30} message="Loading appointments..." />
                ) : upcomingAppointments.length > 0 ? (
                  <List sx={{ maxHeight: 400, overflow: 'auto' }}>
                    {upcomingAppointments.map((apt) => (
                      <ListItem key={apt.id} disablePadding>
                        <ListItemButton
                          sx={{
                            border: `1px solid ${colors.border}`,
                            borderRadius: 1,
                            mb: 1,
                            '&:hover': {
                              backgroundColor: colors.hover,
                              borderColor: colors.primary
                            }
                          }}
                        >
                          <ListItemText
                            primary={
                              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <Typography variant="body1" sx={{ fontWeight: 'bold' }}>
                                  {apt.patient_name}
                                </Typography>
                                {apt.is_telehealth && (
                                  <Chip label="Telehealth" size="small" color="primary" />
                                )}
                              </Box>
                            }
                            secondary={
                              <Box>
                                <Typography variant="body2" color="text.secondary">
                                  {moment(`${apt.session_date}T${apt.session_time}`).format('MMM D, YYYY h:mm A')}
                                </Typography>
                                <Typography variant="body2" color="text.secondary">
                                  {apt.service_type.replace(/_/g, ' ')} - {apt.duration} min
                                </Typography>
                              </Box>
                            }
                          />
                        </ListItemButton>
                      </ListItem>
                    ))}
                  </List>
                ) : (
                  <Typography color="text.secondary">
                    No upcoming appointments in the next 7 days.
                  </Typography>
                )}
              </Paper>
            </Grid>
          )}

          {/* Sessions Requiring Documentation */}
          {visibleSections.sessionsToCoding && (
            <Grid item xs={12} md={visibleSections.upcomingAppointments ? 6 : 12}>
              <Paper sx={{ p: 3 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                  <Typography variant="h6">
                    <Psychology sx={{ mr: 1, verticalAlign: 'middle', fontSize: 20 }} />
                    Sessions to Code
                  </Typography>
                  <Button
                    size="small"
                    onClick={() => navigate('/medical-coding')}
                  >
                    View All
                  </Button>
                </Box>
                {sessionsLoading ? (
                  <LoadingSpinner size={30} message="Loading sessions..." />
                ) : recentSessions.length > 0 ? (
                  <List sx={{ maxHeight: 400, overflow: 'auto' }}>
                    {recentSessions.map((session) => (
                      <ListItem key={session.id} disablePadding>
                        <ListItemButton
                          sx={{
                            border: `1px solid ${colors.border}`,
                            borderRadius: 1,
                            mb: 1,
                            '&:hover': {
                              backgroundColor: colors.hover,
                              borderColor: colors.primary
                            }
                          }}
                          onClick={() => navigate(`/medical-coding?sessionId=${session.id}`)}
                        >
                          <ListItemText
                            primary={
                              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <Typography variant="body1" sx={{ fontWeight: 'bold' }}>
                                  {session.patient_name || 'Unknown Patient'}
                                </Typography>
                                <Chip
                                  label={`${session.completion_percentage}%`}
                                  size="small"
                                  sx={{
                                    bgcolor: session.completion_percentage === 100 ? '#81c784' : '#FFF9C4',
                                    color: session.completion_percentage === 100 ? '#1b5e20' : '#424242',
                                    border: session.completion_percentage === 100 ? '1px solid #66bb6a' : '1px solid #F9A825',
                                    fontWeight: 600
                                  }}
                                />
                              </Box>
                            }
                            secondary={
                              <Box>
                                <Typography variant="body2" color="text.secondary">
                                  {moment(`${session.session_date}T${session.session_time}`).format('MMM D, YYYY')}
                                </Typography>
                                <Box sx={{ mt: 1, mb: 0.5 }}>
                                  <LinearProgress
                                    variant="determinate"
                                    value={session.completion_percentage}
                                    sx={{
                                      height: 6,
                                      borderRadius: 3,
                                      bgcolor: '#FFF9C4',
                                      border: '1px solid #F9A825',
                                      '& .MuiLinearProgress-bar': {
                                        bgcolor: session.completion_percentage === 100 ? '#81c784' : '#F57F17'
                                      }
                                    }}
                                  />
                                </Box>
                              </Box>
                            }
                          />
                        </ListItemButton>
                      </ListItem>
                    ))}
                  </List>
                ) : (
                  <Typography color="text.secondary">
                    All sessions are fully documented!
                  </Typography>
                )}
              </Paper>
            </Grid>
          )}
        </Grid>
      )}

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

      {/* WIP Popover */}
      <Popover
        open={Boolean(wipAnchor)}
        anchorEl={wipAnchor}
        onClose={handleWipClose}
        anchorOrigin={{
          vertical: 'bottom',
          horizontal: 'center',
        }}
        transformOrigin={{
          vertical: 'top',
          horizontal: 'center',
        }}
        PaperProps={{
          sx: {
            maxWidth: 320,
            p: 2,
            bgcolor: '#FFF9C4',
            border: '2px solid #F9A825',
            boxShadow: '0 4px 12px rgba(249, 168, 37, 0.3)'
          }
        }}
      >
        <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1 }}>
          <Construction sx={{ color: '#F57F17', fontSize: 20, mt: 0.5 }} />
          <Box>
            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1, color: '#424242' }}>
              Work in Progress
            </Typography>
            <Typography variant="body2" sx={{ color: '#616161' }}>
              {wipMessage}
            </Typography>
          </Box>
        </Box>
      </Popover>

      {/* About TurtleRCM Section */}
      <Paper
        sx={{
          mt: 4,
          p: 3,
          border: '1px solid',
          borderColor: 'divider',
          bgcolor: 'background.paper'
        }}
      >
        <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 2 }}>
          <Info sx={{ color: 'primary.main', fontSize: 32, mt: 0.5 }} />
          <Box sx={{ flex: 1 }}>
            <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, color: 'primary.main' }}>
              About TurtleRCM 🐢
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2, lineHeight: 1.7 }}>
              TurtleRCM is an AI-powered Revenue Cycle Management platform built specifically for
              behavioral health providers. We automate CPT coding, track pre-authorizations, manage
              state-specific billing rules, and predict claim success—all while maintaining
              HIPAA-compliant data isolation.
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 3, lineHeight: 1.7 }}>
              <strong>Currently in active development</strong> and seeking feedback from behavioral
              health professionals. Test the platform, explore features, and help shape the future
              of behavioral health RCM.
            </Typography>
            <Divider sx={{ my: 2 }} />
            <Box sx={{ display: 'flex', gap: 1.5, flexWrap: 'wrap', alignItems: 'center' }}>
              <Button
                variant="outlined"
                size="medium"
                onClick={() => openDocs()}
                startIcon={<span>📚</span>}
              >
                View Documentation
              </Button>
            </Box>
          </Box>
        </Box>
      </Paper>
    </Container>
  );
};

export default Dashboard;
