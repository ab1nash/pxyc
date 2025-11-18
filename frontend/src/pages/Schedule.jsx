import React, { useState, useEffect, useMemo, useCallback } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  FormControlLabel,
  Switch,
  Alert,
  Snackbar,
  Card,
  CardContent,
  Grid,
  IconButton,
  Fab,
  ToggleButton,
  ToggleButtonGroup,
  Chip,
  CircularProgress,
  InputAdornment,
} from '@mui/material';
import {
  CalendarToday,
  Add,
  Edit,
  Delete,
  Warning,
  Info,
  ViewList,
  ViewModule,
  ChevronLeft,
  ChevronRight,
  Code,
  Search,
} from '@mui/icons-material';
import { Calendar as BigCalendar, momentLocalizer } from 'react-big-calendar';
import moment from 'moment';
import 'react-big-calendar/lib/css/react-big-calendar.css';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { fetchPatients } from '../store/slices/patientSlice';
import { fetchUsers } from '../store/slices/userSlice';
import { schedulerApi, enumsApi } from '../services/api';
import axios from 'axios';
import LoadingSpinner from '../components/LoadingSpinner';

const localizer = momentLocalizer(moment);

const AppointmentListItem = ({ appointment, onSelect }) => {
  const {
    session_time,
    patient_name,
    service_type,
    duration,
    is_telehealth,
    pre_auth_info,
  } = appointment;

  const getStatus = () => {
    if (!pre_auth_info) {
      return { text: 'Pre-auth needed', color: 'warning', variant: 'outlined' };
    }
    if (pre_auth_info.is_expired) {
      return { text: 'Pre-auth Expired', color: 'error', variant: 'outlined' };
    }
    if (pre_auth_info.remaining_sessions <= 2) {
      return { text: `⚠️ ${pre_auth_info.remaining_sessions} sessions left`, color: 'warning', variant: 'filled' };
    }
    return { text: 'Confirmed', color: 'success', variant: 'outlined' };
  };

  const status = getStatus();

  return (
    <Card sx={{
      mb: 2,
      p: 2,
      display: 'flex',
      alignItems: 'center',
      cursor: 'pointer',
      '&:hover': {
        backgroundColor: 'grey.50',
      },
    }}
      onClick={() => onSelect(appointment)}
    >
      <Typography sx={{ width: '100px', fontWeight: 'bold' }}>
        {moment(session_time, 'HH:mm').format('h:mm A')}
      </Typography>
      <Box sx={{ flexGrow: 1, ml: 2 }}>
        <Typography variant="h6">{patient_name}</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
          {service_type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}, {duration} min
        </Typography>
        <Chip
          label={is_telehealth ? 'Telehealth' : 'Office'}
          size="small"
          color={is_telehealth ? 'primary' : 'secondary'}
        />
      </Box>
      <Chip label={status.text} color={status.color} variant={status.variant} />
    </Card>
  );
};


const AppointmentListView = ({ appointments, selectedDate, onDateChange, dateRange, onDateRangeChange, onAppointmentSelect }) => {
  const handlePrev = () => {
    onDateChange(moment(selectedDate).subtract(1, dateRange).toDate());
  };

  const handleNext = () => {
    onDateChange(moment(selectedDate).add(1, dateRange).toDate());
  };

  // Filter appointments by the selected date range
  const filteredByRange = appointments.filter(apt => {
    const aptDate = moment(apt.session_date);
    const rangeStart = moment(selectedDate).startOf(dateRange);
    const rangeEnd = moment(selectedDate).endOf(dateRange);
    return aptDate.isSameOrAfter(rangeStart, 'day') && aptDate.isSameOrBefore(rangeEnd, 'day');
  });

  const sortedAppointments = [...filteredByRange].sort((a, b) => {
    const dateA = moment(`${a.session_date}T${a.session_time}`);
    const dateB = moment(`${b.session_date}T${b.session_time}`);
    return dateA.valueOf() - dateB.valueOf();
  });

  const groupedAppointments = sortedAppointments.reduce((acc, apt) => {
    const date = moment(apt.session_date).format('YYYY-MM-DD');
    if (!acc[date]) {
      acc[date] = [];
    }
    acc[date].push(apt);
    return acc;
  }, {});

  const getTitle = () => {
    if (dateRange === 'day') {
      return moment(selectedDate).format('dddd, MMMM D, YYYY');
    }
    if (dateRange === 'week') {
      const start = moment(selectedDate).startOf('week').format('MMM D');
      const end = moment(selectedDate).endOf('week').format('MMM D, YYYY');
      return `${start} - ${end}`;
    }
    if (dateRange === 'month') {
      return moment(selectedDate).format('MMMM YYYY');
    }
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2, p: 1, borderRadius: 1 }}>
        <Box>
          <IconButton onClick={handlePrev}>
            <ChevronLeft />
          </IconButton>
          <IconButton onClick={handleNext}>
            <ChevronRight />
          </IconButton>
        </Box>
        <Typography variant="h6">
          {getTitle()}
        </Typography>
        <ToggleButtonGroup
          value={dateRange}
          exclusive
          onChange={(e, newRange) => { if (newRange) onDateRangeChange(newRange) }}
          aria-label="date range"
        >
          <ToggleButton value="day" aria-label="day view">Day</ToggleButton>
          <ToggleButton value="week" aria-label="week view">Week</ToggleButton>
          <ToggleButton value="month" aria-label="month view">Month</ToggleButton>
        </ToggleButtonGroup>
      </Box>
      {sortedAppointments.length > 0 ? (
        Object.entries(groupedAppointments).map(([date, apts]) => (
          <Box key={date} sx={{ mb: 3 }}>
            <Typography variant="h6" sx={{ mb: 1, p: 1, backgroundColor: 'grey.100', borderRadius: 1 }}>
              {moment(date).format('dddd, MMMM D')}
            </Typography>
            {apts.map(apt => <AppointmentListItem key={apt.id} appointment={apt} onSelect={onAppointmentSelect} />)}
          </Box>
        ))
      ) : (
        <Card sx={{ p: 4, textAlign: 'center' }}>
          <Typography>No appointments scheduled for this period.</Typography>
        </Card>
      )}
    </Box>
  );
};

