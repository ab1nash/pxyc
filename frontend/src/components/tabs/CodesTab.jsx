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
import { AutoAwesome, Psychology } from '@mui/icons-material';
import { aiApi } from '../../services/api';
import AISuggestionPanel from '../AISuggestionPanel';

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
        duration_minutes: sessionData?.duration_minutes || 45,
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
    // Add to CPT codes
    handleSelectCptCode({ code: suggestion.code, modifiers: [] });
    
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

  return (
    <Box>
      {/* CPT Codes Section */}
      <Box mb={3}>
        <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
          <Typography variant="h6">CPT Codes</Typography>
          <Button
            variant="outlined"
            startIcon={<AutoAwesome />}
            onClick={handleAISuggestCPT}
            disabled={loadingCpt || !sessionData?.duration_minutes}
          >
            {loadingCpt ? <CircularProgress size={20} /> : '🤖 AI Suggest CPT'}
          </Button>
        </Box>

        <AISuggestionPanel
          suggestions={aiCptSuggestions}
          type="cpt"
          onAccept={handleAcceptCptSuggestion}
          onDismiss={() => setAiCptSuggestions(null)}
          loading={loadingCpt}
        />

        <TextField
          fullWidth
          label="Selected CPT Code"
          value={formData.cpt_codes?.[0] || ''}
          margin="normal"
          InputProps={{
            readOnly: true
          }}
        />

        {sessionData?.duration_minutes && (
          <Typography variant="caption" color="textSecondary">
            Session Duration: {sessionData.duration_minutes} minutes
          </Typography>
        )}
      </Box>

      {/* Diagnosis Codes Section */}
      <Box mb={3}>
        <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
          <Typography variant="h6">Diagnosis Codes (ICD-10 / DSM-5)</Typography>
          <Button
            variant="outlined"
            startIcon={<Psychology />}
            onClick={handleAISuggestDiagnosis}
            disabled={loadingDiagnosis}
          >
            {loadingDiagnosis ? <CircularProgress size={20} /> : '🤖 AI Suggest Diagnosis'}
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
            <Box>
              <Typography variant="subtitle2" gutterBottom>
                Selected Diagnoses:
              </Typography>
              {formData.icd_codes.map((code, idx) => (
                <Chip
                  key={idx}
                  label={`${code.code}: ${code.description}`}
                  onDelete={() => {
                    const newCodes = formData.icd_codes.filter((_, i) => i !== idx);
                    handleInputChange({ target: { name: 'icd_codes', value: newCodes } });
                  }}
                  sx={{ mr: 1, mb: 1 }}
                />
              ))}
            </Box>
          )}
        </Box>

        {/* Manual entry */}
        <Grid container spacing={2} mt={1}>
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth
              label="ICD-10 Code"
              name="icd_code"
              value={formData.icd_code || ''}
              onChange={handleInputChange}
              placeholder="F41.1"
            />
          </Grid>
          <Grid item xs={12} sm={8}>
            <TextField
              fullWidth
              label="ICD-10 Description"
              name="icd_description"
              value={formData.icd_description || ''}
              onChange={handleInputChange}
              placeholder="Generalized Anxiety Disorder"
            />
          </Grid>
        </Grid>

        <Grid container spacing={2} mt={1}>
          <Grid item xs={12} sm={4}>
            <TextField
              fullWidth
              label="DSM-5 Code"
              name="dsm_code"
              value={formData.dsm_code || ''}
              onChange={handleInputChange}
              placeholder="300.02"
            />
          </Grid>
          <Grid item xs={12} sm={8}>
            <TextField
              fullWidth
              label="DSM-5 Description"
              name="dsm_description"
              value={formData.dsm_description || ''}
              onChange={handleInputChange}
              placeholder="Generalized Anxiety Disorder"
            />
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
