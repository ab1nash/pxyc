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
  Chip,
  Badge,
} from '@mui/material';
import { CheckCircle, ErrorOutline } from '@mui/icons-material';
import { ErrorBoundary } from './ErrorBoundary';
import AudioRecorder from './AudioRecorder';
import AssessmentTab from './tabs/AssessmentTab';
import MentalStatusExamTab from './tabs/MentalStatusExamTab';
import RiskAssessmentTab from './tabs/RiskAssessmentTab';
import InterventionsTab from './tabs/InterventionsTab';
import TreatmentTab from './tabs/TreatmentTab';
import CodesTab from './tabs/CodesTab';
import NotesTab from './tabs/NotesTab';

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
    modifiers: []
  });
  const [validationResult, setValidationResult] = useState(null);
  const [suggestedCptCodes, setSuggestedCptCodes] = useState([]);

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
        modifiers: selectedSession.modifiers || []
      });
      setValidationResult(null);
      setSuggestedCptCodes(selectedSession.suggested_cpt_codes || []);
    }
  }, [selectedSession?.id]);

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  const handleTranscriptReady = useCallback((transcriptData) => {
    setAudioTranscript(transcriptData.transcript);
    // Auto-advance to next tab after transcription
    setActiveTab(1);
  }, []);

  const handleFormChange = useCallback((field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  }, []);

  const handleAddDsmCode = useCallback(() => {
    if (!formData.dsm_code?.trim()) return;
    const newCode = {
      code: formData.dsm_code.trim(),
      description: formData.dsm_description?.trim() || '',
      id: Date.now()
    };
    setFormData(prev => ({
      ...prev,
      dsm_codes: [...(prev.dsm_codes || []), newCode],
      dsm_code: '',
      dsm_description: ''
    }));
  }, [formData.dsm_code, formData.dsm_description]);

  const handleAddIcdCode = useCallback(() => {
    if (!formData.icd_code?.trim()) return;
    const newCode = {
      code: formData.icd_code.trim(),
      description: formData.icd_description?.trim() || '',
      id: Date.now()
    };
    setFormData(prev => ({
      ...prev,
      icd_codes: [...(prev.icd_codes || []), newCode],
      icd_code: '',
      icd_description: ''
    }));
  }, [formData.icd_code, formData.icd_description]);

  const handleRemoveDsmCode = useCallback((codeId) => {
    setFormData(prev => ({
      ...prev,
      dsm_codes: (prev.dsm_codes || []).filter(c => c.id !== codeId)
    }));
  }, []);

  const handleRemoveIcdCode = useCallback((codeId) => {
    setFormData(prev => ({
      ...prev,
      icd_codes: (prev.icd_codes || []).filter(c => c.id !== codeId)
    }));
  }, []);

  const handleSelectCptCode = useCallback((cptCode) => {
    setFormData(prev => ({
      ...prev,
      cpt_codes: [cptCode.code],
      modifiers: cptCode.modifiers || []
    }));
  }, []);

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
      case 0: // Audio
        return { complete: !!audioTranscript, required: false };
      case 1: // Interventions - Required
        return { 
          complete: (interventionData.interventions_used || []).length > 0 && interventionData.progress_toward_goals,
          required: true 
        };
      case 2: // Risk - Required
        return { 
          complete: !!riskData.suicidal_ideation_status && !!riskData.si_overall_risk,
          required: true 
        };
      case 3: // MSE
        return { complete: Object.keys(mseData).length > 5, required: false };
      case 4: // Assessment - Required
        return { complete: !!formData.assessment && !!formData.diagnosis, required: true };
      case 5: // Treatment
        return { complete: !!formData.treatment_plan, required: false };
      case 6: // Codes
        return { complete: (formData.cpt_codes || []).length > 0, required: false };
      case 7: // Notes
        return { complete: !!formData.notes, required: false };
      default:
        return { complete: false, required: false };
    }
  };

  const getCompletionStatus = () => {
    let completed = 0;
    let total = 8;
    
    for (let i = 0; i < 8; i++) {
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
                { label: 'Audio Dictation', index: 0 },
                { label: 'Interventions & Progress', index: 1 },
                { label: 'Risk Assessment', index: 2 },
                { label: 'Mental Status Exam', index: 3 },
                { label: 'Assessment', index: 4 },
                { label: 'Treatment Plan', index: 5 },
                { label: 'Codes', index: 6 },
                { label: 'Notes', index: 7 },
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
                <AudioRecorder
                  sessionId={selectedSession?.id}
                  clinicId={selectedSession?.clinic_id}
                  onTranscriptReady={handleTranscriptReady}
                />
              )}

              {activeTab === 1 && (
                <InterventionsTab
                  interventionData={interventionData}
                  onInterventionChange={setInterventionData}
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
                <AssessmentTab
                  formData={formData}
                  onFormChange={handleFormChange}
                />
              )}

              {activeTab === 5 && (
                <TreatmentTab
                  formData={formData}
                  onFormChange={handleFormChange}
                />
              )}

              {activeTab === 6 && (
                <CodesTab
                  formData={formData}
                  onFormChange={handleFormChange}
                  onAddDsmCode={handleAddDsmCode}
                  onAddIcdCode={handleAddIcdCode}
                  onRemoveDsmCode={handleRemoveDsmCode}
                  onRemoveIcdCode={handleRemoveIcdCode}
                  onSelectCptCode={handleSelectCptCode}
                  suggestedCptCodes={suggestedCptCodes}
                />
              )}

              {activeTab === 7 && (
                <NotesTab
                  formData={formData}
                  onFormChange={handleFormChange}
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

