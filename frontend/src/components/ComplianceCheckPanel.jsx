import React from 'react';
import {
  Box,
  Paper,
  Typography,
  Chip,
  Alert,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
  Button,
  CircularProgress,
} from '@mui/material';
import {
  CheckCircle,
  Warning,
  Info,
  Error as ErrorIcon,
  LocalOffer,
  LocationOn,
  AutoAwesome,
} from '@mui/icons-material';
import AIBadge from './AIBadge';

const ComplianceCheckPanel = ({ result, loading, onRecheck }) => {
  if (loading) {
    return (
      <Paper elevation={2} sx={{ p: 3, my: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 2 }}>
          <CircularProgress size={24} />
          <Typography>Checking compliance...</Typography>
        </Box>
      </Paper>
    );
  }

  if (!result) {
    return null;
  }

  const getAlertSeverity = (level) => {
    switch (level) {
      case 'error':
        return 'error';
      case 'warning':
        return 'warning';
      case 'info':
        return 'info';
      default:
        return 'info';
    }
  };

  const getAlertIcon = (level) => {
    switch (level) {
      case 'error':
        return <ErrorIcon />;
      case 'warning':
        return <Warning />;
      case 'info':
        return <Info />;
      default:
        return <Info />;
    }
  };

  return (
    <Paper elevation={3} sx={{ p: 3, my: 2, borderLeft: 4, borderColor: result.compliant ? 'success.main' : 'warning.main' }}>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <Typography variant="h6" component="h3">
            Compliance Check
          </Typography>
          <AIBadge
            variant="chip"
            label="AI-Powered"
            size="small"
            message="AI-powered compliance checking based on state and payer-specific billing rules. All results should be reviewed by billing staff."
          />
        </Box>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <Chip
            icon={result.compliant ? <CheckCircle /> : <Warning />}
            label={result.compliant ? 'Compliant' : 'Review Required'}
            color={result.compliant ? 'success' : 'warning'}
            size="small"
          />
          {onRecheck && (
            <Button size="small" onClick={onRecheck} variant="outlined">
              Re-check
            </Button>
          )}
        </Box>
      </Box>

      {/* Alerts */}
      {result.alerts && result.alerts.length > 0 && (
        <Box sx={{ mb: 2 }}>
          <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
            Compliance Alerts
          </Typography>
          {result.alerts.map((alert, idx) => (
            <Alert
              key={idx}
              severity={getAlertSeverity(alert.level)}
              icon={getAlertIcon(alert.level)}
              sx={{ mb: 1 }}
            >
              <Typography variant="body2" fontWeight="bold">
                {alert.message}
              </Typography>
              {alert.details && alert.details.length > 0 && (
                <List dense sx={{ mt: 1 }}>
                  {alert.details.map((detail, detailIdx) => (
                    <ListItem key={detailIdx} sx={{ py: 0, pl: 0 }}>
                      <ListItemText
                        primary={detail}
                        primaryTypographyProps={{ variant: 'body2' }}
                      />
                    </ListItem>
                  ))}
                </List>
              )}
            </Alert>
          ))}
        </Box>
      )}

      <Divider sx={{ my: 2 }} />

      {/* Recommendations */}
      {result.recommendations && result.recommendations.length > 0 && (
        <Box sx={{ mb: 2 }}>
          <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
            Recommendations
          </Typography>
          <List dense>
            {result.recommendations.map((rec, idx) => (
              <ListItem key={idx}>
                <ListItemIcon>
                  <CheckCircle color="success" fontSize="small" />
                </ListItemIcon>
                <ListItemText
                  primary={rec}
                  primaryTypographyProps={{ variant: 'body2' }}
                />
              </ListItem>
            ))}
          </List>
        </Box>
      )}

      {/* Required Modifiers & POS */}
      {(result.required_modifiers?.length > 0 || result.required_pos_code) && (
        <>
          <Divider sx={{ my: 2 }} />
          <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
            {result.required_modifiers && result.required_modifiers.length > 0 && (
              <Box>
                <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 0.5 }}>
                  Required Modifiers
                </Typography>
                <Box sx={{ display: 'flex', gap: 1 }}>
                  {result.required_modifiers.map((modifier, idx) => (
                    <Chip
                      key={idx}
                      icon={<LocalOffer />}
                      label={`Modifier ${modifier}`}
                      size="small"
                      color="primary"
                      variant="outlined"
                    />
                  ))}
                </Box>
              </Box>
            )}

            {result.required_pos_code && (
              <Box>
                <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 0.5 }}>
                  Place of Service
                </Typography>
                <Chip
                  icon={<LocationOn />}
                  label={`POS ${result.required_pos_code}`}
                  size="small"
                  color="primary"
                  variant="outlined"
                />
              </Box>
            )}
          </Box>
        </>
      )}

      {/* Processing Time */}
      {result.processing_time_ms && (
        <Typography variant="caption" color="text.secondary" sx={{ mt: 2, display: 'block' }}>
          Processed in {result.processing_time_ms}ms
        </Typography>
      )}
    </Paper>
  );
};

export default ComplianceCheckPanel;
