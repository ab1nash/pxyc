import React from 'react';
import {
  Box,
  Grid,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Typography,
  Paper,
  FormGroup,
  FormControlLabel,
  Checkbox,
  Alert,
  Button,
} from '@mui/material';
import { Warning, CheckCircle } from '@mui/icons-material';

const RiskAssessmentTab = ({ riskData = {}, onRiskChange }) => {
  
  const fillLowRiskDefaults = () => {
    const lowRisk = {
      suicidal_ideation_status: 'Convincingly Denies',
      si_plan_present: false,
      si_plan_details: '',
      si_intent_present: false,
      si_means_access: false,
      si_means_details: '',
      si_history_of_attempts: false,
      si_attempt_details: '',
      si_risk_factors: [],
      si_protective_factors: ['Strong family/social support', 'Engaged in treatment'],
      si_overall_risk: 'Low',
      homicidal_ideation_status: 'Convincingly Denies',
      hi_overall_risk: 'Low',
      nssi_status: ['No history'],
      nssi_details: '',
      abuse_risk: ['No identified abuse/neglect risk']
    };
    
    onRiskChange(lowRisk);
  };
  const handleChange = (field, value) => {
    onRiskChange({
      ...riskData,
      [field]: value
    });
  };

  const handleCheckboxChange = (field, option, checked) => {
    const current = riskData[field] || [];
    const updated = checked
      ? [...current, option]
      : current.filter(item => item !== option);
    
    handleChange(field, updated);
  };

  const showSIDetails = riskData.suicidal_ideation_status === 'Admits Active SI (thoughts of self-harm)';
  const isHighRisk = ['High', 'Imminent'].includes(riskData.si_overall_risk);

  return (
    <Box sx={{ p: 2 }}>
      <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
        <Alert severity="info" sx={{ flex: 1 }}>
          <Typography variant="body2">
            <strong>Required for all sessions</strong> - Risk assessment must be documented
          </Typography>
        </Alert>
        <Button
          variant="outlined"
          size="small"
          startIcon={<CheckCircle />}
          onClick={fillLowRiskDefaults}
          sx={{ minWidth: '180px' }}
        >
          Fill Low Risk
        </Button>
      </Box>

      {isHighRisk && (
        <Alert severity="error" icon={<Warning />} sx={{ mb: 2 }}>
          <Typography variant="body2" fontWeight="bold">
            HIGH RISK ALERT - Consider immediate safety planning and consultation
          </Typography>
        </Alert>
      )}

      {/* SUICIDAL IDEATION */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold" color="error">
          Suicidal Ideation Assessment
        </Typography>
        
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <FormControl fullWidth required>
              <InputLabel>Current Status</InputLabel>
              <Select
                value={riskData.suicidal_ideation_status || ''}
                onChange={(e) => handleChange('suicidal_ideation_status', e.target.value)}
                label="Current Status"
              >
                <MenuItem value="Convincingly Denies">Convincingly Denies</MenuItem>
                <MenuItem value="Admits Passive SI (wish to be dead)">Admits Passive SI (wish to be dead)</MenuItem>
                <MenuItem value="Admits Active SI (thoughts of self-harm)">Admits Active SI (thoughts of self-harm)</MenuItem>
              </Select>
            </FormControl>
          </Grid>

          {showSIDetails && (
            <>
              <Grid item xs={12} md={4}>
                <FormControl fullWidth>
                  <InputLabel>Plan Present?</InputLabel>
                  <Select
                    value={riskData.si_plan_present === true ? 'yes' : riskData.si_plan_present === false ? 'no' : ''}
                    onChange={(e) => handleChange('si_plan_present', e.target.value === 'yes')}
                    label="Plan Present?"
                  >
                    <MenuItem value="no">Absent</MenuItem>
                    <MenuItem value="yes">Present</MenuItem>
                  </Select>
                </FormControl>
              </Grid>

              <Grid item xs={12} md={4}>
                <FormControl fullWidth>
                  <InputLabel>Intent Present?</InputLabel>
                  <Select
                    value={riskData.si_intent_present === true ? 'yes' : riskData.si_intent_present === false ? 'no' : ''}
                    onChange={(e) => handleChange('si_intent_present', e.target.value === 'yes')}
                    label="Intent Present?"
                  >
                    <MenuItem value="no">Absent</MenuItem>
                    <MenuItem value="yes">Present</MenuItem>
                  </Select>
                </FormControl>
              </Grid>

              <Grid item xs={12} md={4}>
                <FormControl fullWidth>
                  <InputLabel>Access to Means?</InputLabel>
                  <Select
                    value={riskData.si_means_access === true ? 'yes' : riskData.si_means_access === false ? 'no' : ''}
                    onChange={(e) => handleChange('si_means_access', e.target.value === 'yes')}
                    label="Access to Means?"
                  >
                    <MenuItem value="no">No</MenuItem>
                    <MenuItem value="yes">Yes</MenuItem>
                  </Select>
                </FormControl>
              </Grid>

              {riskData.si_plan_present && (
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Plan Details"
                    multiline
                    rows={2}
                    value={riskData.si_plan_details || ''}
                    onChange={(e) => handleChange('si_plan_details', e.target.value)}
                    placeholder="Describe the plan..."
                  />
                </Grid>
              )}
            </>
          )}

          <Grid item xs={12} md={6}>
            <Typography variant="caption" color="textSecondary" gutterBottom display="block">
              Risk Factors
            </Typography>
            <FormGroup>
              {['Hopelessness', 'History of attempts', 'Access to means', 'Poor social support', 'Recent loss'].map(factor => (
                <FormControlLabel
                  key={factor}
                  control={
                    <Checkbox
                      checked={(riskData.si_risk_factors || []).includes(factor)}
                      onChange={(e) => handleCheckboxChange('si_risk_factors', factor, e.target.checked)}
                      size="small"
                    />
                  }
                  label={factor}
                />
              ))}
            </FormGroup>
          </Grid>

          <Grid item xs={12} md={6}>
            <Typography variant="caption" color="textSecondary" gutterBottom display="block">
              Protective Factors
            </Typography>
            <FormGroup>
              {['Strong family/social support', 'Engaged in treatment', 'Future-oriented', 'Responsibility to others'].map(factor => (
                <FormControlLabel
                  key={factor}
                  control={
                    <Checkbox
                      checked={(riskData.si_protective_factors || []).includes(factor)}
                      onChange={(e) => handleCheckboxChange('si_protective_factors', factor, e.target.checked)}
                      size="small"
                    />
                  }
                  label={factor}
                />
              ))}
            </FormGroup>
          </Grid>

          <Grid item xs={12}>
            <FormControl fullWidth required>
              <InputLabel>Overall Suicide Risk Level</InputLabel>
              <Select
                value={riskData.si_overall_risk || ''}
                onChange={(e) => handleChange('si_overall_risk', e.target.value)}
                label="Overall Suicide Risk Level"
              >
                <MenuItem value="Low">Low</MenuItem>
                <MenuItem value="Moderate">Moderate</MenuItem>
                <MenuItem value="High">High</MenuItem>
                <MenuItem value="Imminent">Imminent</MenuItem>
              </Select>
            </FormControl>
          </Grid>
        </Grid>
      </Paper>

      {/* HOMICIDAL IDEATION */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Homicidal Ideation Assessment
        </Typography>
        
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <FormControl fullWidth>
              <InputLabel>Current Status</InputLabel>
              <Select
                value={riskData.homicidal_ideation_status || 'Convincingly Denies'}
                onChange={(e) => handleChange('homicidal_ideation_status', e.target.value)}
                label="Current Status"
              >
                <MenuItem value="Convincingly Denies">Convincingly Denies</MenuItem>
                <MenuItem value="Admits Thoughts">Admits Thoughts</MenuItem>
                <MenuItem value="Active HI">Active HI</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={6}>
            <FormControl fullWidth>
              <InputLabel>Overall Homicidal Risk</InputLabel>
              <Select
                value={riskData.hi_overall_risk || 'Low'}
                onChange={(e) => handleChange('hi_overall_risk', e.target.value)}
                label="Overall Homicidal Risk"
              >
                <MenuItem value="Low">Low</MenuItem>
                <MenuItem value="Moderate">Moderate</MenuItem>
                <MenuItem value="High">High</MenuItem>
                <MenuItem value="Imminent">Imminent</MenuItem>
              </Select>
            </FormControl>
          </Grid>
        </Grid>
      </Paper>

      {/* NON-SUICIDAL SELF-INJURY */}
      <Paper sx={{ p: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Non-Suicidal Self-Injury (NSSI)
        </Typography>
        
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <FormGroup row>
              {['No history', 'Current NSSI', 'Past history of NSSI'].map(option => (
                <FormControlLabel
                  key={option}
                  control={
                    <Checkbox
                      checked={(riskData.nssi_status || ['No history']).includes(option)}
                      onChange={(e) => handleCheckboxChange('nssi_status', option, e.target.checked)}
                      size="small"
                    />
                  }
                  label={option}
                />
              ))}
            </FormGroup>
          </Grid>
          {(riskData.nssi_status || []).some(s => s !== 'No history') && (
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="NSSI Details"
                multiline
                rows={2}
                value={riskData.nssi_details || ''}
                onChange={(e) => handleChange('nssi_details', e.target.value)}
                placeholder="Type (cutting, burning), frequency, triggers..."
              />
            </Grid>
          )}
        </Grid>
      </Paper>
    </Box>
  );
};

export default RiskAssessmentTab;

