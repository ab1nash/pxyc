import React from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  CircularProgress,
} from '@mui/material';
import { CheckCircle, Warning, Code } from '@mui/icons-material';

const SessionsList = ({ 
  sessions = [], 
  loading = false, 
  onSessionSelect, 
  searchParams 
}) => {
  const getSessionStatus = (session) => {
    if (session.is_ready_for_claim) {
      return { status: 'Ready for Claim', color: 'success', icon: <CheckCircle /> };
    } else if (session.is_coded) {
      return { status: 'Coded', color: 'info', icon: <Code /> };
    } else {
      return { status: 'Needs Documentation', color: 'warning', icon: <Warning /> };
    }
  };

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
    <Grid container spacing={3}>
      {sessions.map((session) => {
        if (!session || !session.id) {
          console.warn('Invalid session data:', session);
          return null;
        }
        const status = getSessionStatus(session);
        return (
          <Grid item xs={12} md={6} lg={4} key={session.id}>
            <Card
              sx={{
                height: '100%',
                cursor: 'pointer',
                '&:hover': { boxShadow: 4 }
              }}
              onClick={() => onSessionSelect(session)}
            >
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
                  <Typography variant="h6" component="div">
                    {session.patient_name}
                  </Typography>
                  <Chip
                    icon={status.icon}
                    label={status.status}
                    color={status.color}
                    size="small"
                  />
                </Box>

                <Typography variant="body2" color="textSecondary" gutterBottom>
                  {new Date(session.session_date).toLocaleString()}
                </Typography>

                <Typography variant="body2" color="textSecondary" gutterBottom>
                  {session.service_type.replace('_', ' ').toUpperCase()} • {session.duration} minutes
                </Typography>

                {session.is_telehealth && (
                  <Chip label="Telehealth" size="small" color="secondary" sx={{ mt: 1 }} />
                )}

                {session.cpt_codes && session.cpt_codes.length > 0 && (
                  <Box sx={{ mt: 1 }}>
                    <Typography variant="body2" color="textSecondary">
                      CPT: {session.cpt_codes.join(', ')}
                    </Typography>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Grid>
        );
      })}
    </Grid>
  );
};

export default React.memo(SessionsList);
