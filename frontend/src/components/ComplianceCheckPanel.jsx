import React from 'react';
import { Card, CardContent, Typography, Box, Chip, Alert } from '@mui/material';
import { CheckCircle, Warning, Info, Error as ErrorIcon } from '@mui/icons-material';

const ComplianceCheckPanel = ({ complianceResult, onClose }) => {
  if (!complianceResult) return null;

  const { compliant, alerts, recommendations, required_modifiers, required_pos_code } = complianceResult;

  const getAlertIcon = (level) => {
    switch (level) {
      case 'error': return <ErrorIcon sx={{ color: '#dc2626' }} />;
      case 'warning': return <Warning sx={{ color: '#f59e0b' }} />;
      case 'info': return <Info sx={{ color: '#3b82f6' }} />;
      default: return <CheckCircle sx={{ color: '#10b981' }} />;
    }
  };

  const getAlertColor = (level) => {
    switch (level) {
      case 'error': return 'error';
      case 'warning': return 'warning';
      case 'info': return 'info';
      default: return 'success';
    }
  };

  return (
    <Card 
      sx={{ 
        mt: 2, 
        border: compliant ? '2px solid #10b981' : '2px solid #f59e0b',
        background: compliant ? '#f0fdf4' : '#fffbeb'
      }}
    >
      <CardContent>
        <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
          <Box display="flex" alignItems="center" gap={1}>
            {compliant ? (
              <CheckCircle sx={{ color: '#10b981', fontSize: 28 }} />
            ) : (
              <Warning sx={{ color: '#f59e0b', fontSize: 28 }} />
            )}
            <Typography variant="h6" sx={{ fontWeight: 600 }}>
              {compliant ? '✓ Compliance Check Passed' : '⚠️ Compliance Issues Detected'}
            </Typography>
          </Box>
          {onClose && (
            <button onClick={onClose} style={{ border: 'none', background: 'none', cursor: 'pointer', fontSize: '18px' }}>
              ✕
            </button>
          )}
        </Box>

        {/* Required Actions */}
        {(required_modifiers?.length > 0 || required_pos_code) && (
          <Box mb={2} p={2} sx={{ background: '#dbeafe', borderRadius: 1 }}>
            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1 }}>
              📋 Required for This Claim:
            </Typography>
            {required_modifiers && required_modifiers.length > 0 && (
              <Box mb={1}>
                <Typography variant="body2">
                  <strong>Modifiers:</strong>
                  {required_modifiers.map((mod, idx) => (
                    <Chip 
                      key={idx} 
                      label={mod} 
                      size="small" 
                      color="primary"
                      sx={{ ml: 1 }}
                    />
                  ))}
                </Typography>
              </Box>
            )}
            {required_pos_code && (
              <Typography variant="body2">
                <strong>Place of Service:</strong>
                <Chip 
                  label={required_pos_code} 
                  size="small" 
                  color="primary"
                  sx={{ ml: 1 }}
                />
              </Typography>
            )}
          </Box>
        )}

        {/* Alerts */}
        {alerts && alerts.length > 0 && (
          <Box mb={2}>
            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1 }}>
              Compliance Alerts:
            </Typography>
            {alerts.map((alert, idx) => (
              <Alert 
                key={idx}
                severity={getAlertColor(alert.level)}
                icon={getAlertIcon(alert.level)}
                sx={{ mb: 1 }}
              >
                <Typography variant="body2" sx={{ fontWeight: 600 }}>
                  {alert.message}
                </Typography>
                {alert.details && alert.details.length > 0 && (
                  <ul style={{ margin: '8px 0 0 20px', paddingLeft: 0 }}>
                    {alert.details.map((detail, i) => (
                      <li key={i} style={{ fontSize: '13px', marginBottom: '4px' }}>
                        {detail}
                      </li>
                    ))}
                  </ul>
                )}
              </Alert>
            ))}
          </Box>
        )}

        {/* Recommendations */}
        {recommendations && recommendations.length > 0 && (
          <Box>
            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1, color: '#10b981' }}>
              ✓ Recommendations:
            </Typography>
            {recommendations.map((rec, idx) => (
              <Box key={idx} display="flex" alignItems="flex-start" mb={0.5}>
                <CheckCircle sx={{ color: '#10b981', fontSize: 18, mr: 1, mt: 0.3 }} />
                <Typography variant="body2">{rec}</Typography>
              </Box>
            ))}
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

export default ComplianceCheckPanel;

