import React from 'react';
import {
  Box,
  Grid,
  Typography,
  Card,
  CardContent,
  Chip,
  Alert,
} from '@mui/material';
import MedicalCodeInput from '../MedicalCodeInput';

const CodesTab = ({ 
  formData, 
  onFormChange, 
  onAddDsmCode, 
  onAddIcdCode, 
  onRemoveDsmCode,
  onRemoveIcdCode,
  onSelectCptCode, 
  suggestedCptCodes 
}) => {
  return (
    <div role="tabpanel" id="documentation-tabpanel-2" aria-labelledby="documentation-tab-2">
      <Box sx={{ p: 3 }}>
        <Grid container spacing={3}>
          {/* DSM Codes */}
          <MedicalCodeInput
            title="DSM"
            codeField="dsm_code"
            descriptionField="dsm_description"
            addedCodesField="dsm_codes"
            formData={formData}
            onFormChange={onFormChange}
            onAddCode={onAddDsmCode}
            onRemoveCode={onRemoveDsmCode}
          />

          {/* ICD Codes */}
          <MedicalCodeInput
            title="ICD"
            codeField="icd_code"
            descriptionField="icd_description"
            addedCodesField="icd_codes"
            formData={formData}
            onFormChange={onFormChange}
            onAddCode={onAddIcdCode}
            onRemoveCode={onRemoveIcdCode}
          />

          {/* CPT Code Suggestions */}
          <Grid item xs={12}>
            <Typography variant="h6" gutterBottom>
              Suggested CPT Codes
            </Typography>
            {suggestedCptCodes.length > 0 ? (
              <Grid container spacing={2}>
                {suggestedCptCodes.map((suggestion, index) => (
                  <Grid item xs={12} md={6} key={index}>
                    <Card
                      sx={{
                        cursor: 'pointer',
                        '&:hover': { boxShadow: 2 },
                        border: formData.cpt_codes.includes(suggestion.code) ? '2px solid #1976d2' : '1px solid #e0e0e0'
                      }}
                      onClick={() => onSelectCptCode(suggestion)}
                      data-testid={`suggested-cpt-${suggestion.code}`}
                    >
                      <CardContent>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
                          <Typography variant="h6">{suggestion.code}</Typography>
                          <Chip
                            label={suggestion.confidence}
                            color={suggestion.confidence === 'high' ? 'success' : 'default'}
                            size="small"
                          />
                        </Box>
                        <Typography variant="body2" color="textSecondary" gutterBottom>
                          {suggestion.description}
                        </Typography>
                        <Typography variant="body2" color="textSecondary">
                          Duration: {suggestion.duration_range}
                        </Typography>
                        {suggestion.modifiers && suggestion.modifiers.length > 0 && (
                          <Box sx={{ mt: 1 }}>
                            <Typography variant="body2" color="textSecondary">
                              Modifiers: {suggestion.modifiers.join(', ')}
                            </Typography>
                          </Box>
                        )}
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            ) : (
              <Alert severity="info">
                No CPT code suggestions available. Please check session details.
              </Alert>
            )}
          </Grid>
        </Grid>
      </Box>
    </div>
  );
};

export default React.memo(CodesTab);
