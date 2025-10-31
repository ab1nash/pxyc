import React from 'react';
import { Card, CardContent, Typography, Button, Chip, Box } from '@mui/material';
import { AutoAwesome, CheckCircle } from '@mui/icons-material';

const AISuggestionPanel = ({ 
  suggestions, 
  type = 'cpt', 
  onAccept, 
  onDismiss,
  loading = false 
}) => {
  if (loading) {
    return (
      <Card sx={{ mt: 2, border: '2px solid #2563eb' }}>
        <CardContent>
          <Box display="flex" alignItems="center" gap={1}>
            <AutoAwesome sx={{ color: '#2563eb' }} />
            <Typography variant="h6">🤖 AI Processing...</Typography>
          </Box>
        </CardContent>
      </Card>
    );
  }

  if (!suggestions || suggestions.length === 0) {
    return null;
  }

  return (
    <Card sx={{ mt: 2, border: '2px solid #2563eb', background: '#eff6ff' }}>
      <CardContent>
        <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
          <Box display="flex" alignItems="center" gap={1}>
            <AutoAwesome sx={{ color: '#2563eb' }} />
            <Typography variant="h6" sx={{ color: '#1e40af', fontWeight: 600 }}>
              AI {type === 'cpt' ? 'CPT Code' : 'Diagnosis'} Suggestions
            </Typography>
          </Box>
          {onDismiss && (
            <Button size="small" onClick={onDismiss}>
              Dismiss
            </Button>
          )}
        </Box>

        {suggestions.map((suggestion, idx) => (
          <Card 
            key={idx} 
            sx={{ 
              mb: 1.5, 
              background: 'white',
              '&:hover': { boxShadow: 3 }
            }}
          >
            <CardContent>
              <Box display="flex" justifyContent="space-between" alignItems="flex-start">
                <Box flex={1}>
                  <Typography variant="h6" sx={{ color: '#1f2937', mb: 0.5 }}>
                    <strong>{suggestion.code || suggestion.icd10_code}</strong>
                    {suggestion.type && (
                      <Chip 
                        label={suggestion.type} 
                        size="small" 
                        sx={{ ml: 1, textTransform: 'capitalize' }}
                      />
                    )}
                  </Typography>
                  
                  <Typography variant="body2" sx={{ color: '#6b7280', mb: 1 }}>
                    {suggestion.description || suggestion.dsm5_description}
                  </Typography>
                  
                  {suggestion.severity && (
                    <Chip 
                      label={`Severity: ${suggestion.severity}`}
                      size="small"
                      color="warning"
                      sx={{ mr: 1, mb: 1 }}
                    />
                  )}
                  
                  <Chip
                    label={`${(suggestion.confidence * 100).toFixed(0)}% Confidence`}
                    size="small"
                    color={suggestion.confidence >= 0.85 ? 'success' : 'default'}
                    sx={{ mb: 1 }}
                  />
                  
                  <Typography variant="caption" display="block" sx={{ color: '#9ca3af', mt: 1 }}>
                    {suggestion.justification}
                  </Typography>
                </Box>
                
                <Button
                  variant="contained"
                  size="small"
                  startIcon={<CheckCircle />}
                  onClick={() => onAccept(suggestion)}
                  sx={{ ml: 2 }}
                >
                  Accept
                </Button>
              </Box>
            </CardContent>
          </Card>
        ))}
      </CardContent>
    </Card>
  );
};

export default AISuggestionPanel;