const Schedule = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { patients } = useSelector((state) => state.patients);
  const { users } = useSelector((state) => state.users);

  // Load cached configuration from localStorage
  const getCachedConfig = () => {
    try {
      const cached = localStorage.getItem('scheduleConfig');
      return cached ? JSON.parse(cached) : {};
    } catch (err) {
      console.error('Error loading cached config:', err);
      return {};
    }
  };

  const cachedConfig = getCachedConfig();

  const [appointments, setAppointments] = useState([]);
  const [serviceTypes, setServiceTypes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [view, setView] = useState(cachedConfig.view || 'week');
  const [viewMode, setViewMode] = useState(cachedConfig.viewMode || 'calendar');

  // Search and filter states
  const [searchQuery, setSearchQuery] = useState(cachedConfig.searchQuery || '');
  const [preAuthFilter, setPreAuthFilter] = useState(cachedConfig.preAuthFilter || 'all');


  // Dialog states
  const [appointmentDialog, setAppointmentDialog] = useState(false);
  const [appointmentDetails, setAppointmentDetails] = useState(null);
  const [editingAppointment, setEditingAppointment] = useState(null);

  // Form states
  const [formData, setFormData] = useState({
    patient_id: '',
    doctor_id: '',
    session_date: '',
    session_time: '',
    duration: 50,
    service_type: '',
    is_telehealth: false,
    notes: '',
  });

  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });
  const [conflicts, setConflicts] = useState([]);

  // Da Vinci workflow states
  const [crdResult, setCrdResult] = useState(null);
  const [crdLoading, setCrdLoading] = useState(false);
  const [dtrResult, setDtrResult] = useState(null);
  const [dtrLoading, setDtrLoading] = useState(false);
  const [pasResult, setPasResult] = useState(null);
  const [pasLoading, setPasLoading] = useState(false);

  const loadServiceTypes = async () => {
    try {
      const response = await enumsApi.getServiceTypes();
      setServiceTypes(response.data.service_types || []);
    } catch (err) {
      console.error('Error loading service types:', err);
    }
  };

  const loadAppointments = useCallback(async () => {
    try {
      setLoading(true);

      const startDate = moment(selectedDate).startOf(view).format('YYYY-MM-DD');
      const endDate = moment(selectedDate).endOf(view).format('YYYY-MM-DD');

      const response = await schedulerApi.getAppointments({ start_date: startDate, end_date: endDate });
      setAppointments(response.data.appointments || []);
      setConflicts(response.data.conflicts || []);
    } catch (err) {
      setError('Failed to load appointments');
      console.error('Error loading appointments:', err);
    } finally {
      setLoading(false);
    }
  }, [selectedDate, view]);

  // Filter and search appointments
  const filteredAppointments = useMemo(() => {
    let filtered = [...appointments];

    // Search filter
    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(apt =>
        apt.patient_name?.toLowerCase().includes(query) ||
        apt.doctor_name?.toLowerCase().includes(query) ||
        apt.service_type?.toLowerCase().includes(query) ||
        apt.notes?.toLowerCase().includes(query)
      );
    }

    // Pre-auth filter
    if (preAuthFilter !== 'all') {
      filtered = filtered.filter(apt => {
        const preAuthInfo = apt.pre_auth_info;

        if (preAuthFilter === 'needed') return !preAuthInfo;
        if (preAuthFilter === 'expired') return preAuthInfo?.is_expired;
        if (preAuthFilter === 'low_sessions') return preAuthInfo?.remaining_sessions <= 2 && !preAuthInfo?.is_expired;
        if (preAuthFilter === 'active') return preAuthInfo && !preAuthInfo?.is_expired && preAuthInfo?.remaining_sessions > 2;
        return true;
      });
    }

    return filtered;
  }, [appointments, searchQuery, preAuthFilter]);

  // Load initial data
  useEffect(() => {
    dispatch(fetchPatients('default_clinic'));
    dispatch(fetchUsers('default_clinic'));
    loadServiceTypes();
  }, [dispatch]);

  useEffect(() => {
    loadAppointments();
  }, [selectedDate, viewMode, view, loadAppointments]);

  // Cache configuration to localStorage whenever it changes
  useEffect(() => {
    try {
      const config = {
        view,
        viewMode,
        searchQuery,
        preAuthFilter,
      };
      localStorage.setItem('scheduleConfig', JSON.stringify(config));
    } catch (err) {
      console.error('Error saving config to cache:', err);
    }
  }, [view, viewMode, searchQuery, preAuthFilter]);

  const handleDateChange = (date) => {
    setSelectedDate(date);
  };

  const handleViewChange = (newView) => {
    setView(newView);
  };

  const handleSelectEvent = (event) => {
    setAppointmentDetails(event);
    // Reset Da Vinci workflow state
    setCrdResult(null);
    setDtrResult(null);
    setPasResult(null);
  };

  const handleSelectSlot = (slotInfo) => {
    const startDate = moment(slotInfo.start).format('YYYY-MM-DD');
    const startTime = moment(slotInfo.start).format('HH:mm');

    setFormData({
      ...formData,
      session_date: startDate,
      session_time: startTime,
    });
    setEditingAppointment(null);
    setAppointmentDialog(true);
  };

  const handleEditAppointment = (event) => {
    const appointment = appointments.find(apt => apt.id === event.id);
    if (appointment) {
      setFormData({
        patient_id: appointment.patient_id,
        doctor_id: appointment.doctor_id,
        session_date: appointment.session_date,
        session_time: appointment.session_time,
        duration: appointment.duration,
        service_type: appointment.service_type,
        is_telehealth: appointment.is_telehealth,
        notes: appointment.notes || '',
      });
      setEditingAppointment(appointment);
      setAppointmentDialog(true);
    }
  };

  const handleFormChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleCloseAppointmentDialog = () => {
    setAppointmentDialog(false);
    setEditingAppointment(null);
    setFormData({
      patient_id: '',
      doctor_id: '',
      session_date: '',
      session_time: '',
      duration: 50,
      service_type: '',
      is_telehealth: false,
      notes: '',
    });
  };

  const handleOpenNewAppointment = () => {
    setEditingAppointment(null);
    setFormData({
      patient_id: '',
      doctor_id: '',
      session_date: '',
      session_time: '',
      duration: 50,
      service_type: '',
      is_telehealth: false,
      notes: '',
    });
    setAppointmentDialog(true);
  };

  const handleSubmit = async () => {
    try {
      setLoading(true);

      // No conflict checking - allow flexible scheduling

      const appointmentData = {
        ...formData,
        session_date: formData.session_date,
        session_time: formData.session_time,
      };

      if (editingAppointment) {
        await schedulerApi.updateAppointment(editingAppointment.id, appointmentData);
        setSnackbar({ open: true, message: 'Appointment updated successfully', severity: 'success' });
      } else {
        await schedulerApi.createAppointment(appointmentData);
        setSnackbar({ open: true, message: 'Appointment created successfully', severity: 'success' });
      }

      setAppointmentDialog(false);
      setAppointmentDetails(null);
      setEditingAppointment(null);
      setFormData({
        patient_id: '',
        doctor_id: '',
        session_date: '',
        session_time: '',
        duration: 50,
        service_type: '',
        is_telehealth: false,
        notes: '',
      });
      loadAppointments();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save appointment');
      console.error('Error saving appointment:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteAppointment = async (appointmentId) => {
    if (window.confirm('Are you sure you want to delete this appointment?')) {
      try {
        await schedulerApi.deleteAppointment(appointmentId);
        setSnackbar({ open: true, message: 'Appointment deleted successfully', severity: 'success' });
        loadAppointments();
      } catch (err) {
        setError('Failed to delete appointment');
        console.error('Error deleting appointment:', err);
      }
    }
  };

  const handleOpenMedicalCoding = (appointment, sameTab = false) => {
    // Open Session Coding page with the session ID
    const medicalCodingUrl = `/medical-coding?sessionId=${appointment.id}`;
    if (sameTab) {
      // Navigate in the same tab
      navigate(medicalCodingUrl);
    } else {
      // Open in a new tab
      window.open(medicalCodingUrl, '_blank');
    }
  };

  // Da Vinci workflow handlers (temporary testing buttons)
  const handleCheckPARequirement = async () => {
    if (!appointmentDetails) return;

    setCrdLoading(true);
    setCrdResult(null);

    try {
      const response = await axios.post('/api/v1/crd/check', {
        patient_id: appointmentDetails.patient_id,
        payer_id: 'davinci_local',
        provider_id: appointmentDetails.doctor_id,
        service_type: appointmentDetails.service_type,
        appointment_id: appointmentDetails.id,
      });

      setCrdResult(response.data);
      setSnackbar({
        open: true,
        message: response.data.pa_required
          ? `PA Required: ${response.data.reason}`
          : 'No PA required',
        severity: response.data.pa_required ? 'warning' : 'success'
      });
    } catch (err) {
      setSnackbar({
        open: true,
        message: `CRD Error: ${err.response?.data?.detail || 'Failed to check PA requirement'}`,
        severity: 'error'
      });
      console.error('CRD Error:', err);
    } finally {
      setCrdLoading(false);
    }
  };

  const handleFetchQuestionnaire = async () => {
    if (!appointmentDetails) return;

    setDtrLoading(true);
    setDtrResult(null);

    try {
      const cptCodeMap = {
        'psychotherapy_45': '90834',
        'psychotherapy_60': '90837',
        'psychiatric_assessment': '90791',
      };
      const cptCode = cptCodeMap[appointmentDetails.service_type] || '90834';

      const response = await axios.post('/api/v1/dtr/prepopulate', {
        payer_id: 'davinci_local',
        service_code: cptCode,
        patient_id: appointmentDetails.patient_id,
        session_id: appointmentDetails.id,
      });

      setDtrResult(response.data);
      const itemCount = response.data.questionnaire_response?.item?.length || 0;
      setSnackbar({
        open: true,
        message: `Questionnaire fetched (${itemCount} items pre-populated)`,
        severity: 'success'
      });
    } catch (err) {
      setSnackbar({
        open: true,
        message: `DTR Error: ${err.response?.data?.detail || 'Failed to fetch questionnaire'}`,
        severity: 'error'
      });
      console.error('DTR Error:', err);
    } finally {
      setDtrLoading(false);
    }
  };

  const handleSubmitPriorAuth = async () => {
    if (!appointmentDetails) return;

    setPasLoading(true);
    setPasResult(null);

    try {
      const cptCodeMap = {
        'psychotherapy_45': '90834',
        'psychotherapy_60': '90837',
        'psychiatric_assessment': '90791',
      };
      const cptCode = cptCodeMap[appointmentDetails.service_type] || '90834';

      const response = await axios.post('/api/v1/prior-authorization/submit', {
        patient_id: appointmentDetails.patient_id,
        appointment_id: appointmentDetails.id,
        payer_id: 'davinci_local',
        service_codes: [cptCode],
        diagnosis_codes: ['F41.1'],
        questionnaire_response: dtrResult?.questionnaire_response || null,
      });

      setPasResult(response.data);
      const message = response.data.status === 'approved'
        ? `PA Approved! Auth #${response.data.authorization_number}`
        : `PA ${response.data.status}: ${response.data.denial_reason || 'See details'}`;

      setSnackbar({
        open: true,
        message,
        severity: response.data.status === 'approved' ? 'success' : 'warning'
      });
    } catch (err) {
      setSnackbar({
        open: true,
        message: `PAS Error: ${err.response?.data?.detail || 'Failed to submit PA'}`,
        severity: 'error'
      });
      console.error('PAS Error:', err);
    } finally {
      setPasLoading(false);
    }
  };

  const getEventStyle = (event) => {
    let style = {
      backgroundColor: '#1976d2',
      color: 'white',
      borderRadius: '4px',
      border: 'none',
    };

    if (event.is_telehealth) {
      style.backgroundColor = '#9c27b0';
    }

    if (event.is_coded) {
      style.backgroundColor = '#2e7d32';
    }

    if (event.pre_auth_info?.is_expired) {
      style.backgroundColor = '#d32f2f';
    }

    return style;
  };

  const CustomEvent = ({ event }) => {
    const preAuthInfo = event.pre_auth_info;
    const remainingSessions = preAuthInfo?.remaining_sessions;
    const approvedSessions = preAuthInfo?.approved_sessions;
    const isLowOnSessions = remainingSessions <= 2;

    const preAuthStyle = {
      fontSize: '10px',
      opacity: 0.9,
      marginTop: '3px',
    };

    if (isLowOnSessions) {
      preAuthStyle.color = '#ffcdd2';
      preAuthStyle.fontWeight = 'bold';
    } else if (preAuthInfo?.is_expired) {
      preAuthStyle.color = '#ffcdd2';
    }


    return (
      <div>
        <div style={{ fontWeight: 'bold', fontSize: '12px' }}>
          {event.patient_name || 'Unknown Patient'}
          {event.is_telehealth && ' (Telehealth)'}
        </div>
        <div style={{ fontSize: '10px', opacity: 0.8 }}>
          {event.service_type.replace('_', ' ').toUpperCase()}
        </div>
        {preAuthInfo && (
          <div style={preAuthStyle}>
            <Info sx={{ fontSize: '11px', verticalAlign: 'middle', mr: 0.5 }} />
            {isLowOnSessions && '⚠️ '}
            Pre-Auth: {remainingSessions}/{approvedSessions} remaining
          </div>
        )}
      </div>
    );
  };

  const CustomToolbar = (toolbar) => {
    const getTitle = () => {
      if (toolbar.view === 'day') {
        return moment(toolbar.date).format('dddd, MMMM D, YYYY');
      }
      if (toolbar.view === 'week') {
        const start = moment(toolbar.date).startOf('week').format('MMM D');
        const end = moment(toolbar.date).endOf('week').format('MMM D, YYYY');
        return `${start} - ${end}`;
      }
      if (toolbar.view === 'month') {
        return moment(toolbar.date).format('MMMM YYYY');
      }
    };

    return (
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2, p: 1, borderRadius: 1 }}>
        <Box>
          <IconButton onClick={() => toolbar.onNavigate('PREV')}>
            <ChevronLeft />
          </IconButton>
          <IconButton onClick={() => toolbar.onNavigate('NEXT')}>
            <ChevronRight />
          </IconButton>
        </Box>
        <Typography variant="h6">
          {getTitle()}
        </Typography>
        <ToggleButtonGroup
          value={toolbar.view}
          exclusive
          onChange={(e, newView) => { if (newView) toolbar.onView(newView) }}
          aria-label="date range"
        >
          <ToggleButton value="day" aria-label="day view">Day</ToggleButton>
          <ToggleButton value="week" aria-label="week view">Week</ToggleButton>
          <ToggleButton value="month" aria-label="month view">Month</ToggleButton>
        </ToggleButtonGroup>
      </Box>
    );
  };

  const eventPropGetter = (event) => ({
    style: getEventStyle(event),
  });

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h4" component="h1">
            <CalendarToday sx={{ mr: 1, verticalAlign: 'middle' }} />
            Appointments
          </Typography>
          <Box>
            <ToggleButtonGroup
              value={viewMode}
              exclusive
              onChange={(e, newView) => { if (newView) setViewMode(newView) }}
              aria-label="view mode"
            >
              <ToggleButton value="calendar" aria-label="calendar view">
                <ViewModule />
              </ToggleButton>
              <ToggleButton value="list" aria-label="list view">
                <ViewList />
              </ToggleButton>
            </ToggleButtonGroup>
            <Fab
              sx={{ ml: 2 }}
              color="primary"
              aria-label="add appointment"
              onClick={handleOpenNewAppointment}
              data-testid="new-appointment-btn"
            >
              <Add />
            </Fab>
          </Box>
        </Box>

        {conflicts.length > 0 && (
          <Alert severity="warning" sx={{ mb: 2 }}>
            <Typography variant="subtitle2">Schedule Conflicts Detected:</Typography>
            {conflicts.map((conflict, index) => (
              <Typography key={index} variant="body2">
                • {conflict.reason}
              </Typography>
            ))}
          </Alert>
        )}

        {/* Search and Filters */}
        <Paper sx={{ p: 2, mb: 3 }}>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                size="small"
                placeholder="Search by patient, doctor, service type, or notes..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <Search />
                    </InputAdornment>
                  ),
                }}
              />
            </Grid>

            <Grid item xs={12} md={4}>
              <FormControl fullWidth size="small">
                <InputLabel>Pre-Authorization Status</InputLabel>
                <Select
                  value={preAuthFilter}
                  onChange={(e) => setPreAuthFilter(e.target.value)}
                  label="Pre-Authorization Status"
                >
                  <MenuItem value="all">All Appointments</MenuItem>
                  <MenuItem value="needed">Pre-Auth Needed</MenuItem>
                  <MenuItem value="expired">Pre-Auth Expired</MenuItem>
                  <MenuItem value="low_sessions">Low Sessions (≤2)</MenuItem>
                  <MenuItem value="active">Active Pre-Auth</MenuItem>
                </Select>
              </FormControl>
            </Grid>

            <Grid item xs={12} md={2}>
              <Typography variant="caption" color="textSecondary">
                {filteredAppointments.length} of {appointments.length}
              </Typography>
            </Grid>
          </Grid>
        </Paper>

        {loading ? (
          <LoadingSpinner size={40} message="Loading appointments..." fullHeight={true} />
        ) : viewMode === 'calendar' ? (
          <Box sx={{ height: '600px' }}>
            <BigCalendar
              localizer={localizer}
                events={filteredAppointments.map(apt => {
                  const startMoment = moment(`${apt.session_date} ${apt.session_time}`, 'YYYY-MM-DD HH:mm');
                  const endMoment = startMoment.clone().add(apt.duration, 'minutes');
                  return {
                    id: apt.id,
                    title: apt.patient_name,
                    start: startMoment.toDate(),
                    end: endMoment.toDate(),
                    ...apt,
                  };
                })}
              startAccessor="start"
              endAccessor="end"
              view={view}
              onView={handleViewChange}
              date={selectedDate}
              onNavigate={handleDateChange}
              onSelectEvent={handleSelectEvent}
              onSelectSlot={handleSelectSlot}
              selectable
              step={15}
              timeslots={4}
              components={{
                event: CustomEvent,
                toolbar: CustomToolbar,
              }}
              eventPropGetter={eventPropGetter}
              style={{ height: '100%' }}
            />
          </Box>
        ) : (
          <AppointmentListView
                appointments={filteredAppointments}
            selectedDate={selectedDate}
            onDateChange={setSelectedDate}
                dateRange={view}
                onDateRangeChange={setView}
            onAppointmentSelect={handleSelectEvent}
          />
        )}

        {/* Appointment Details Dialog */}
        <Dialog
          open={!!appointmentDetails}
          onClose={() => {
            setAppointmentDetails(null);
            setCrdResult(null);
            setDtrResult(null);
            setPasResult(null);
          }}
          maxWidth="md"
          fullWidth
        >
          <DialogTitle>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              Appointment Details
              <Box>
                <IconButton
                  onClick={() => handleEditAppointment(appointmentDetails)}
                  color="primary"
                  data-testid="edit-appointment-btn"
                >
                  <Edit />
                </IconButton>
                <IconButton
                  onClick={() => handleDeleteAppointment(appointmentDetails?.id)}
                  color="error"
                  data-testid="delete-appointment-btn"
                >
                  <Delete />
                </IconButton>
              </Box>
            </Box>
          </DialogTitle>
          <DialogContent>
            {appointmentDetails && (
              <Grid container spacing={2} sx={{ mt: 1 }}>
                <Grid item xs={12} sm={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Patient
                  </Typography>
                  <Typography variant="body1">
                    {appointmentDetails.patient_name}
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Doctor
                  </Typography>
                  <Typography variant="body1">
                    {appointmentDetails.doctor_name}
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Date & Time
                  </Typography>
                  <Typography variant="body1">
                    {moment(`${appointmentDetails.session_date}T${appointmentDetails.session_time}`).format('MMMM Do YYYY, h:mm A')}
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Duration
                  </Typography>
                  <Typography variant="body1">
                    {appointmentDetails.duration} minutes
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Service Type
                  </Typography>
                  <Typography variant="body1">
                    {appointmentDetails.service_type.replace('_', ' ').toUpperCase()}
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Telehealth
                  </Typography>
                  <Typography variant="body1">
                    {appointmentDetails.is_telehealth ? 'Yes' : 'No'}
                  </Typography>
                </Grid>
                {appointmentDetails.pre_auth_info && (
                  <Grid item xs={12}>
                    <Card sx={{ mt: 2 }}>
                      <CardContent>
                        <Typography variant="h6" gutterBottom>
                          <Info sx={{ mr: 1, verticalAlign: 'middle' }} />
                          Pre-Authorization Info
                        </Typography>
                        <Grid container spacing={2}>
                          <Grid item xs={12} sm={6}>
                            <Typography variant="subtitle2" color="textSecondary">
                              Auth Number
                            </Typography>
                            <Typography variant="body1">
                              {appointmentDetails.pre_auth_info.auth_number}
                            </Typography>
                          </Grid>
                          <Grid item xs={12} sm={6}>
                            <Typography variant="subtitle2" color="textSecondary">
                              Sessions Remaining
                            </Typography>
                            <Typography variant="body1">
                              {appointmentDetails.pre_auth_info.remaining_sessions} / {appointmentDetails.pre_auth_info.approved_sessions}
                            </Typography>
                          </Grid>
                          <Grid item xs={12} sm={6}>
                            <Typography variant="subtitle2" color="textSecondary">
                              Valid Until
                            </Typography>
                            <Typography variant="body1">
                              {moment(appointmentDetails.pre_auth_info.end_date).format('MMM Do YYYY')}
                            </Typography>
                          </Grid>
                          <Grid item xs={12} sm={6}>
                            <Typography variant="subtitle2" color="textSecondary">
                              Payer
                            </Typography>
                            <Typography variant="body1">
                              {appointmentDetails.pre_auth_info.payer_name}
                            </Typography>
                          </Grid>
                        </Grid>
                        {appointmentDetails.pre_auth_info.remaining_sessions <= 2 && (
                          <Alert severity="warning" sx={{ mt: 2 }}>
                            Only {appointmentDetails.pre_auth_info.remaining_sessions} sessions remaining
                          </Alert>
                        )}
                      </CardContent>
                    </Card>
                  </Grid>
                )}

                {/* Da Vinci Prior Authorization Workflow (Testing) */}
                <Grid item xs={12}>
                  <Card sx={{ mt: 2, bgcolor: '#f5f5f5' }}>
                    <CardContent>
                      <Typography variant="h6" gutterBottom>
                        Prior Authorization Workflow (Testing)
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', mb: 2 }}>
                        <Button
                          variant="outlined"
                          onClick={handleCheckPARequirement}
                          disabled={crdLoading}
                          startIcon={crdLoading ? <CircularProgress size={20} /> : null}
                        >
                          1. Check PA Requirement (CRD)
                        </Button>
                        <Button
                          variant="outlined"
                          onClick={handleFetchQuestionnaire}
                          disabled={dtrLoading}
                          startIcon={dtrLoading ? <CircularProgress size={20} /> : null}
                        >
                          2. Fetch Questionnaire (DTR)
                        </Button>
                        <Button
                          variant="outlined"
                          onClick={handleSubmitPriorAuth}
                          disabled={pasLoading}
                          startIcon={pasLoading ? <CircularProgress size={20} /> : null}
                        >
                          3. Submit PA (PAS)
                        </Button>
                      </Box>

                      {/* CRD Result */}
                      {crdResult && (
                        <Alert severity={crdResult.pa_required ? 'warning' : 'success'} sx={{ mb: 1 }}>
                          <strong>CRD:</strong> {crdResult.pa_required ? 'PA Required' : 'No PA Required'}
                          {crdResult.reason && ` - ${crdResult.reason}`}
                        </Alert>
                      )}

                      {/* DTR Result */}
                      {dtrResult && (
                        <Alert severity="info" sx={{ mb: 1 }}>
                          <strong>DTR:</strong> Questionnaire fetched with {dtrResult.questionnaire_response?.item?.length || 0} items
                        </Alert>
                      )}

                      {/* PAS Result */}
                      {pasResult && (
                        <Alert severity={pasResult.status === 'approved' ? 'success' : 'warning'}>
                          <strong>PAS:</strong> {pasResult.status.toUpperCase()}
                          {pasResult.authorization_number && ` - Auth #${pasResult.authorization_number}`}
                          {pasResult.denial_reason && ` - ${pasResult.denial_reason}`}
                        </Alert>
                      )}
                    </CardContent>
                  </Card>
                </Grid>
              </Grid>
            )}
          </DialogContent>
          <DialogActions sx={{ justifyContent: 'space-between' }}>
            <Button onClick={() => setAppointmentDetails(null)}>
              Close
            </Button>
            <Box>
              <Button
                onClick={() => handleOpenMedicalCoding(appointmentDetails, true)}
                variant="text"
                startIcon={<Code />}
                data-testid="medical-coding-same-tab-btn"
                sx={{ mr: 1 }}
              >
                Go to Session
              </Button>
            </Box>
          </DialogActions>
        </Dialog>

        {/* Appointment Form Dialog */}
        <Dialog
          open={appointmentDialog}
          onClose={handleCloseAppointmentDialog}
          maxWidth="sm"
          fullWidth
        >
          <DialogTitle>
            {editingAppointment ? 'Edit Appointment' : 'New Appointment'}
          </DialogTitle>
          <DialogContent>
            <Box sx={{ pt: 2 }}>
              <Grid container spacing={2}>
                <Grid item xs={12}>
                  <FormControl fullWidth>
                    <InputLabel>Patient</InputLabel>
                    <Select
                      value={formData.patient_id}
                      onChange={(e) => handleFormChange('patient_id', e.target.value)}
                      data-testid="patient-select"
                    >
                      {patients.map((patient) => (
                        <MenuItem key={patient.id} value={patient.id}>
                          {patient.demographics?.first_name} {patient.demographics?.last_name}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12}>
                  <FormControl fullWidth>
                    <InputLabel>Doctor</InputLabel>
                    <Select
                      value={formData.doctor_id}
                      onChange={(e) => handleFormChange('doctor_id', e.target.value)}
                      data-testid="doctor-select"
                    >
                      {users.filter(user => user.role === 'doctor').map((user) => (
                        <MenuItem key={user.id} value={user.id}>
                          {user.full_name}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Date"
                    type="date"
                    value={formData.session_date}
                    onChange={(e) => handleFormChange('session_date', e.target.value)}
                    InputLabelProps={{ shrink: true }}
                    data-testid="appointment-date"
                  />
                </Grid>
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Time"
                    type="time"
                    value={formData.session_time}
                    onChange={(e) => handleFormChange('session_time', e.target.value)}
                    InputLabelProps={{ shrink: true }}
                    data-testid="appointment-time"
                  />
                </Grid>
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    label="Duration (minutes)"
                    type="number"
                    value={formData.duration}
                    onChange={(e) => handleFormChange('duration', parseInt(e.target.value))}
                    data-testid="appointment-duration"
                  />
                </Grid>
                <Grid item xs={12} sm={6}>
                  <TextField
                    fullWidth
                    select
                    label="Service Type"
                    value={formData.service_type || ''}
                    onChange={(e) => handleFormChange('service_type', e.target.value)}
                    data-testid="service-type"
                    InputLabelProps={{ shrink: true }}
                    SelectProps={{
                      displayEmpty: true,
                      renderValue: (value) => {
                        if (!value) return '';
                        const selected = serviceTypes.find(st => st.value === value);
                        return selected ? selected.label : value;
                      }
                    }}
                  >
                    {serviceTypes.map((serviceType) => (
                      <MenuItem key={serviceType.value} value={serviceType.value}>
                        {serviceType.label}
                      </MenuItem>
                    ))}
                  </TextField>
                </Grid>
                <Grid item xs={12}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={formData.is_telehealth}
                        onChange={(e) => handleFormChange('is_telehealth', e.target.checked)}
                        data-testid="is-telehealth"
                      />
                    }
                    label="Telehealth Session"
                  />
                </Grid>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Notes"
                    multiline
                    rows={3}
                    value={formData.notes}
                    onChange={(e) => handleFormChange('notes', e.target.value)}
                    data-testid="appointment-notes"
                  />
                </Grid>
              </Grid>
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={handleCloseAppointmentDialog}>
              Cancel
            </Button>
            <Button
              onClick={handleSubmit}
              variant="contained"
              disabled={loading}
              data-testid="save-appointment-btn"
            >
              {editingAppointment ? 'Update' : 'Create'} Appointment
            </Button>
          </DialogActions>
        </Dialog>

        {/* Snackbar for notifications */}
        <Snackbar
          open={snackbar.open}
          autoHideDuration={6000}
          onClose={() => setSnackbar(prev => ({ ...prev, open: false }))}
        >
          <Alert
            onClose={() => setSnackbar(prev => ({ ...prev, open: false }))}
            severity={snackbar.severity}
            sx={{ width: '100%' }}
          >
            {snackbar.message}
          </Alert>
        </Snackbar>

        {/* Error Snackbar */}
        <Snackbar
          open={!!error}
          autoHideDuration={6000}
          onClose={() => setError(null)}
        >
          <Alert
            onClose={() => setError(null)}
            severity="error"
            sx={{ width: '100%' }}
          >
            {error}
          </Alert>
        </Snackbar>
      </Paper>
    </Container>
  );
};

export default Schedule;