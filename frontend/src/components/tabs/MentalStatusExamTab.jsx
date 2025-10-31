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
  Divider,
  FormGroup,
  FormControlLabel,
  Checkbox,
  Paper,
  Button,
} from '@mui/material';
import { CheckCircle } from '@mui/icons-material';

const MentalStatusExamTab = ({ mseData = {}, onMseChange }) => {
  
  const fillNormalDefaults = () => {
    const normalMSE = {
      appearance: {
        grooming_hygiene: 'Well-groomed',
        dress: 'Appropriate for setting',
        apparent_age: 'Appears stated age'
      },
      behavior: {
        attitude: 'Cooperative',
        eye_contact: 'Good',
        motor_activity: 'Normal',
        general_behaviors: []
      },
      speech: {
        rate: 'Normal',
        volume: 'Normal',
        rhythm_articulation: 'Normal',
        content_quantity: 'Normal'
      },
      mood_affect: {
        stated_mood: 'Euthymic (Normal)',
        mood_quote: '',
        affect_range: 'Full range',
        affect_congruency: 'Congruent with mood',
        affect_stability: 'Stable',
        affect_appropriateness: 'Appropriate to content'
      },
      thought: {
        thought_process: 'Logical',
        thought_content_general: ['Appropriate'],
        delusions: ['No delusions']
      },
      perception: {
        hallucinations: ['No hallucinations'],
        hallucination_description: '',
        illusions: ['No illusions']
      },
      cognition: {
        alertness: 'Alert',
        orientation: ['Person', 'Place', 'Time', 'Situation'],
        memory: 'Intact',
        memory_test_result: '',
        attention_concentration: 'Normal',
        attention_test_result: '',
        fund_of_knowledge: 'Age appropriate',
        abstraction: 'Intact',
        abstraction_test_result: ''
      },
      insight_judgment: {
        insight: 'Good',
        judgment: 'Good',
        judgment_test_result: '',
        reliability: 'Reliable'
      }
    };
    
    onMseChange(normalMSE);
  };
  const handleChange = (domain, field, value) => {
    onMseChange({
      ...mseData,
      [domain]: {
        ...(mseData[domain] || {}),
        [field]: value
      }
    });
  };

  const handleCheckboxChange = (domain, field, option, checked) => {
    const current = mseData[domain]?.[field] || [];
    const updated = checked
      ? [...current, option]
      : current.filter(item => item !== option);
    
    handleChange(domain, field, updated);
  };

  return (
    <Box sx={{ p: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="body2" color="textSecondary">
          Structured Mental Status Examination - Select from dropdown options
        </Typography>
        <Button
          variant="outlined"
          size="small"
          startIcon={<CheckCircle />}
          onClick={fillNormalDefaults}
        >
          Fill Normal Defaults
        </Button>
      </Box>

      {/* APPEARANCE */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Appearance
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Grooming/Hygiene</InputLabel>
              <Select
                value={mseData.appearance?.grooming_hygiene || ''}
                onChange={(e) => handleChange('appearance', 'grooming_hygiene', e.target.value)}
                label="Grooming/Hygiene"
              >
                <MenuItem value="Well-groomed">Well-groomed</MenuItem>
                <MenuItem value="Casually groomed">Casually groomed</MenuItem>
                <MenuItem value="Meticulous">Meticulous</MenuItem>
                <MenuItem value="Disheveled">Disheveled</MenuItem>
                <MenuItem value="Unkempt">Unkempt</MenuItem>
                <MenuItem value="Malodorous">Malodorous</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Dress</InputLabel>
              <Select
                value={mseData.appearance?.dress || ''}
                onChange={(e) => handleChange('appearance', 'dress', e.target.value)}
                label="Dress"
              >
                <MenuItem value="Appropriate for setting">Appropriate for setting</MenuItem>
                <MenuItem value="Inappropriate">Inappropriate</MenuItem>
                <MenuItem value="Bizarre">Bizarre</MenuItem>
                <MenuItem value="Seductive">Seductive</MenuItem>
                <MenuItem value="Meticulous">Meticulous</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <TextField
              fullWidth
              label="Apparent Age"
              value={mseData.appearance?.apparent_age || ''}
              onChange={(e) => handleChange('appearance', 'apparent_age', e.target.value)}
              placeholder="Appears stated age"
            />
          </Grid>
        </Grid>
      </Paper>

      {/* BEHAVIOR / ATTITUDE */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Behavior / Attitude
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Attitude</InputLabel>
              <Select
                value={mseData.behavior?.attitude || ''}
                onChange={(e) => handleChange('behavior', 'attitude', e.target.value)}
                label="Attitude"
              >
                <MenuItem value="Cooperative">Cooperative</MenuItem>
                <MenuItem value="Friendly">Friendly</MenuItem>
                <MenuItem value="Hostile">Hostile</MenuItem>
                <MenuItem value="Guarded">Guarded</MenuItem>
                <MenuItem value="Suspicious">Suspicious</MenuItem>
                <MenuItem value="Apathetic">Apathetic</MenuItem>
                <MenuItem value="Evasive">Evasive</MenuItem>
                <MenuItem value="Defensive">Defensive</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Eye Contact</InputLabel>
              <Select
                value={mseData.behavior?.eye_contact || ''}
                onChange={(e) => handleChange('behavior', 'eye_contact', e.target.value)}
                label="Eye Contact"
              >
                <MenuItem value="Good">Good</MenuItem>
                <MenuItem value="Fair">Fair</MenuItem>
                <MenuItem value="Poor">Poor</MenuItem>
                <MenuItem value="Avoidant">Avoidant</MenuItem>
                <MenuItem value="Intense">Intense</MenuItem>
                <MenuItem value="Staring">Staring</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Motor Activity</InputLabel>
              <Select
                value={mseData.behavior?.motor_activity || ''}
                onChange={(e) => handleChange('behavior', 'motor_activity', e.target.value)}
                label="Motor Activity"
              >
                <MenuItem value="Normal">Normal</MenuItem>
                <MenuItem value="Calm">Calm</MenuItem>
                <MenuItem value="Agitated">Agitated</MenuItem>
                <MenuItem value="Restless">Restless</MenuItem>
                <MenuItem value="Fidgety">Fidgety</MenuItem>
                <MenuItem value="Tremors">Tremors</MenuItem>
              </Select>
            </FormControl>
          </Grid>
        </Grid>
      </Paper>

      {/* SPEECH */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Speech
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth>
              <InputLabel>Rate</InputLabel>
              <Select
                value={mseData.speech?.rate || ''}
                onChange={(e) => handleChange('speech', 'rate', e.target.value)}
                label="Rate"
              >
                <MenuItem value="Normal">Normal</MenuItem>
                <MenuItem value="Slow">Slow</MenuItem>
                <MenuItem value="Rapid">Rapid</MenuItem>
                <MenuItem value="Pressured">Pressured</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth>
              <InputLabel>Volume</InputLabel>
              <Select
                value={mseData.speech?.volume || ''}
                onChange={(e) => handleChange('speech', 'volume', e.target.value)}
                label="Volume"
              >
                <MenuItem value="Normal">Normal</MenuItem>
                <MenuItem value="Soft">Soft</MenuItem>
                <MenuItem value="Loud">Loud</MenuItem>
                <MenuItem value="Mumbled">Mumbled</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth>
              <InputLabel>Articulation</InputLabel>
              <Select
                value={mseData.speech?.rhythm_articulation || ''}
                onChange={(e) => handleChange('speech', 'rhythm_articulation', e.target.value)}
                label="Articulation"
              >
                <MenuItem value="Normal">Normal</MenuItem>
                <MenuItem value="Articulate">Articulate</MenuItem>
                <MenuItem value="Slurred">Slurred</MenuItem>
                <MenuItem value="Monotone">Monotone</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth>
              <InputLabel>Quantity</InputLabel>
              <Select
                value={mseData.speech?.content_quantity || ''}
                onChange={(e) => handleChange('speech', 'content_quantity', e.target.value)}
                label="Quantity"
              >
                <MenuItem value="Normal">Normal</MenuItem>
                <MenuItem value="Fluent">Fluent</MenuItem>
                <MenuItem value="Loquacious (talkative)">Loquacious</MenuItem>
                <MenuItem value="Impoverished (paucity)">Impoverished</MenuItem>
              </Select>
            </FormControl>
          </Grid>
        </Grid>
      </Paper>

      {/* MOOD & AFFECT */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Mood & Affect
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <FormControl fullWidth>
              <InputLabel>Stated Mood</InputLabel>
              <Select
                value={mseData.mood_affect?.stated_mood || ''}
                onChange={(e) => handleChange('mood_affect', 'stated_mood', e.target.value)}
                label="Stated Mood"
              >
                <MenuItem value="Euthymic (Normal)">Euthymic (Normal)</MenuItem>
                <MenuItem value="Depressed">Depressed</MenuItem>
                <MenuItem value="Anxious">Anxious</MenuItem>
                <MenuItem value="Angry">Angry</MenuItem>
                <MenuItem value="Irritable">Irritable</MenuItem>
                <MenuItem value="Euphoric">Euphoric</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField
              fullWidth
              label="Mood Quote (Patient's Words)"
              value={mseData.mood_affect?.mood_quote || ''}
              onChange={(e) => handleChange('mood_affect', 'mood_quote', e.target.value)}
              placeholder="e.g., 'I feel hopeless'"
            />
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Affect Range</InputLabel>
              <Select
                value={mseData.mood_affect?.affect_range || ''}
                onChange={(e) => handleChange('mood_affect', 'affect_range', e.target.value)}
                label="Affect Range"
              >
                <MenuItem value="Full range">Full range</MenuItem>
                <MenuItem value="Constricted">Constricted</MenuItem>
                <MenuItem value="Blunted">Blunted</MenuItem>
                <MenuItem value="Flat">Flat</MenuItem>
                <MenuItem value="Expansive">Expansive</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Congruency</InputLabel>
              <Select
                value={mseData.mood_affect?.affect_congruency || ''}
                onChange={(e) => handleChange('mood_affect', 'affect_congruency', e.target.value)}
                label="Congruency"
              >
                <MenuItem value="Congruent with mood">Congruent with mood</MenuItem>
                <MenuItem value="Incongruent with mood">Incongruent with mood</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Stability</InputLabel>
              <Select
                value={mseData.mood_affect?.affect_stability || ''}
                onChange={(e) => handleChange('mood_affect', 'affect_stability', e.target.value)}
                label="Stability"
              >
                <MenuItem value="Stable">Stable</MenuItem>
                <MenuItem value="Labile">Labile</MenuItem>
              </Select>
            </FormControl>
          </Grid>
        </Grid>
      </Paper>

      {/* THOUGHT PROCESS & CONTENT */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Thought Process & Content
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <FormControl fullWidth>
              <InputLabel>Thought Process</InputLabel>
              <Select
                value={mseData.thought?.thought_process || ''}
                onChange={(e) => handleChange('thought', 'thought_process', e.target.value)}
                label="Thought Process"
              >
                <MenuItem value="Logical">Logical</MenuItem>
                <MenuItem value="Coherent">Coherent</MenuItem>
                <MenuItem value="Goal-directed">Goal-directed</MenuItem>
                <MenuItem value="Circumstantial">Circumstantial</MenuItem>
                <MenuItem value="Tangential">Tangential</MenuItem>
                <MenuItem value="Loose associations">Loose associations</MenuItem>
                <MenuItem value="Flight of ideas">Flight of ideas</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={6}>
            <Typography variant="caption" color="textSecondary" gutterBottom display="block">
              Delusions (select all that apply)
            </Typography>
            <FormGroup row>
              {['No delusions', 'Persecutory', 'Grandiose', 'Somatic'].map(option => (
                <FormControlLabel
                  key={option}
                  control={
                    <Checkbox
                      checked={(mseData.thought?.delusions || []).includes(option)}
                      onChange={(e) => handleCheckboxChange('thought', 'delusions', option, e.target.checked)}
                      size="small"
                    />
                  }
                  label={option}
                />
              ))}
            </FormGroup>
          </Grid>
        </Grid>
      </Paper>

      {/* PERCEPTION */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Perception
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <Typography variant="caption" color="textSecondary" gutterBottom display="block">
              Hallucinations (select all that apply)
            </Typography>
            <FormGroup row>
              {['No hallucinations', 'Auditory', 'Visual', 'Tactile'].map(option => (
                <FormControlLabel
                  key={option}
                  control={
                    <Checkbox
                      checked={(mseData.perception?.hallucinations || []).includes(option)}
                      onChange={(e) => handleCheckboxChange('perception', 'hallucinations', option, e.target.checked)}
                      size="small"
                    />
                  }
                  label={option}
                />
              ))}
            </FormGroup>
          </Grid>
          {(mseData.perception?.hallucinations || []).some(h => h !== 'No hallucinations') && (
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Describe Hallucinations"
                multiline
                rows={2}
                value={mseData.perception?.hallucination_description || ''}
                onChange={(e) => handleChange('perception', 'hallucination_description', e.target.value)}
                placeholder="e.g., Reports hearing voices commenting on actions"
              />
            </Grid>
          )}
        </Grid>
      </Paper>

      {/* COGNITION */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Cognition
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth>
              <InputLabel>Alertness</InputLabel>
              <Select
                value={mseData.cognition?.alertness || ''}
                onChange={(e) => handleChange('cognition', 'alertness', e.target.value)}
                label="Alertness"
              >
                <MenuItem value="Alert">Alert</MenuItem>
                <MenuItem value="Drowsy">Drowsy</MenuItem>
                <MenuItem value="Lethargic">Lethargic</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={9}>
            <Typography variant="caption" color="textSecondary" gutterBottom display="block">
              Orientation (select all that apply)
            </Typography>
            <FormGroup row>
              {['Person', 'Place', 'Time', 'Situation'].map(option => (
                <FormControlLabel
                  key={option}
                  control={
                    <Checkbox
                      checked={(mseData.cognition?.orientation || []).includes(option)}
                      onChange={(e) => handleCheckboxChange('cognition', 'orientation', option, e.target.checked)}
                      size="small"
                    />
                  }
                  label={option}
                />
              ))}
            </FormGroup>
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Memory</InputLabel>
              <Select
                value={mseData.cognition?.memory || ''}
                onChange={(e) => handleChange('cognition', 'memory', e.target.value)}
                label="Memory"
              >
                <MenuItem value="No impairment">No impairment</MenuItem>
                <MenuItem value="Intact">Intact</MenuItem>
                <MenuItem value="Short-term impairment">Short-term impairment</MenuItem>
                <MenuItem value="Long-term impairment">Long-term impairment</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Attention</InputLabel>
              <Select
                value={mseData.cognition?.attention_concentration || ''}
                onChange={(e) => handleChange('cognition', 'attention_concentration', e.target.value)}
                label="Attention"
              >
                <MenuItem value="Normal">Normal</MenuItem>
                <MenuItem value="Fair">Fair</MenuItem>
                <MenuItem value="Distracted">Distracted</MenuItem>
                <MenuItem value="Inattentive">Inattentive</MenuItem>
                <MenuItem value="Poor">Poor</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <TextField
              fullWidth
              label="Fund of Knowledge"
              value={mseData.cognition?.fund_of_knowledge || ''}
              onChange={(e) => handleChange('cognition', 'fund_of_knowledge', e.target.value)}
              placeholder="Age appropriate"
            />
          </Grid>
        </Grid>
      </Paper>

      {/* INSIGHT & JUDGMENT */}
      <Paper sx={{ p: 2 }}>
        <Typography variant="subtitle1" gutterBottom fontWeight="bold">
          Insight & Judgment
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Insight</InputLabel>
              <Select
                value={mseData.insight_judgment?.insight || ''}
                onChange={(e) => handleChange('insight_judgment', 'insight', e.target.value)}
                label="Insight"
              >
                <MenuItem value="Good">Good</MenuItem>
                <MenuItem value="Fair">Fair</MenuItem>
                <MenuItem value="Poor">Poor</MenuItem>
                <MenuItem value="Absent">Absent</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Judgment</InputLabel>
              <Select
                value={mseData.insight_judgment?.judgment || ''}
                onChange={(e) => handleChange('insight_judgment', 'judgment', e.target.value)}
                label="Judgment"
              >
                <MenuItem value="Good">Good</MenuItem>
                <MenuItem value="Fair">Fair</MenuItem>
                <MenuItem value="Poor">Poor</MenuItem>
                <MenuItem value="Impaired">Impaired</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={4}>
            <FormControl fullWidth>
              <InputLabel>Reliability</InputLabel>
              <Select
                value={mseData.insight_judgment?.reliability || ''}
                onChange={(e) => handleChange('insight_judgment', 'reliability', e.target.value)}
                label="Reliability"
              >
                <MenuItem value="Reliable">Reliable</MenuItem>
                <MenuItem value="Fair">Fair</MenuItem>
                <MenuItem value="Unreliable">Unreliable</MenuItem>
              </Select>
            </FormControl>
          </Grid>
        </Grid>
      </Paper>
    </Box>
  );
};

export default MentalStatusExamTab;

