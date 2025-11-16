import React, { useState, useCallback, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  CircularProgress,
  Tabs,
  Tab,
  Alert,
  Badge,
} from '@mui/material';
import { CheckCircle } from '@mui/icons-material';
import { ErrorBoundary } from './ErrorBoundary';
import MentalStatusExamTab from './tabs/MentalStatusExamTab';
import RiskAssessmentTab from './tabs/RiskAssessmentTab';
import InterventionsTab from './tabs/InterventionsTab';
import TreatmentTab from './tabs/TreatmentTab';
import CodesTab from './tabs/CodesTab';
import { aiApi } from '../services/api';

const EnhancedClinicalDocumentationDialog = ({
  open = false,
  onClose,
  selectedSession = null,
  onSubmit,
  loadingDocumentation = false,
}) => {
  const [activeTab, setActiveTab] = useState(0);
  const [audioTranscript, setAudioTranscript] = useState('');
  const [mseData, setMseData] = useState({});
  const [riskData, setRiskData] = useState({});
  const [interventionData, setInterventionData] = useState({});
  const [formData, setFormData] = useState({
    dsm_codes: [],
    icd_codes: [],
    cpt_codes: [],
    modifiers: [],
    icd_code: '',
    icd_description: '',
    cpt_code: '',
    cpt_description: ''
  });
  const [validationResult, setValidationResult] = useState(null);
  const [aiConfig, setAiConfig] = useState(null);

  // Fetch AI config when dialog opens
  useEffect(() => {
    if (open) {
      aiApi.getConfig().then(response => {
        setAiConfig(response.data);
      }).catch(err => {
        console.error('Failed to fetch AI config:', err);
        // Set default config if fetch fails
        setAiConfig({ speech_to_text_enabled: false });
      });
    }
  }, [open]);

  // Reset state when a new session is selected
  useEffect(() => {
    if (selectedSession) {
      // Load enhanced fields from backend response
      setActiveTab(0);
      setAudioTranscript(selectedSession.audio_transcript || '');
      setMseData(selectedSession.mental_status_exam || {});
      setRiskData(selectedSession.risk_assessment || {});
      setInterventionData({
        subjective_report: selectedSession.subjective_report || '',
        interventions_used: selectedSession.interventions_used || [],
        content_of_therapy: selectedSession.content_of_therapy || '',
        progress_toward_goals: selectedSession.progress_toward_goals || '',
      });
      setFormData({
        assessment: selectedSession.assessment || '',
        diagnosis: selectedSession.diagnosis || '',
        treatment_plan: selectedSession.treatment_plan || '',
        notes: selectedSession.notes || '',
        clinical_summary: selectedSession.clinical_summary || '',
        dsm_codes: selectedSession.dsm_codes || [],
        icd_codes: selectedSession.icd_codes || [],
        cpt_codes: selectedSession.cpt_codes || [],
        modifiers: selectedSession.modifiers || [],
        icd_code: '',
        icd_description: '',
        cpt_code: '',
        cpt_description: ''
      });
      setValidationResult(null);
    }
  }, [selectedSession?.id]);

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  const handleTranscriptReady = useCallback((transcriptData) => {
    setAudioTranscript(transcriptData.transcript);
  }, []);

  const handleFormChange = useCallback((field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  }, []);

  const handleSelectCptCode = useCallback((cptCode) => {
    setFormData(prev => ({
      ...prev,
      cpt_codes: [cptCode.code],
      modifiers: cptCode.modifiers || []
    }));
  }, []);

  // Create handleInputChange wrapper to match CodesTab expected API
  const handleInputChange = useCallback((event) => {
    const { name, value } = event.target;
    handleFormChange(name, value);
  }, [handleFormChange]);

  const handleSubmit = useCallback(async () => {
    // Compose the complete clinical note
    const compositeNote = {
      session_id: selectedSession?.id,
      session_start: selectedSession?.session_start || new Date().toISOString(),
      session_end: selectedSession?.session_end || new Date().toISOString(),
      patient_id: selectedSession?.patient_id,
      audio_transcript: audioTranscript,
      mental_status_exam: Object.keys(mseData).length > 0 ? mseData : null,
      risk_assessment: Object.keys(riskData).length > 0 ? riskData : null,
      subjective_report: interventionData.subjective_report,
      interventions_used: interventionData.interventions_used,
      content_of_therapy: interventionData.content_of_therapy,
      progress_toward_goals: interventionData.progress_toward_goals,
      clinical_summary: formData.clinical_summary,
      assessment: formData.assessment,
      diagnosis: formData.diagnosis,
      treatment_plan: formData.treatment_plan,
      notes: formData.notes,
      dsm_codes: formData.dsm_codes,
      icd_codes: formData.icd_codes,
      cpt_codes: formData.cpt_codes,
      modifiers: formData.modifiers,
    };

    if (onSubmit) {
      await onSubmit(compositeNote);
    }
  }, [selectedSession, audioTranscript, mseData, riskData, interventionData, formData, onSubmit]);

  const getTabStatus = (tabIndex) => {
    switch (tabIndex) {
      case 0: // Interventions & Progress - Required
        return { 
          complete: (interventionData.interventions_used || []).length > 0 &&
            interventionData.progress_toward_goals &&
            !!formData.assessment &&
            !!formData.diagnosis,
          required: true 
        };
      case 1: // Treatment
        return { complete: !!formData.treatment_plan, required: false };
      case 2: // Risk - Required
        return { 
          complete: !!riskData.suicidal_ideation_status && !!riskData.si_overall_risk,
          required: true 
        };
      case 3: // MSE
        return { complete: Object.keys(mseData).length > 5, required: false };
      case 4: // Codes
        return { complete: (formData.cpt_codes || []).length > 0, required: false };
      default:
        return { complete: false, required: false };
    }
  };

  const getCompletionStatus = () => {
    let completed = 0;
    let total = 5;
    
    for (let i = 0; i < 5; i++) {
      if (getTabStatus(i).complete) completed++;
    }
    
    let percentage = Math.round((completed / total) * 100);
    
    // Round up to even percentage
    if (percentage % 2 !== 0) {
      percentage += 1;
    }
    
    return { completed, total, percentage };
  };

  const status = getCompletionStatus();

  return (
    <Dialog
      open={open}
      onClose={() => !loadingDocumentation && onClose()}
      maxWidth="lg"
      fullWidth
    >
      <DialogTitle>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Box>
            <Typography variant="h6">Enhanced Clinical Documentation</Typography>
            {selectedSession && (
              <Typography variant="caption" color="textSecondary">
                {selectedSession.patient_name} • {new Date(selectedSession.session_date).toLocaleString()}
              </Typography>
            )}
          </Box>
          <Box sx={{ textAlign: 'right' }}>
            <Typography variant="caption" color="textSecondary">
              Completion: {status.completed}/{status.total} sections
            </Typography>
            <Typography variant="h6" color={status.percentage >= 80 ? 'success.main' : 'warning.main'}>
              {status.percentage}%
            </Typography>
          </Box>
        </Box>
      </DialogTitle>

      <DialogContent>
        {loadingDocumentation ? (
          <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', py: 4 }}>
            <CircularProgress size={40} sx={{ mb: 2 }} />
            <Typography variant="body1" color="textSecondary">
              Saving clinical documentation...
            </Typography>
          </Box>
        ) : (
          <Box>
            {/* Tab Navigation */}
            <Tabs
              value={activeTab}
              onChange={handleTabChange}
              variant="scrollable"
              scrollButtons="auto"
              sx={{ borderBottom: 1, borderColor: 'divider', mb: 2 }}
            >
              {[
                  { label: 'Interventions & Progress', index: 0 },
                  { label: 'Treatment Plan', index: 1 },
                { label: 'Risk Assessment', index: 2 },
                { label: 'Mental Status Exam', index: 3 },
                  { label: 'Codes', index: 4 },
              ].map(tab => {
                const status = getTabStatus(tab.index);
                
                // Determine badge content and color
                let badgeContent = null;
                let badgeColor = 'default';
                
                if (status.complete) {
                  badgeContent = <CheckCircle sx={{ fontSize: 14 }} />;
                  badgeColor = 'success';
                } else if (status.required) {
                  badgeContent = '!';
                  badgeColor = 'error';
                }
                
                return (
                  <Tab
                    key={tab.index}
                    label={
                      <Badge
                        badgeContent={badgeContent}
                        color={badgeColor}
                        sx={{
                          '& .MuiBadge-badge': {
                            right: -8,
                            top: 6,
                            fontSize: '0.7rem',
                            fontWeight: 700,
                            minWidth: 16,
                            height: 16,
                            padding: badgeContent === '!' ? '0 4px' : '0'
                          }
                        }}
                      >
                        <span>{tab.label}</span>
                      </Badge>
                    }
                  />
                );
              })}
            </Tabs>

            {/* Tab Panels - Wrapped in Error Boundary */}
            <ErrorBoundary>
              <Box sx={{ minHeight: '400px', maxHeight: '60vh', overflowY: 'auto' }}>
                {activeTab === 0 && (
                    <InterventionsTab
                      interventionData={interventionData}
                      onInterventionChange={setInterventionData}
                      formData={formData}
                      onFormChange={handleFormChange}
                      audioRecorderProps={{
                        sessionId: selectedSession?.id,
                        clinicId: selectedSession?.clinic_id,
                        onTranscriptReady: handleTranscriptReady,
                        showAudioRecorder: aiConfig?.speech_to_text_enabled
                      }}
                    />
                  )}

                  {activeTab === 1 && (
                    <TreatmentTab
                      formData={formData}
                      onFormChange={handleFormChange}
                    />
                  )}

                  {activeTab === 2 && (
                    <RiskAssessmentTab
                      riskData={riskData}
                      onRiskChange={setRiskData}
                    />
                  )}

                  {activeTab === 3 && (
                    <MentalStatusExamTab
                      mseData={mseData}
                      onMseChange={setMseData}
                    />
                  )}

                  {activeTab === 4 && (
                    <CodesTab
                      formData={formData}
                      handleInputChange={handleInputChange}
                      handleSelectCptCode={handleSelectCptCode}
                      sessionData={selectedSession}
                      documentation={{
                        subjective_report: interventionData.subjective_report,
                        audio_transcript: audioTranscript,
                        interventions_used: interventionData.interventions_used,
                        content_of_therapy: interventionData.content_of_therapy,
                        progress_toward_goals: interventionData.progress_toward_goals,
                        mental_status_exam: mseData,
                        risk_assessment: riskData,
                        standardized_assessments: selectedSession?.standardized_assessments || []
                      }}
                    />
                  )}
              </Box>
            </ErrorBoundary>

            {/* Validation Feedback */}
            {validationResult && !validationResult.valid && (
              <Alert severity="warning" sx={{ mt: 2 }}>
                <Typography variant="body2" fontWeight="bold">
                  Documentation Issues:
                </Typography>
                <ul style={{ margin: '4px 0', paddingLeft: '20px' }}>
                  {validationResult.issues?.map((issue, idx) => (
                    <li key={idx}>{issue}</li>
                  ))}
                </ul>
              </Alert>
            )}
          </Box>
        )}
      </DialogContent>

      <DialogActions sx={{ px: 3, py: 2 }}>
        <Button
          onClick={onClose}
          disabled={loadingDocumentation}
        >
          Cancel
        </Button>
        <Button
          onClick={handleSubmit}
          variant="contained"
          disabled={loadingDocumentation}
          startIcon={loadingDocumentation ? <CircularProgress size={16} /> : null}
        >
          {loadingDocumentation ? 'Saving...' : 'Save Documentation'}
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default EnhancedClinicalDocumentationDialog;

