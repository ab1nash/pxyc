import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Tabs,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Card,
  CardContent,
  Grid,
  List,
  ListItem,
  ListItemText,
  Divider,
  Alert,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  IconButton,
  CircularProgress,
} from '@mui/material';
import {
  Policy,
  LocationOn,
  Business,
  LocalOffer,
  Info,
  Delete,
  AutoAwesome,
  Refresh,
  Update,
} from '@mui/icons-material';
import { aiApi } from '../services/api';
import AIBadge from '../components/AIBadge';
import LoadingSpinner from '../components/LoadingSpinner';
import BruceBanner from '../components/BruceBanner';

const RulesManagement = () => {
  const [tabValue, setTabValue] = useState(0);
  const [customRules, setCustomRules] = useState([]);
  const [stateRules, setStateRules] = useState([]);
  const [payerRules, setPayerRules] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  
  // Generate Rule Dialog
  const [generateDialogOpen, setGenerateDialogOpen] = useState(false);
  const [ruleType, setRuleType] = useState('state');
  const [entityName, setEntityName] = useState('');
  const [customPrompt, setCustomPrompt] = useState('');
  const [generating, setGenerating] = useState(false);
  const [generatedRule, setGeneratedRule] = useState(null);

  // Code Updates Dialog
  const [codeUpdatesDialogOpen, setCodeUpdatesDialogOpen] = useState(false);
  const [fetchingUpdates, setFetchingUpdates] = useState(false);
  const [codeUpdates, setCodeUpdates] = useState(null);

  // Hardcoded rules from backend (for display purposes)
  const hardcodedTelehealthRules = {
    TX: {
      modifier: '95',
      pos_code: '02',
      requirements: [
        'Must use HIPAA-compliant video platform',
        'Audio-only not reimbursable for therapy',
        'Originating site fee may apply',
      ],
      source: 'Texas Medicaid Provider Procedures Manual',
    },
    CA: {
      modifier: '95',
      pos_code: '02',
      requirements: [
        'Synchronous video required',
        'Patient consent must be documented',
        'Parity with in-person reimbursement',
      ],
      source: 'CA DHCS Telehealth Guidelines',
    },
    default: {
      modifier: '95',
      pos_code: '02',
      requirements: [
        'Use modifier 95 for telehealth services',
        'Use POS code 02 for telehealth location',
        'Ensure HIPAA-compliant platform',
      ],
      source: 'CMS Telehealth Guidance',
    },
  };

  const hardcodedPayerRules = {
    Aetna: {
      preauth_required: ['90839'],
      documentation_requirements: [
        'Time-based codes require start/end time documentation',
        'Diagnosis must support medical necessity',
      ],
      modifiers: {
        telehealth: '95',
        crisis: 'Typically not required for 90839',
      },
    },
    UnitedHealthcare: {
      preauth_required: ['90791', '90839'],
      documentation_requirements: [
        'Progress note must reference treatment plan',
        'Document clinical necessity for crisis codes',
      ],
      modifiers: {
        telehealth: '95',
      },
    },
  };

  useEffect(() => {
    loadCustomRules();
  }, []);

  const loadCustomRules = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await aiApi.getAllBillingRules();
      
      if (response.data.success) {
        const rules = response.data.rules || [];
        setCustomRules(rules);
        
        // Separate by type
        setStateRules(rules.filter(r => r.rule_type === 'state_telehealth'));
        setPayerRules(rules.filter(r => r.rule_type === 'payer_specific'));
      }
    } catch (err) {
      console.error('Error loading rules:', err);
      setError('Failed to load custom rules. Showing hardcoded rules only.');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateRule = async () => {
    if (!entityName.trim()) {
      setError('Please enter a state code or payer name');
      return;
    }

    try {
      setGenerating(true);
      setError(null);
      setGeneratedRule(null);

      const response = await aiApi.generateBillingRule({
        rule_type: ruleType,
        entity_name: entityName.trim(),
        custom_prompt: customPrompt.trim() || null,
      });

      if (response.data.success) {
        setGeneratedRule(response.data);
        setSuccess(`Rule for ${entityName} generated successfully!`);
        
        // Reload rules to show the new one
        await loadCustomRules();
        
        // Close dialog after short delay
        setTimeout(() => {
          setGenerateDialogOpen(false);
          resetGenerateForm();
        }, 2000);
      }
    } catch (err) {
      console.error('Error generating rule:', err);
      setError(err.response?.data?.detail || 'Failed to generate rule. Please try again.');
    } finally {
      setGenerating(false);
    }
  };

  const handleDeleteRule = async (ruleId, entityName) => {
    if (!window.confirm(`Are you sure you want to delete the rule for ${entityName}? The system will fall back to hardcoded rules.`)) {
      return;
    }

    try {
      setLoading(true);
      setError(null);

      await aiApi.deleteBillingRule(ruleId);
      setSuccess(`Rule for ${entityName} deleted successfully!`);
      
      // Reload rules
      await loadCustomRules();
    } catch (err) {
      console.error('Error deleting rule:', err);
      setError('Failed to delete rule. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const resetGenerateForm = () => {
    setEntityName('');
    setCustomPrompt('');
    setGeneratedRule(null);
  };

  const handleFetchCodeUpdates = async () => {
    try {
      setFetchingUpdates(true);
      setError(null);
      setCodeUpdates(null);

      const response = await aiApi.fetchMedicalCodeUpdates();

      if (response.data.success) {
        setCodeUpdates(response.data);
        setSuccess('Successfully fetched latest code updates!');
      }
    } catch (err) {
      console.error('Error fetching code updates:', err);
      setError(err.response?.data?.detail || 'Failed to fetch code updates. Please try again.');
    } finally {
      setFetchingUpdates(false);
    }
  };

  const renderStateRule = (state, rule, isCustom = false) => (
    <Card variant="outlined" sx={{ position: 'relative' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <LocationOn color="primary" />
            <Typography variant="h6">{state}</Typography>
            {isCustom && (
              <AIBadge
                label="AI Generated"
                color="success"
                message="This rule was generated by AI based on state-specific billing requirements and payer guidelines."
              />
            )}
          </Box>
          {isCustom && rule.id && (
            <IconButton
              size="small"
              color="error"
              onClick={() => handleDeleteRule(rule.id, state)}
              disabled={loading}
            >
              <Delete />
            </IconButton>
          )}
        </Box>

        <Box sx={{ mb: 2 }}>
          <Box sx={{ display: 'flex', gap: 1, mb: 1 }}>
            <Chip
              icon={<LocalOffer />}
              label={`Modifier ${rule.modifier}`}
              size="small"
              color="primary"
            />
            <Chip
              icon={<LocationOn />}
              label={`POS ${rule.pos_code}`}
              size="small"
              color="secondary"
            />
          </Box>
        </Box>

        <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
          Requirements:
        </Typography>
        <List dense>
          {(rule.requirements || []).map((req, idx) => (
            <ListItem key={idx} sx={{ py: 0.5, pl: 0 }}>
              <ListItemText primary={req} primaryTypographyProps={{ variant: 'body2' }} />
            </ListItem>
          ))}
        </List>

        <Divider sx={{ my: 2 }} />

        <Typography variant="caption" color="text.secondary">
          Source: {rule.source}
        </Typography>
        
        {isCustom && rule.created_at && (
          <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
            Generated: {new Date(rule.created_at).toLocaleDateString()}
          </Typography>
        )}
      </CardContent>
    </Card>
  );

  const renderPayerRule = (payer, rule, isCustom = false) => (
    <Card variant="outlined" sx={{ position: 'relative' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Business color="primary" />
            <Typography variant="h6">{payer}</Typography>
            {isCustom && (
              <AIBadge
                label="AI Generated"
                color="success"
                message="This rule was generated by AI based on state-specific billing requirements and payer guidelines."
              />
            )}
          </Box>
          {isCustom && rule.id && (
            <IconButton
              size="small"
              color="error"
              onClick={() => handleDeleteRule(rule.id, payer)}
              disabled={loading}
            >
              <Delete />
            </IconButton>
          )}
        </Box>

        {(rule.preauth_required && rule.preauth_required.length > 0) && (
          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
              Pre-Authorization Required:
            </Typography>
            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
              {rule.preauth_required.map((code, idx) => (
                <Chip key={idx} label={`CPT ${code}`} size="small" color="warning" />
              ))}
            </Box>
          </Box>
        )}

        {(rule.documentation_requirements && rule.documentation_requirements.length > 0) && (
          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
              Documentation Requirements:
            </Typography>
            <List dense>
              {rule.documentation_requirements.map((req, idx) => (
                <ListItem key={idx} sx={{ py: 0.5, pl: 0 }}>
                  <ListItemText primary={req} primaryTypographyProps={{ variant: 'body2' }} />
                </ListItem>
              ))}
            </List>
          </Box>
        )}

        {(rule.modifiers || rule.modifiers_config) && (
          <Box>
            <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
              Modifiers:
            </Typography>
            <List dense>
              {Object.entries(rule.modifiers || rule.modifiers_config || {}).map(([type, modifier], idx) => (
                <ListItem key={idx} sx={{ py: 0.5, pl: 0 }}>
                  <ListItemText
                    primary={`${type.charAt(0).toUpperCase() + type.slice(1)}: ${modifier}`}
                    primaryTypographyProps={{ variant: 'body2' }}
                  />
                </ListItem>
              ))}
            </List>
          </Box>
        )}

        {isCustom && rule.source && (
          <>
            <Divider sx={{ my: 2 }} />
            <Typography variant="caption" color="text.secondary">
              Source: {rule.source}
            </Typography>
          </>
        )}
        
        {isCustom && rule.created_at && (
          <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
            Generated: {new Date(rule.created_at).toLocaleDateString()}
          </Typography>
        )}
      </CardContent>
    </Card>
  );

  const TabPanel = ({ children, value, index }) => (
    <div hidden={value !== index}>{value === index && <Box sx={{ py: 3 }}>{children}</Box>}</div>
  );

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <Policy sx={{ fontSize: 32 }} color="primary" />
            <Typography variant="h4" component="h1">
              Billing Rules Management
            </Typography>
          </Box>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button
              variant="outlined"
              startIcon={<Refresh />}
              onClick={loadCustomRules}
              disabled={loading}
            >
              Refresh
            </Button>
            <Button
              variant="outlined"
              startIcon={<AutoAwesome />}
              onClick={() => setGenerateDialogOpen(true)}
              sx={{
                transition: 'all 0.2s ease-in-out',
                '&:hover': {
                  transform: 'translateY(-2px)',
                  boxShadow: 3,
                },
              }}
            >
              Get Rules
            </Button>
            <Button
              variant="outlined"
              startIcon={<Update />}
              onClick={() => setCodeUpdatesDialogOpen(true)}
              sx={{
                transition: 'all 0.2s ease-in-out',
                '&:hover': {
                  transform: 'translateY(-2px)',
                  boxShadow: 3,
                },
              }}
            >
              Check Code Updates
            </Button>
          </Box>
        </Box>

        {error && (
          <Alert severity="error" onClose={() => setError(null)} sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {success && (
          <Alert severity="success" onClose={() => setSuccess(null)} sx={{ mb: 2 }}>
            {success}
          </Alert>
        )}


        <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)} sx={{ mb: 2 }}>
          <Tab icon={<Info />} label="Overview" iconPosition="start" />
          <Tab icon={<LocationOn />} label={`State Rules (${stateRules.length + 3})`} iconPosition="start" />
          <Tab icon={<Business />} label={`Payer Rules (${payerRules.length + 2})`} iconPosition="start" />
        </Tabs>

        {/* State Rules Tab */}
        <TabPanel value={tabValue} index={0}>
          {loading && !customRules.length ? (
            <LoadingSpinner size={40} message="Loading state rules..." fullHeight={true} />
          ) : (
            <>
              {stateRules.length > 0 && (
                <>
                  <Typography variant="h6" sx={{ mb: 2 }}>
                    AI-Generated State Rules
                  </Typography>
                  <Grid container spacing={3} sx={{ mb: 4 }}>
                    {stateRules.map((rule) => (
                      <Grid item xs={12} md={6} lg={4} key={rule.id}>
                        {renderStateRule(rule.entity_name, rule, true)}
                      </Grid>
                    ))}
                  </Grid>
                  <Divider sx={{ my: 3 }} />
                </>
              )}
              
              <Typography variant="h6" sx={{ mb: 2 }}>
                Hardcoded State Rules (Fallback)
              </Typography>
              <Grid container spacing={3}>
                {Object.entries(hardcodedTelehealthRules).map(([state, rules]) => (
                  <Grid item xs={12} md={6} lg={4} key={state}>
                    {renderStateRule(state === 'default' ? 'Default (Federal)' : state, rules, false)}
                  </Grid>
                ))}
              </Grid>
            </>
          )}
        </TabPanel>

        {/* Payer Rules Tab */}
        <TabPanel value={tabValue} index={1}>
          {loading && !customRules.length ? (
            <LoadingSpinner size={40} message="Loading payer rules..." fullHeight={true} />
          ) : (
            <>
              {payerRules.length > 0 && (
                <>
                  <Typography variant="h6" sx={{ mb: 2 }}>
                    AI-Generated Payer Rules
                  </Typography>
                  <Grid container spacing={3} sx={{ mb: 4 }}>
                    {payerRules.map((rule) => (
                      <Grid item xs={12} md={6} key={rule.id}>
                        {renderPayerRule(rule.entity_name, rule, true)}
                      </Grid>
                    ))}
                  </Grid>
                  <Divider sx={{ my: 3 }} />
                </>
              )}
              
              <Typography variant="h6" sx={{ mb: 2 }}>
                Hardcoded Payer Rules (Fallback)
              </Typography>
              <Grid container spacing={3}>
                {Object.entries(hardcodedPayerRules).map(([payer, rules]) => (
                  <Grid item xs={12} md={6} key={payer}>
                    {renderPayerRule(payer, rules, false)}
                  </Grid>
                ))}
              </Grid>
            </>
          )}
        </TabPanel>

        {/* Overview Tab */}
        <TabPanel value={tabValue} index={2}>
          <Typography variant="h6" sx={{ mb: 3 }}>
            Rules Engine Overview
          </Typography>

          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    System Capabilities
                  </Typography>
                  <List dense>
                    <ListItem>
                      <ListItemText primary="✓ AI-powered rule generation via Vertex AI (Gemini)" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="✓ Custom prompts for specific requirements" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="✓ Automatic update of existing rules" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="✓ Graceful fallback to hardcoded rules" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="✓ State-specific telehealth requirements" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="✓ Payer-specific compliance rules" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="✓ Modifier recommendations" />
                    </ListItem>
                    <ListItem>
                      <ListItemText primary="✓ Place of Service validation" />
                    </ListItem>
                  </List>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Coverage Statistics
                  </Typography>
                  <TableContainer>
                    <Table size="small">
                      <TableHead>
                        <TableRow>
                          <TableCell>Category</TableCell>
                          <TableCell align="right">Count</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        <TableRow>
                          <TableCell>Custom State Rules</TableCell>
                          <TableCell align="right">{stateRules.length}</TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell>Hardcoded State Rules</TableCell>
                          <TableCell align="right">3</TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell>Custom Payer Rules</TableCell>
                          <TableCell align="right">{payerRules.length}</TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell>Hardcoded Payer Rules</TableCell>
                          <TableCell align="right">2</TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell><strong>Total Rules</strong></TableCell>
                          <TableCell align="right">
                            <strong>{stateRules.length + payerRules.length + 5}</strong>
                          </TableCell>
                        </TableRow>
                      </TableBody>
                    </Table>
                  </TableContainer>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    How It Works
                  </Typography>
                  <Typography variant="body2" paragraph>
                    <strong>1. Generate Rule:</strong> Click "Generate Rule with AI" and provide a state code or payer name.
                    Optionally add custom instructions (e.g., "Focus on crisis intervention billing").
                  </Typography>
                  <Typography variant="body2" paragraph>
                    <strong>2. AI Processing:</strong> Vertex AI (Gemini) researches and generates structured billing rules
                    based on official sources and your custom prompt.
                  </Typography>
                  <Typography variant="body2" paragraph>
                    <strong>3. Automatic Storage:</strong> Generated rules are saved to the database and override hardcoded defaults.
                    If a rule already exists, it's updated with new AI-generated content.
                  </Typography>
                  <Typography variant="body2" paragraph>
                    <strong>4. Compliance Checks:</strong> When billers check claim compliance, the system uses custom AI-generated
                    rules if available, otherwise falls back to hardcoded rules.
                  </Typography>
                  <Typography variant="body2">
                    <strong>5. Management:</strong> Delete custom rules to fall back to hardcoded defaults. 
                    The system always remains functional.
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>
      </Paper>

      {/* Generate Rule Dialog */}
      <Dialog
        open={generateDialogOpen}
        onClose={() => !generating && setGenerateDialogOpen(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <AutoAwesome color="primary" />
            Search Billing Rules with AI
          </Box>
        </DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            <FormControl fullWidth sx={{ mb: 3 }}>
              <InputLabel>Rule Type</InputLabel>
              <Select
                value={ruleType}
                onChange={(e) => setRuleType(e.target.value)}
                label="Rule Type"
                disabled={generating}
              >
                <MenuItem value="state">State Telehealth Rules</MenuItem>
                <MenuItem value="payer">Payer-Specific Rules</MenuItem>
              </Select>
            </FormControl>

            <TextField
              fullWidth
              label={ruleType === 'state' ? 'State Code (e.g., FL, NY, TX)' : 'Payer Name (e.g., Cigna, Humana)'}
              value={entityName}
              onChange={(e) => setEntityName(e.target.value)}
              disabled={generating}
              sx={{ mb: 3 }}
              helperText={ruleType === 'state' ? 'Enter 2-letter state abbreviation' : 'Enter full payer name'}
            />

            <TextField
              fullWidth
              label="Custom Instructions (Optional)"
              value={customPrompt}
              onChange={(e) => setCustomPrompt(e.target.value)}
              multiline
              rows={3}
              disabled={generating}
              placeholder="E.g., Focus on behavioral health telehealth requirements, Include crisis intervention details, etc."
              helperText="Provide specific instructions to tailor the AI-generated rule to your needs"
            />

            {generating && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mt: 3, p: 2, bgcolor: 'primary.light', borderRadius: 1 }}>
                <CircularProgress size={24} />
                <Typography variant="body2">
                  Vertex AI is generating your rule... This may take 10-30 seconds.
                </Typography>
              </Box>
            )}

            {generatedRule && (
              <Alert severity="success" sx={{ mt: 2 }}>
                Rule generated successfully! Processing time: {generatedRule.ai_response?.processing_time_ms}ms
              </Alert>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setGenerateDialogOpen(false)} disabled={generating}>
            Cancel
          </Button>
          <Button
            onClick={handleGenerateRule}
            variant="outlined"
            startIcon={generating ? <CircularProgress size={16} /> : <AutoAwesome />}
            disabled={generating || !entityName.trim()}
            sx={{
              transition: 'all 0.2s ease-in-out',
              '&:hover:not(:disabled)': {
                transform: 'translateY(-2px)',
                boxShadow: 3,
              },
            }}
          >
            {generating ? 'Generating...' : 'Generate with AI'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Code Updates Dialog */}
      <Dialog
        open={codeUpdatesDialogOpen}
        onClose={() => !fetchingUpdates && setCodeUpdatesDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Update color="primary" />
            Check DSM/ICD Code Updates
          </Box>
        </DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            <BruceBanner />
            <Alert severity="info" sx={{ mb: 3 }}>
              ICD-10-CM codes are updated annually on October 1st. This feature checks for new codes,
              deprecated codes, and revisions to keep your medical coding data current.
            </Alert>

            {!codeUpdates && !fetchingUpdates && (
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                Click "Fetch Updates" to search for the latest DSM-5 and ICD-10-CM code changes
                relevant to behavioral health billing.
              </Typography>
            )}

            {fetchingUpdates && (
              <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2, p: 4, bgcolor: 'primary.light', borderRadius: 1 }}>
                <CircularProgress size={40} />
                <Typography variant="body2">
                  Searching for DSM and ICD-10-CM code updates... This may take 20-40 seconds.
                </Typography>
              </Box>
            )}

            {codeUpdates && (
              <Box sx={{ mt: 2 }}>
                <Grid container spacing={2}>
                  {codeUpdates.new_codes && codeUpdates.new_codes.length > 0 && (
                    <Grid item xs={12}>
                      <Card variant="outlined">
                        <CardContent>
                          <Typography variant="h6" color="success.main" gutterBottom>
                            New Codes ({codeUpdates.new_codes.length})
                          </Typography>
                          <List dense>
                            {codeUpdates.new_codes.slice(0, 10).map((code, idx) => (
                              <ListItem key={idx}>
                                <ListItemText
                                  primary={`${code.code} - ${code.description}`}
                                  secondary={code.category || code.code_type}
                                />
                              </ListItem>
                            ))}
                            {codeUpdates.new_codes.length > 10 && (
                              <ListItem>
                                <ListItemText
                                  secondary={`... and ${codeUpdates.new_codes.length - 10} more`}
                                />
                              </ListItem>
                            )}
                          </List>
                        </CardContent>
                      </Card>
                    </Grid>
                  )}

                  {codeUpdates.deprecated_codes && codeUpdates.deprecated_codes.length > 0 && (
                    <Grid item xs={12}>
                      <Card variant="outlined">
                        <CardContent>
                          <Typography variant="h6" color="error.main" gutterBottom>
                            Deprecated Codes ({codeUpdates.deprecated_codes.length})
                          </Typography>
                          <List dense>
                            {codeUpdates.deprecated_codes.slice(0, 10).map((code, idx) => (
                              <ListItem key={idx}>
                                <ListItemText
                                  primary={`${code.code} - ${code.description}`}
                                  secondary={code.replacement ? `Replaced by: ${code.replacement}` : 'No replacement'}
                                />
                              </ListItem>
                            ))}
                            {codeUpdates.deprecated_codes.length > 10 && (
                              <ListItem>
                                <ListItemText
                                  secondary={`... and ${codeUpdates.deprecated_codes.length - 10} more`}
                                />
                              </ListItem>
                            )}
                          </List>
                        </CardContent>
                      </Card>
                    </Grid>
                  )}

                  {codeUpdates.changed_codes && codeUpdates.changed_codes.length > 0 && (
                    <Grid item xs={12}>
                      <Card variant="outlined">
                        <CardContent>
                          <Typography variant="h6" color="warning.main" gutterBottom>
                            Modified Codes ({codeUpdates.changed_codes.length})
                          </Typography>
                          <List dense>
                            {codeUpdates.changed_codes.slice(0, 10).map((code, idx) => (
                              <ListItem key={idx}>
                                <ListItemText
                                  primary={`${code.code} - ${code.description}`}
                                  secondary={code.change_description || 'Description or requirements updated'}
                                />
                              </ListItem>
                            ))}
                            {codeUpdates.changed_codes.length > 10 && (
                              <ListItem>
                                <ListItemText
                                  secondary={`... and ${codeUpdates.changed_codes.length - 10} more`}
                                />
                              </ListItem>
                            )}
                          </List>
                        </CardContent>
                      </Card>
                    </Grid>
                  )}

                  {codeUpdates.summary && (
                    <Grid item xs={12}>
                      <Alert severity="success">
                        <Typography variant="body2">
                          {codeUpdates.summary}
                        </Typography>
                        {codeUpdates.processing_time_ms && (
                          <Typography variant="caption" display="block" sx={{ mt: 1 }}>
                            Processing time: {codeUpdates.processing_time_ms}ms
                          </Typography>
                        )}
                      </Alert>
                    </Grid>
                  )}
                </Grid>
              </Box>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setCodeUpdatesDialogOpen(false)} disabled={fetchingUpdates}>
            Close
          </Button>
          <Button
            onClick={handleFetchCodeUpdates}
            variant="outlined"
            startIcon={fetchingUpdates ? <CircularProgress size={16} /> : <Update />}
            disabled={fetchingUpdates}
            sx={{
              transition: 'all 0.2s ease-in-out',
              '&:hover:not(:disabled)': {
                transform: 'translateY(-2px)',
                boxShadow: 3,
              },
            }}
          >
            {fetchingUpdates ? 'Fetching...' : 'Fetch Updates'}
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default RulesManagement;
