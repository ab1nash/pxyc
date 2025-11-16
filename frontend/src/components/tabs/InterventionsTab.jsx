import React from 'react';
import {
  Box,
  Grid,
  TextField,
  Typography,
  Paper,
  FormGroup,
  FormControlLabel,
  Checkbox,
  Chip,
  Alert,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Button,
} from '@mui/material';
import { CheckCircle } from '@mui/icons-material';
import AudioRecorder from '../AudioRecorder';

const InterventionsTab = ({
  interventionData = {},
  onInterventionChange,
  formData = {},
  onFormChange,
  audioRecorderProps = {}
}) => {
  
  const fillCommonDefaults = () => {
    const commonSession = {
      subjective_report: 'Patient reports progress since last session. ',
      interventions_used: [
        'Active listening',
        'Provided validation and encouragement',
        'Built/maintained therapeutic rapport',
        'Psychoeducation'
      ],
      content_of_therapy: 'Discussed patient\'s current concerns and progress toward treatment goals. ',
      goal_addressed: 'Reduce symptoms and improve functioning',
      progress_assessment: 'Fair Progress',
      progress_toward_goals: 'Patient making steady progress toward treatment goals. ',
      next_session_focus: 'Continue current therapeutic approach',
      patient_homework: 'Continue practicing coping skills discussed in session'
    };
    
    onInterventionChange(commonSession);
  };
  const handleChange = (field, value) => {
    onInterventionChange({
      ...interventionData,
      [field]: value
    });
  };

  const handleInterventionToggle = (intervention, checked) => {
    const current = interventionData.interventions_used || [];
    const updated = checked
      ? [...current, intervention]
      : current.filter(item => item !== intervention);
    
    handleChange('interventions_used', updated);
  };

  // Intervention categories from Section 4.4
  const interventionsByCategory = {
    'Supportive/Relational': [
      'Active listening',
      'Provided validation and encouragement',
      'Built/maintained therapeutic rapport',
      'Explored emotional reactions',
    ],
    'Cognitive-Behavioral (CBT)': [
      'Psychoeducation',
      'Cognitive restructuring',
      'Behavioral activation',
      'Exposure and response prevention',
      'Problem-solving skills training',
    ],
    'Skills Training': [
      'Taught/reinforced coping skills',
      'Stress management techniques',
      'Grounding techniques',
      'Mindfulness exercises',
      'Relaxation techniques',
    ],
    'Dialectical Behavior Therapy (DBT)': [
      'Distress tolerance skills',
      'Emotion regulation',
      'Interpersonal effectiveness',
      'Mindfulness practice',
    ],
    'Other Modalities': [
      'Motivational interviewing',
      'Crisis intervention',
      'Safety planning',
      'Family systems work',
    ],
  };

  return (
    <Box sx={{ p: 2 }}>
      {/* Audio Dictation - Only show if enabled */}
      {audioRecorderProps.showAudioRecorder && (
        <Paper sx={{ p: 2, mb: 2 }}>
          <AudioRecorder
            sessionId={audioRecorderProps.sessionId}
            clinicId={audioRecorderProps.clinicId}
            onTranscriptReady={audioRecorderProps.onTranscriptReady}
            initialNotes={formData.notes || ''}
            onNotesChange={(notes) => onFormChange('notes', notes)}
          />
        </Paper>
      )}

      {/* Assessment Section - Moved from Assessment Tab */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Assessment & Diagnosis *
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Assessment"
              multiline
              rows={4}
              value={formData.assessment || ''}
              onChange={(e) => onFormChange('assessment', e.target.value)}
              required
              data-testid="assessment"
              helperText="Describe the patient's current condition, symptoms, and clinical observations"
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Diagnosis"
              multiline
              rows={3}
              value={formData.diagnosis || ''}
              onChange={(e) => onFormChange('diagnosis', e.target.value)}
              required
              data-testid="diagnosis"
              helperText="Primary and secondary diagnoses with ICD-10 codes if known"
            />
          </Grid>
        </Grid>
      </Paper>

      <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
        <Alert severity="warning" sx={{ flex: 1 }}>
          <Typography variant="body2">
            <strong>Required for medical necessity</strong> - Document specific therapeutic interventions used
          </Typography>
        </Alert>
        <Button
          variant="outlined"
          size="small"
          startIcon={<CheckCircle />}
          onClick={fillCommonDefaults}
          sx={{ minWidth: '200px' }}
        >
          Fill Common Session
        </Button>
      </Box>

      {/* SUBJECTIVE REPORT */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Subjective Report
        </Typography>
        <TextField
          fullWidth
          multiline
          rows={3}
          label="Patient's Report Since Last Session"
          value={interventionData.subjective_report || ''}
          onChange={(e) => handleChange('subjective_report', e.target.value)}
          placeholder="Patient's subjective experience, mood, stressors, and successes since last visit..."
          helperText="Use direct quotes when possible"
        />
      </Paper>

      {/* THERAPEUTIC INTERVENTIONS */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Therapeutic Interventions Used *
        </Typography>
        <Typography variant="caption" color="textSecondary" display="block" sx={{ mb: 2 }}>
          Select all interventions used during this session
        </Typography>

        {Object.entries(interventionsByCategory).map(([category, interventions]) => (
          <Box key={category} sx={{ mb: 2 }}>
            <Typography variant="body2" color="primary" gutterBottom fontWeight="bold">
              {category}
            </Typography>
            <FormGroup>
              {interventions.map(intervention => (
                <FormControlLabel
                  key={intervention}
                  control={
                    <Checkbox
                      checked={(interventionData.interventions_used || []).includes(intervention)}
                      onChange={(e) => handleInterventionToggle(intervention, e.target.checked)}
                      size="small"
                    />
                  }
                  label={intervention}
                />
              ))}
            </FormGroup>
          </Box>
        ))}

        {/* Show selected interventions */}
        {(interventionData.interventions_used || []).length > 0 && (
          <Box sx={{ mt: 2 }}>
            <Typography variant="caption" color="textSecondary">
              Selected Interventions:
            </Typography>
            <Box sx={{ mt: 1 }}>
              {(interventionData.interventions_used || []).map(intervention => (
                <Chip
                  key={intervention}
                  label={intervention}
                  size="small"
                  sx={{ mr: 0.5, mb: 0.5 }}
                  onDelete={() => handleInterventionToggle(intervention, false)}
                />
              ))}
            </Box>
          </Box>
        )}
      </Paper>

      {/* CONTENT OF THERAPY */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Content of Therapy
        </Typography>
        <TextField
          fullWidth
          multiline
          rows={4}
          label="Topics and Themes Addressed"
          value={interventionData.content_of_therapy || ''}
          onChange={(e) => handleChange('content_of_therapy', e.target.value)}
          placeholder="Brief summary of main topics addressed (e.g., 'Patient discussed feelings of frustration regarding conflict with supervisor. Explored automatic thoughts...')"
          helperText="Document the clinical work done during the session"
        />
      </Paper>

      {/* PROGRESS TOWARD GOALS */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Progress Toward Goals *
        </Typography>
        <Typography variant="caption" color="textSecondary" display="block" sx={{ mb: 2 }}>
          Required to maintain the "Golden Thread" - link session to treatment plan
        </Typography>
        
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Goal Addressed"
              value={interventionData.goal_addressed || ''}
              onChange={(e) => handleChange('goal_addressed', e.target.value)}
              placeholder="e.g., 'Reduce anxiety symptoms'"
            />
          </Grid>
          <Grid item xs={12} md={6}>
            <FormControl fullWidth required>
              <InputLabel>Progress Assessment</InputLabel>
              <Select
                value={interventionData.progress_assessment || ''}
                onChange={(e) => handleChange('progress_assessment', e.target.value)}
                label="Progress Assessment"
              >
                <MenuItem value="Goal Met">Goal Met</MenuItem>
                <MenuItem value="Significant Progress">Significant Progress</MenuItem>
                <MenuItem value="Fair Progress">Fair Progress</MenuItem>
                <MenuItem value="Minimal Progress">Minimal Progress</MenuItem>
                <MenuItem value="No Progress">No Progress</MenuItem>
                <MenuItem value="Patient Regressed">Patient Regressed</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              multiline
              rows={2}
              label="Progress Details"
              value={interventionData.progress_toward_goals || ''}
              onChange={(e) => handleChange('progress_toward_goals', e.target.value)}
              placeholder="Describe specific progress or setbacks..."
            />
          </Grid>
        </Grid>
      </Paper>

      {/* PLAN FOR NEXT SESSION */}
      <Paper sx={{ p: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Plan & Follow-up
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Focus for Next Session"
              value={interventionData.next_session_focus || ''}
              onChange={(e) => handleChange('next_session_focus', e.target.value)}
              placeholder="Planned focus for next session..."
            />
          </Grid>
          <Grid item xs={12}>
            <TextField
              fullWidth
              multiline
              rows={2}
              label="Patient Directives / Homework"
              value={interventionData.patient_homework || ''}
              onChange={(e) => handleChange('patient_homework', e.target.value)}
              placeholder="Homework assignments or directives for patient..."
            />
          </Grid>
        </Grid>
      </Paper>
    </Box>
  );
};

export default InterventionsTab;

