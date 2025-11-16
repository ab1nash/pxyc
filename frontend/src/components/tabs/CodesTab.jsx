import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Typography,
  Grid,
  Chip,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Autocomplete,
  CircularProgress
} from '@mui/material';
import { AutoAwesome } from '@mui/icons-material';
import { aiApi } from '../../services/api';
import AISuggestionPanel from '../AISuggestionPanel';
import AIBadge from '../AIBadge';

const CodesTab = ({ 
  formData, 
  handleInputChange, 
  handleSelectCptCode,
  sessionData,
  documentation 
}) => {
  const [aiCptSuggestions, setAiCptSuggestions] = useState(null);
  const [aiDiagnosisSuggestions, setAiDiagnosisSuggestions] = useState(null);
  const [loadingCpt, setLoadingCpt] = useState(false);
  const [loadingDiagnosis, setLoadingDiagnosis] = useState(false);
  const [predictionId, setPredictionId] = useState(null);

  const handleAISuggestCPT = async () => {
    setLoadingCpt(true);
    try {
      const response = await aiApi.predictCPT({
        session_id: sessionData?.id || 'unknown',
        duration_minutes: sessionData?.duration || 45,
        interventions_used: documentation?.interventions_used || [],
        has_mse: !!documentation?.mental_status_exam,
        has_risk_assessment: !!documentation?.risk_assessment,
        audio_transcript: documentation?.audio_transcript,
        subjective_report: documentation?.subjective_report,
        content_of_therapy: documentation?.content_of_therapy,
        progress_toward_goals: documentation?.progress_toward_goals
      });

      if (response.data.success) {
        setAiCptSuggestions(response.data.predictions);
        setPredictionId(response.data.prediction_id);
      }
    } catch (error) {
      console.error('CPT prediction failed:', error);
      alert('Failed to get AI suggestions. Please try again.');
    } finally {
      setLoadingCpt(false);
    }
  };

  const handleAISuggestDiagnosis = async () => {
    setLoadingDiagnosis(true);
    try {
      const response = await aiApi.predictDiagnosis({
        session_id: sessionData?.id || 'unknown',
        subjective_report: documentation?.subjective_report,
        audio_transcript: documentation?.audio_transcript,
        clinical_summary: formData?.assessment,
        standardized_assessments: documentation?.standardized_assessments || []
      });

      if (response.data.success) {
        setAiDiagnosisSuggestions(response.data.predictions);
      }
    } catch (error) {
      console.error('Diagnosis prediction failed:', error);
      alert('Failed to get diagnosis suggestions. Please try again.');
    } finally {
      setLoadingDiagnosis(false);
    }
  };

  const handleAcceptCptSuggestion = async (suggestion) => {
    // Add to CPT codes array (we support multiple CPT codes for multiple sessions)
    const newCptCode = {
      code: suggestion.code,
      description: suggestion.description || suggestion.code
    };

    handleInputChange({
      target: {
        name: 'cpt_codes',
        value: [...(formData.cpt_codes || []).filter(c => typeof c === 'object' ? c.code !== suggestion.code : c !== suggestion.code), newCptCode]
      }
    });
    
    // Record feedback
    if (predictionId) {
      try {
        await aiApi.recordCPTFeedback({
          prediction_id: predictionId,
          final_cpt_code: suggestion.code,
          was_accepted: true
        });
      } catch (error) {
        console.error('Failed to record feedback:', error);
      }
    }
    
    setAiCptSuggestions(null);
  };

  const handleAddManualCptCode = () => {
    if (!formData.cpt_code?.trim()) {
      alert('Please enter a CPT code');
      return;
    }

    // Add to CPT codes list
    const newCptCode = {
      code: formData.cpt_code.trim(),
      description: formData.cpt_description?.trim() || formData.cpt_code.trim()
    };

    // Avoid duplicates
    const exists = (formData.cpt_codes || []).some(c =>
      (typeof c === 'object' ? c.code : c) === newCptCode.code
    );

    if (exists) {
      alert('This CPT code is already added');
      return;
    }

    handleInputChange({
      target: {
        name: 'cpt_codes',
        value: [...(formData.cpt_codes || []), newCptCode]
      }
    });

    // Clear the input fields
    handleInputChange({ target: { name: 'cpt_code', value: '' } });
    handleInputChange({ target: { name: 'cpt_description', value: '' } });
  };

  const handleEditCptCode = (idx) => {
    const codeToEdit = formData.cpt_codes[idx];
    const code = typeof codeToEdit === 'object' ? codeToEdit.code : codeToEdit;
    const description = typeof codeToEdit === 'object' ? codeToEdit.description : '';

    // Populate the input fields with the code to edit
    handleInputChange({ target: { name: 'cpt_code', value: code } });
    handleInputChange({ target: { name: 'cpt_description', value: description } });

    // Remove the code from the list (it will be re-added when user clicks Add)
    const newCodes = formData.cpt_codes.filter((_, i) => i !== idx);
    handleInputChange({ target: { name: 'cpt_codes', value: newCodes } });
  };

  const handleAcceptDiagnosis = (suggestion) => {
    // Add to ICD codes
    const newIcdCode = {
      code: suggestion.icd10_code,
      description: suggestion.dsm5_description
    };
    
    handleInputChange({
      target: {
        name: 'icd_codes',
        value: [...(formData.icd_codes || []), newIcdCode]
      }
    });
    
    // Remove from suggestions
    setAiDiagnosisSuggestions(prev => 
      prev.filter(s => s.icd10_code !== suggestion.icd10_code)
    );
  };

  const handleAddManualIcdCode = () => {
    // Validate that code and description are provided
    if (!formData.icd_code?.trim()) {
      alert('Please enter an ICD-10 code');
      return;
    }

    if (!formData.icd_description?.trim()) {
      alert('Please enter a description for the diagnosis');
      return;
    }

    // Add to ICD codes list
    const newIcdCode = {
      code: formData.icd_code.trim(),
      description: formData.icd_description.trim()
    };

    handleInputChange({
      target: {
        name: 'icd_codes',
        value: [...(formData.icd_codes || []), newIcdCode]
      }
    });

    // Clear the input fields
    handleInputChange({ target: { name: 'icd_code', value: '' } });
    handleInputChange({ target: { name: 'icd_description', value: '' } });
  };

  const handleEditIcdCode = (idx) => {
    const codeToEdit = formData.icd_codes[idx];

    // Populate the input fields with the code to edit
    handleInputChange({ target: { name: 'icd_code', value: codeToEdit.code } });
    handleInputChange({ target: { name: 'icd_description', value: codeToEdit.description } });

    // Remove the code from the list (it will be re-added when user clicks Add)
    const newCodes = formData.icd_codes.filter((_, i) => i !== idx);
    handleInputChange({ target: { name: 'icd_codes', value: newCodes } });
  };

  return (
    <Box>
      {/* CPT Codes Section */}
      <Box mb={3}>
        <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
          <Typography variant="h6">CPT Codes</Typography>
          <Button
            variant="outlined"
            startIcon={loadingCpt ? <CircularProgress size={20} /> : <AutoAwesome />}
            onClick={handleAISuggestCPT}
            disabled={loadingCpt || !sessionData?.duration}
            sx={{
              transition: 'all 0.2s ease-in-out',
              '&:hover:not(:disabled)': {
                transform: 'translateY(-2px)',
                boxShadow: 3,
              },
            }}
          >
            {loadingCpt ? 'Suggesting...' : 'AI Suggest CPT'}
          </Button>
        </Box>

        <AISuggestionPanel
          suggestions={aiCptSuggestions}
          type="cpt"
          onAccept={handleAcceptCptSuggestion}
          onDismiss={() => setAiCptSuggestions(null)}
          loading={loadingCpt}
        />

        {/* Display current CPT codes */}
        <Box mt={2}>
          {formData.cpt_codes && formData.cpt_codes.length > 0 && (
            <Box mb={2}>
              <Typography variant="subtitle2" gutterBottom>
                Selected CPT Codes: <Typography variant="caption" color="textSecondary">(click to edit)</Typography>
              </Typography>
              {formData.cpt_codes.map((code, idx) => {
                const codeStr = typeof code === 'object' ? code.code : code;
                const description = typeof code === 'object' ? code.description : code;
                return (
                  <Chip
                    key={idx}
                    label={`${codeStr}${description && description !== codeStr ? `: ${description}` : ''}`}
                    onClick={() => handleEditCptCode(idx)}
                    onDelete={() => {
                      const newCodes = formData.cpt_codes.filter((_, i) => i !== idx);
                      handleInputChange({ target: { name: 'cpt_codes', value: newCodes } });
                    }}
                    sx={{ mr: 1, mb: 1, cursor: 'pointer' }}
                    color="primary"
                    variant="outlined"
                  />
                );
              })}
            </Box>
          )}
        </Box>

        {/* Manual entry */}
        <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
          Add CPT Code Manually:
        </Typography>
        <Grid container spacing={2} alignItems="flex-end">
          <Grid item xs={12} sm={3}>
            <TextField
              fullWidth
              label="CPT Code"
              name="cpt_code"
              value={formData.cpt_code || ''}
              onChange={handleInputChange}
              placeholder="90834"
              size="small"
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Description (Optional)"
              name="cpt_description"
              value={formData.cpt_description || ''}
              onChange={handleInputChange}
              placeholder="Psychotherapy, 45 minutes"
              size="small"
            />
          </Grid>
          <Grid item xs={12} sm={3}>
            <Button
              fullWidth
              variant="contained"
              onClick={handleAddManualCptCode}
              disabled={!formData.cpt_code?.trim()}
            >
              Add Code
            </Button>
          </Grid>
        </Grid>

        {sessionData?.duration && (
          <Typography variant="caption" color="textSecondary" sx={{ mt: 1, display: 'block' }}>
            Session Duration: {sessionData.duration} minutes
          </Typography>
        )}
      </Box>

      {/* Diagnosis Codes Section */}
      <Box mb={3}>
        <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
          <Typography variant="h6">Diagnosis Codes (ICD-10)</Typography>
          <Button
            variant="outlined"
            startIcon={loadingDiagnosis ? <CircularProgress size={20} /> : <AutoAwesome />}
            onClick={handleAISuggestDiagnosis}
            disabled={loadingDiagnosis}
            sx={{
              transition: 'all 0.2s ease-in-out',
              '&:hover:not(:disabled)': {
                transform: 'translateY(-2px)',
                boxShadow: 3,
              },
            }}
          >
            {loadingDiagnosis ? 'Suggesting...' : 'AI Suggest Diagnosis'}
          </Button>
        </Box>

        <AISuggestionPanel
          suggestions={aiDiagnosisSuggestions}
          type="diagnosis"
          onAccept={handleAcceptDiagnosis}
          onDismiss={() => setAiDiagnosisSuggestions(null)}
          loading={loadingDiagnosis}
        />

        {/* Display current diagnosis codes */}
        <Box mt={2}>
          {formData.icd_codes && formData.icd_codes.length > 0 && (
            <Box mb={2}>
              <Typography variant="subtitle2" gutterBottom>
                Selected Diagnoses: <Typography variant="caption" color="textSecondary">(click to edit)</Typography>
              </Typography>
              {formData.icd_codes.map((code, idx) => (
                <Chip
                  key={idx}
                  label={`${code.code}: ${code.description}`}
                  onClick={() => handleEditIcdCode(idx)}
                  onDelete={() => {
                    const newCodes = formData.icd_codes.filter((_, i) => i !== idx);
                    handleInputChange({ target: { name: 'icd_codes', value: newCodes } });
                  }}
                  sx={{ mr: 1, mb: 1, cursor: 'pointer' }}
                  color="primary"
                  variant="outlined"
                />
              ))}
            </Box>
          )}
        </Box>

        {/* Manual entry */}
        <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
          Add Diagnosis Manually:
        </Typography>
        <Grid container spacing={2} alignItems="flex-end">
          <Grid item xs={12} sm={3}>
            <TextField
              fullWidth
              label="ICD-10 Code"
              name="icd_code"
              value={formData.icd_code || ''}
              onChange={handleInputChange}
              placeholder="F41.1"
              size="small"
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="Diagnosis Description"
              name="icd_description"
              value={formData.icd_description || ''}
              onChange={handleInputChange}
              placeholder="Generalized Anxiety Disorder"
              size="small"
            />
          </Grid>
          <Grid item xs={12} sm={3}>
            <Button
              fullWidth
              variant="contained"
              onClick={handleAddManualIcdCode}
              disabled={!formData.icd_code?.trim() || !formData.icd_description?.trim()}
            >
              Add Code
            </Button>
          </Grid>
        </Grid>
      </Box>

      {/* Modifiers */}
      <Box>
        <Typography variant="h6" gutterBottom>
          Modifiers
        </Typography>
        <TextField
          fullWidth
          label="Modifiers (comma-separated)"
          name="modifiers"
          value={formData.modifiers?.join(', ') || ''}
          onChange={(e) => {
            const modifiers = e.target.value.split(',').map(m => m.trim()).filter(Boolean);
            handleInputChange({ target: { name: 'modifiers', value: modifiers } });
          }}
          placeholder="95, GT"
          helperText="Example: 95 for telehealth, GT for interactive audio/video"
        />
      </Box>
    </Box>
  );
};

export default CodesTab;
