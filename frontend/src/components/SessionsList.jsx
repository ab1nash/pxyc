import React, { useState, useMemo } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  CircularProgress,
  TextField,
  InputAdornment,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Paper,
  ToggleButtonGroup,
  ToggleButton,
} from '@mui/material';
import {
  Code,
  Search,
  ErrorOutline,
} from '@mui/icons-material';

const SessionsList = ({ 
  sessions = [], 
  loading = false, 
  refreshing = false,
  onSessionSelect, 
  searchParams 
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [codingFilter, setCodingFilter] = useState('all');

  const getDocumentationStatus = (session) => {
    // Calculate documentation completeness based on 8 sections (same as dialog)
    let completed = 0;
    const total = 8;

    // Try to parse composite note if available
    let compositeNote = null;
    try {
      if (session.notes && typeof session.notes === 'string') {
        const parsed = JSON.parse(session.notes);
        compositeNote = parsed.composite_note;
      }
    } catch (e) {
      // Not JSON, treat as plain notes
    }

    // Section 1: Audio Dictation (optional)
    if (compositeNote?.audio_transcript) completed++;

    // Section 2: Interventions & Progress (required)
    const hasInterventions = (compositeNote?.interventions_used && compositeNote.interventions_used.length > 0) ||
      (session.interventions_used && session.interventions_used.length > 0);
    const hasProgress = compositeNote?.progress_toward_goals || session.progress_toward_goals;
    if (hasInterventions && hasProgress) completed++;

    // Section 3: Risk Assessment (required)
    const hasRisk = compositeNote?.risk_assessment?.suicidal_ideation_status &&
      compositeNote?.risk_assessment?.si_overall_risk;
    if (hasRisk) completed++;

    // Section 4: Mental Status Exam (optional)
    const hasMSE = compositeNote?.mental_status_exam &&
      Object.keys(compositeNote.mental_status_exam).length > 5;
    if (hasMSE) completed++;

    // Section 5: Assessment (required)
    if (session.assessment && session.diagnosis) completed++;

    // Section 6: Treatment Plan (optional)
    if (session.treatment_plan) completed++;

    // Section 7: Codes (optional)
    if (session.cpt_code || (session.cpt_codes && session.cpt_codes.length > 0)) completed++;

    // Section 8: Notes (optional)
    const hasNotes = (session.notes && session.notes.trim() && !compositeNote) ||
      compositeNote?.legacy_notes;
    if (hasNotes) completed++;

    let percentage = Math.round((completed / total) * 100);

    // Round up to even percentage
    if (percentage % 2 !== 0) {
      percentage += 1;
    }

    // Determine color based on percentage
    let color = 'error';
    if (percentage === 100) {
      color = 'success';
    } else if (percentage >= 60) {
      color = 'info';
    } else if (percentage >= 20) {
      color = 'warning';
    }

    return { percentage, color };
  };

  const getCodingStatus = (session) => {
    // Check for CPT code
    const hasCptCode = !!(session.cpt_code && session.cpt_code.trim()) ||
      !!(session.cpt_codes && session.cpt_codes.length > 0);

    // Check for diagnosis (must not be empty string)
    const hasDiagnosis = !!(session.diagnosis && session.diagnosis.trim());

    if (hasCptCode && hasDiagnosis) {
      return {
        label: 'Coded',
        color: 'success',
        icon: <Code />
      };
    } else if (hasCptCode && !hasDiagnosis) {
      return {
        label: 'CPT Only',
        color: 'warning',
        icon: <Code />
      };
    } else if (!hasCptCode && hasDiagnosis) {
      return {
        label: 'Diagnosis Only',
        color: 'warning',
        icon: <Code />
      };
    } else {
      return {
        label: 'Not Coded',
        color: 'default',
        icon: <ErrorOutline />
      };
    }
  };

  // Filter and search sessions
  const filteredSessions = useMemo(() => {
    let filtered = [...sessions];

    // Search filter
    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(session =>
        session.patient_name?.toLowerCase().includes(query) ||
        session.diagnosis?.toLowerCase().includes(query) ||
        session.assessment?.toLowerCase().includes(query) ||
        session.cpt_code?.toLowerCase().includes(query)
      );
    }

    // Status filter
    if (statusFilter !== 'all') {
      filtered = filtered.filter(session => {
        const docStatus = getDocumentationStatus(session);
        const percentage = docStatus.percentage;

        if (statusFilter === 'complete') return percentage === 100;
        if (statusFilter === 'mostly_complete') return percentage >= 60 && percentage < 100;
        if (statusFilter === 'partial') return percentage >= 20 && percentage < 60;
        if (statusFilter === 'incomplete') return percentage < 20;
        return true;
      });
    }

    // Coding filter
    if (codingFilter !== 'all') {
      filtered = filtered.filter(session => {
        const codingStatus = getCodingStatus(session);
        if (codingFilter === 'coded') return codingStatus.label === 'Coded';
        if (codingFilter === 'partial') return codingStatus.label === 'Partial Codes';
        if (codingFilter === 'not_coded') return codingStatus.label === 'Not Coded';
        return true;
      });
    }

    return filtered;
  }, [sessions, searchQuery, statusFilter, codingFilter]);

  if (loading) {
    return (
      <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', py: 4 }}>
        <CircularProgress size={40} sx={{ mb: 2 }} />
        <Typography variant="body1" color="textSecondary">
          Loading sessions...
        </Typography>
      </Box>
    );
  }

  if (sessions.length === 0) {
    return (
      <Box sx={{ textAlign: 'center', py: 4 }}>
        <Typography variant="h6" color="textSecondary" gutterBottom>
          No sessions found
        </Typography>
        <Typography variant="body2" color="textSecondary">
          Sessions will appear here once they are created in the Schedule page.
        </Typography>
        {searchParams.get('sessionId') && (
          <Typography variant="body2" color="error" sx={{ mt: 2 }}>
            Looking for session ID: {searchParams.get('sessionId')}
          </Typography>
        )}
      </Box>
    );
  }

  return (
    <Box sx={{ position: 'relative' }}>
      {/* Search and Filters */}
      <Paper sx={{ p: 2, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} md={5}>
            <TextField
              fullWidth
              size="small"
              placeholder="Search by patient name, diagnosis, or CPT code..."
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

          <Grid item xs={12} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel>Documentation Status</InputLabel>
              <Select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                label="Documentation Status"
              >
                <MenuItem value="all">All Statuses</MenuItem>
                <MenuItem value="complete">Complete</MenuItem>
                <MenuItem value="mostly_complete">Mostly Complete</MenuItem>
                <MenuItem value="partial">Partial</MenuItem>
                <MenuItem value="incomplete">Incomplete</MenuItem>
              </Select>
            </FormControl>
          </Grid>

          <Grid item xs={12} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel>Coding Status</InputLabel>
              <Select
                value={codingFilter}
                onChange={(e) => setCodingFilter(e.target.value)}
                label="Coding Status"
              >
                <MenuItem value="all">All Codes</MenuItem>
                <MenuItem value="coded">Fully Coded</MenuItem>
                <MenuItem value="partial">Partial Codes</MenuItem>
                <MenuItem value="not_coded">Not Coded</MenuItem>
              </Select>
            </FormControl>
          </Grid>

          <Grid item xs={12} md={1}>
            <Typography variant="caption" color="textSecondary">
              {filteredSessions.length} of {sessions.length}
            </Typography>
          </Grid>
        </Grid>
      </Paper>

      {refreshing && (
        <Box
          sx={{
            position: 'absolute',
            top: 0,
            right: 0,
            zIndex: 10,
            display: 'flex',
            alignItems: 'center',
            gap: 1,
            p: 1,
            backgroundColor: 'background.paper',
            borderRadius: 1,
            boxShadow: 1,
          }}
        >
          <CircularProgress size={16} />
          <Typography variant="caption" color="textSecondary">
            Updating...
          </Typography>
        </Box>
      )}

      {filteredSessions.length === 0 ? (
        <Box sx={{ textAlign: 'center', py: 4 }}>
          <Typography variant="h6" color="textSecondary" gutterBottom>
            No sessions match your filters
          </Typography>
          <Typography variant="body2" color="textSecondary">
            Try adjusting your search or filter criteria
          </Typography>
        </Box>
      ) : (
          <Grid container spacing={3}>
            {filteredSessions.map((session) => {
              if (!session || !session.id) {
                console.warn('Invalid session data:', session);
                return null;
              }

              const docStatus = getDocumentationStatus(session);
              const codingStatus = getCodingStatus(session);

              return (
                <Grid item xs={12} md={6} lg={4} key={session.id}>
                  <Card
                    sx={{
                      height: '100%',
                      cursor: 'pointer',
                      opacity: refreshing ? 0.7 : 1,
                      transition: 'all 0.2s ease',
                      border: '2px solid transparent',
                      '&:hover': {
                        boxShadow: 6,
                        borderColor: 'primary.main',
                        transform: 'translateY(-2px)'
                      }
                    }}
                    onClick={() => onSessionSelect(session)}
                  >
                    <CardContent>
                      {/* Header with Patient Name */}
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="h6" component="div" gutterBottom>
                          {session.patient_name}
                        </Typography>
                        <Typography variant="body2" color="textSecondary">
                          {new Date(session.session_date).toLocaleString()}
                        </Typography>
                      </Box>

                      {/* Session Info */}
                      <Typography variant="body2" color="textSecondary" gutterBottom>
                        {session.service_type?.replace('_', ' ').toUpperCase() || 'Individual Therapy'} • {session.duration} min
                    </Typography>

                      {/* Status Chips Row */}
                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mt: 2, mb: 1, alignItems: 'center' }}>
                        {/* Documentation Status - Show percentage only */}
                        <Chip
                          label={`${docStatus.percentage}%`}
                          color={docStatus.color}
                          size="small"
                          variant="outlined"
                        />

                        {/* Coding Status */}
                        <Chip
                          icon={codingStatus.icon}
                          label={codingStatus.label}
                          color={codingStatus.color}
                          size="small"
                          variant="outlined"
                        />

                        {/* Telehealth */}
                        {session.is_telehealth && (
                          <Chip 
                            label="Telehealth"
                            size="small" 
                            color="secondary"
                            variant="outlined"
                          />
                        )}
                      </Box>

                      {/* CPT Code if present */}
                      {(session.cpt_code || (session.cpt_codes && session.cpt_codes.length > 0)) && (
                        <Box sx={{ mt: 1, pt: 1, borderTop: '1px solid', borderColor: 'divider' }}>
                          <Typography variant="caption" color="textSecondary" display="block">
                            CPT Code
                          </Typography>
                          <Typography variant="body2" fontWeight="bold">
                            {session.cpt_code || session.cpt_codes?.join(', ')}
                          </Typography>
                        </Box>
                      )}

                      {/* Diagnosis if present */}
                      {session.diagnosis && (
                        <Box sx={{ mt: 1 }}>
                          <Typography variant="caption" color="textSecondary" display="block">
                            Diagnosis
                          </Typography>
                          <Typography variant="body2" sx={{
                            overflow: 'hidden',
                            textOverflow: 'ellipsis',
                            display: '-webkit-box',
                            WebkitLineClamp: 1,
                            WebkitBoxOrient: 'vertical',
                          }}>
                            {session.diagnosis}
                          </Typography>
                        </Box>
                      )}
                    </CardContent>
                  </Card>
                </Grid>
              );
            })}
          </Grid>
      )}
    </Box>
  );
};

export default React.memo(SessionsList);
