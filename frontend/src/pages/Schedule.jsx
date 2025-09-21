import React, { useState, useEffect } from 'react';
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
} from '@mui/icons-material';
import { Calendar as BigCalendar, momentLocalizer } from 'react-big-calendar';
import moment from 'moment';
import 'react-big-calendar/lib/css/react-big-calendar.css';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { fetchPatients } from '../store/slices/patientSlice';
import { fetchUsers } from '../store/slices/userSlice';
import { schedulerApi, enumsApi } from '../services/api';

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

  const sortedAppointments = [...appointments].sort((a, b) => {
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

  const [appointments, setAppointments] = useState([]);
  const [serviceTypes, setServiceTypes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [view, setView] = useState('week');
  const [viewMode, setViewMode] = useState('calendar');
  const [listDateRange, setListDateRange] = useState('day');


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

  // Load initial data
  useEffect(() => {
    dispatch(fetchPatients('default_clinic'));
    dispatch(fetchUsers('default_clinic'));
    loadServiceTypes();
  }, [dispatch]);

  useEffect(() => {
    loadAppointments();
  }, [selectedDate, viewMode, listDateRange]);

  const loadServiceTypes = async () => {
    try {
      const response = await enumsApi.getServiceTypes();
      setServiceTypes(response.data.service_types || []);
    } catch (err) {
      console.error('Error loading service types:', err);
    }
  };

  const loadAppointments = async () => {
    try {
      setLoading(true);

      let startDate, endDate;
      if (viewMode === 'list') {
        startDate = moment(selectedDate).startOf(listDateRange).format('YYYY-MM-DD');
        endDate = moment(selectedDate).endOf(listDateRange).format('YYYY-MM-DD');
      } else {
        startDate = moment(selectedDate).startOf('month').format('YYYY-MM-DD');
        endDate = moment(selectedDate).endOf('month').format('YYYY-MM-DD');
      }


      const response = await schedulerApi.getAppointments({ start_date: startDate, end_date: endDate });
      setAppointments(response.data.appointments || []);
      setConflicts(response.data.conflicts || []);
    } catch (err) {
      setError('Failed to load appointments');
      console.error('Error loading appointments:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDateChange = (date) => {
    setSelectedDate(date);
  };

  const handleViewChange = (newView) => {
    setView(newView);
  };

  const handleSelectEvent = (event) => {
    setAppointmentDetails(event);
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
      setFormData({
        patient_id: '',
        doctor_id: '',
        session_date: '',
        session_time: '',
        duration: 50,
        service_type: serviceTypes.length > 0 ? serviceTypes[0].value : '',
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
    // Open Medical Coding page with the session ID
    const medicalCodingUrl = `/medical-coding?sessionId=${appointment.id}`;
    if (sameTab) {
      // Navigate in the same tab
      navigate(medicalCodingUrl);
    } else {
      // Open in a new tab
      window.open(medicalCodingUrl, '_blank');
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

  const CustomToolbar = (toolbar) => (
    <Box sx={{ p: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <Typography variant="h6">
        {moment(toolbar.date).format('MMMM YYYY')}
      </Typography>
      <Box>
        <Button
          variant={toolbar.view === 'month' ? 'contained' : 'outlined'}
          size="small"
          onClick={() => toolbar.onView('month')}
          sx={{ mr: 1 }}
        >
          Month
        </Button>
        <Button
          variant={toolbar.view === 'week' ? 'contained' : 'outlined'}
          size="small"
          onClick={() => toolbar.onView('week')}
          sx={{ mr: 1 }}
        >
          Week
        </Button>
        <Button
          variant={toolbar.view === 'day' ? 'contained' : 'outlined'}
          size="small"
          onClick={() => toolbar.onView('day')}
          sx={{ mr: 1 }}
        >
          Day
        </Button>
        <Button
          variant="outlined"
          size="small"
          onClick={() => toolbar.onNavigate('PREV')}
          sx={{ mr: 1 }}
        >
          Previous
        </Button>
        <Button
          variant="outlined"
          size="small"
          onClick={() => toolbar.onNavigate('NEXT')}
        >
          Next
        </Button>
      </Box>
    </Box>
  );

  const eventPropGetter = (event) => ({
    style: getEventStyle(event),
  });

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h4" component="h1">
            <CalendarToday sx={{ mr: 1, verticalAlign: 'middle' }} />
            Schedule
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
              onClick={() => setAppointmentDialog(true)}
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

        {viewMode === 'calendar' ? (
          <Box sx={{ height: '600px' }}>
            <BigCalendar
              localizer={localizer}
              events={appointments.map(apt => ({
                id: apt.id,
                title: apt.patient_name,
                start: new Date(`${apt.session_date}T${apt.session_time}`),
                end: new Date(new Date(`${apt.session_date}T${apt.session_time}`).getTime() + (apt.duration * 60000)),
                ...apt,
              }))}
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
            appointments={appointments}
            selectedDate={selectedDate}
            onDateChange={setSelectedDate}
            dateRange={listDateRange}
            onDateRangeChange={setListDateRange}
            onAppointmentSelect={handleSelectEvent}
          />
        )}

        {/* Appointment Details Dialog */}
        <Dialog
          open={!!appointmentDetails}
          onClose={() => setAppointmentDetails(null)}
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
                            <Warning sx={{ mr: 1 }} />
                            Only {appointmentDetails.pre_auth_info.remaining_sessions} sessions remaining!
                          </Alert>
                        )}
                      </CardContent>
                    </Card>
                  </Grid>
                )}
                {appointmentDetails.notes && (
                  <Grid item xs={12}>
                    <Typography variant="subtitle2" color="textSecondary">
                      Notes
                    </Typography>
                    <Typography variant="body1">
                      {appointmentDetails.notes}
                    </Typography>
                  </Grid>
                )}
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
                Medical Coding (Same Tab)
              </Button>
              <Button
                onClick={() => handleOpenMedicalCoding(appointmentDetails, false)}
                variant="text"
                startIcon={<Code />}
                data-testid="medical-coding-new-tab-btn"
              >
                Medical Coding (New Tab)
              </Button>
            </Box>
          </DialogActions>
        </Dialog>

        {/* Appointment Form Dialog */}
        <Dialog
          open={appointmentDialog}
          onClose={() => setAppointmentDialog(false)}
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
                  <FormControl fullWidth>
                    <InputLabel>Service Type</InputLabel>
                    <Select
                      value={formData.service_type.toLowerCase()}
                      onChange={(e) => handleFormChange('service_type', e.target.value.toUpperCase())}
                      data-testid="service-type"
                    >
                      {serviceTypes.map((serviceType) => (
                        <MenuItem key={serviceType.value} value={serviceType.value}>
                          {serviceType.label}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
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
            <Button onClick={() => setAppointmentDialog(false)}>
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