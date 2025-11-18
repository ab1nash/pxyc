import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Grid,
  Card,
  CardContent,
  Alert,
  Tabs,
  Tab,
  Tooltip,
} from '@mui/material';
import {
  Visibility,
  Edit,
  Send,
  CheckCircle,
  Cancel,
  Refresh,
  Add,
  Description,
  TrendingUp,
  AttachMoney,
  Receipt,
  Assessment,
  Timer,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { claimApi, enumsApi } from '../services/api';
import GenerateClaimDialog from '../components/GenerateClaimDialog';
import claimOrchestratorApi from '../services/claimOrchestratorApi';
import BruceBanner from '../components/BruceBanner';
import LoadingSpinner from '../components/LoadingSpinner';

const Claims = () => {
  const navigate = useNavigate();
  const [claims, setClaims] = useState([]);
  const [claimStatuses, setClaimStatuses] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedClaim, setSelectedClaim] = useState(null);
  const [viewDialogOpen, setViewDialogOpen] = useState(false);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [generateDialogOpen, setGenerateDialogOpen] = useState(false);
  const [analytics, setAnalytics] = useState(null);
  const [tabValue, setTabValue] = useState(0);
  const [claimForm, setClaimForm] = useState({
    status: '',
    claim_amount: '',
    notes: '',
  });
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [claimToDelete, setClaimToDelete] = useState(null);

  // Load claims data
  useEffect(() => {
    loadClaims();
    loadAnalytics();
    loadClaimStatuses();
  }, []);

  const loadClaimStatuses = async () => {
    try {
      const response = await enumsApi.getClaimStatuses();
      setClaimStatuses(response.data?.data?.claim_statuses || []);
    } catch (err) {
      console.error('Error loading claim statuses:', err);
    }
  };

  const loadClaims = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await claimApi.getClaims('default_clinic');
      // Handle both old APIResponse format and new direct array format
      const claimsData = response.data?.data || response.data || response || [];
      setClaims(Array.isArray(claimsData) ? claimsData : []);
    } catch (err) {
      console.error('Error loading claims:', err);
      setError('Failed to load claims. Please try again.');
      setClaims([]);
    } finally {
      setLoading(false);
    }
  };

  const loadAnalytics = async () => {
    try {
      // Analytics data source: /api/v1/analytics/claims/summary
      // This endpoint aggregates real-time claim data including:
      // - First-pass acceptance rate
      // - Denial rate
      // - Average days in A/R (Accounts Receivable)
      // - Total claims and financial metrics for last 30 days
      const response = await claimOrchestratorApi.getSummary();
      setAnalytics(response.data);
    } catch (err) {
      console.error('Error loading analytics:', err);
      // Fallback to old API
      try {
        const response = await claimApi.getClaimsAnalytics('default_clinic');
        const analyticsData = response.data?.data || response.data || response || null;
        setAnalytics(analyticsData);
      } catch (fallbackErr) {
        console.error('Fallback analytics also failed:', fallbackErr);
      }
    }
  };

  const handleGenerateSuccess = (result) => {
    console.log('Claim generated successfully:', result);
    // Navigate to review page
    if (result.claim_id) {
      navigate(`/claims/review/${result.claim_id}`);
    }
    // Reload claims list
    loadClaims();
  };

  const handleViewClaim = (claim) => {
    setSelectedClaim(claim);
    setViewDialogOpen(true);
  };

  const handleEditClaim = (claim) => {
    setSelectedClaim(claim);
    setClaimForm({
      status: claim.status,
      claim_amount: claim.claim_amount || '',
      notes: claim.notes || '',
    });
    setEditDialogOpen(true);
  };

  const handleUpdateClaim = async () => {
    try {
      await claimApi.updateClaim(selectedClaim.id, claimForm);
      await loadClaims();
      setEditDialogOpen(false);
      setSelectedClaim(null);
    } catch (err) {
      console.error('Error updating claim:', err);
    }
  };

  // Function for generating claims (currently unused but kept for future use)
  // const handleGenerateClaim = async (sessionId) => {
  //   try {
  //     await claimApi.generateClaim(sessionId);
  //     await loadClaims();
  //   } catch (err) {
  //     console.error('Error generating claim:', err);
  //   }
  // };

  const handleSubmitClaim = async (claimId) => {
    try {
      await claimApi.submitClaim(claimId);
      await loadClaims();
    } catch (err) {
      console.error('Error submitting claim:', err);
    }
  };

  const handleDeleteClaim = (claimId) => {
    setClaimToDelete(claimId);
    setDeleteDialogOpen(true);
  };

  const confirmDelete = async () => {
    try {
      setLoading(true);
      await claimApi.deleteClaim(claimToDelete);
      await loadClaims();
      setDeleteDialogOpen(false);
      setClaimToDelete(null);
    } catch (err) {
      console.error('Error deleting claim:', err);
      setError('Failed to delete claim. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'draft': return 'default';
      case 'submitted': return 'info';
      case 'approved': return 'success';
      case 'denied': return 'error';
      case 'pending': return 'warning';
      default: return 'default';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'approved': return <CheckCircle />;
      case 'denied': return <Cancel />;
      case 'submitted': return <Send />;
      default: return null;
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount || 0);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
  };

  const TabPanel = ({ children, value, index, ...other }) => (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`claims-tabpanel-${index}`}
      aria-labelledby={`claims-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h4" component="h1">
            Claims Management
          </Typography>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button
              variant="contained"
              color="primary"
              startIcon={<Add />}
              onClick={() => setGenerateDialogOpen(true)}
            >
              Generate Claim
            </Button>
            <Button
              variant="outlined"
              startIcon={<Refresh />}
              onClick={loadClaims}
              disabled={loading}
            >
              Refresh
            </Button>
          </Box>
        </Box>

        {error && (
          <Alert
            severity="error"
            sx={{ mb: 2 }}
            onClose={() => setError(null)}
            action={
              <Button color="inherit" size="small" onClick={loadClaims}>
                Retry
              </Button>
            }
          >
            {error}
          </Alert>
        )}

        <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)} sx={{ mb: 2 }}>
          <Tab label="All Claims" />
          <Tab label="Analytics" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          {loading ? (
            <LoadingSpinner size={40} message="Loading claims..." fullHeight={true} />
          ) : (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Claim Number</TableCell>
                    <TableCell>Patient</TableCell>
                    <TableCell>Session Date</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Amount</TableCell>
                    <TableCell>Created</TableCell>
                    <TableCell>Actions</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {claims.map((claim) => (
                    <TableRow key={claim.id}>
                      <TableCell>
                        <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                          {claim.claim_number || 'Generating...'}
                        </Typography>
                      </TableCell>
                      <TableCell>{claim.patient_name}</TableCell>
                      <TableCell>{formatDate(claim.session_date)}</TableCell>
                      <TableCell>
                        <Chip
                          icon={getStatusIcon(claim.status)}
                          label={claim.status}
                          color={getStatusColor(claim.status)}
                          size="small"
                        />
                      </TableCell>
                      <TableCell>{formatCurrency(claim.claim_amount)}</TableCell>
                      <TableCell>{formatDate(claim.created_at)}</TableCell>
                      <TableCell>
                        <IconButton
                          size="small"
                          onClick={() => navigate(`/claims/review/${claim.id}`)}
                          title="Review Claim"
                        >
                          <Description />
                        </IconButton>
                        <IconButton
                          size="small"
                          onClick={() => handleViewClaim(claim)}
                          title="View Details"
                        >
                          <Visibility />
                        </IconButton>
                        <IconButton
                          size="small"
                          onClick={() => handleEditClaim(claim)}
                          title="Edit Claim"
                        >
                          <Edit />
                        </IconButton>
                        {claim.status === 'draft' && (
                          <IconButton
                            size="small"
                            onClick={() => handleSubmitClaim(claim.id)}
                            title="Submit Claim"
                          >
                            <Send />
                          </IconButton>
                        )}
                        <IconButton
                          size="small"
                          onClick={() => handleDeleteClaim(claim.id)}
                          title="Delete Claim"
                          color="error"
                        >
                          <Cancel />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <BruceBanner
            title="Analytics - Work in Progress"
            message="The Analytics module is actively being developed. Some features may be incomplete or subject to change."
          />
          {analytics && (
            <>
              <Box sx={{ mb: 3, p: 2, bgcolor: 'background.paper', borderRadius: 2, border: '1px solid', borderColor: 'divider' }}>
                <Typography variant="body2" color="textSecondary" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Assessment fontSize="small" />
                  Analytics data is aggregated from all claims in the system and refreshed in real-time. Metrics are calculated based on claim submission dates, payment dates, and current statuses.
                </Typography>
              </Box>
              <Grid container spacing={3}>
                {/* KPIs from orchestrator analytics */}
                {analytics.kpis && (
                  <>
                    <Grid item xs={12} md={3}>
                      <Tooltip
                        title="Percentage of claims accepted on first submission without requiring corrections or additional information. Higher rates indicate better claim preparation and coding accuracy."
                        arrow
                        placement="top"
                      >
                        <Card sx={{
                          background: 'linear-gradient(135deg, #6bb990 0%, #4a9474 100%)',
                          color: 'white',
                          cursor: 'help',
                          transition: 'transform 0.2s',
                          '&:hover': { transform: 'translateY(-4px)' }
                        }}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                              <CheckCircle fontSize="small" />
                              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                                First-Pass Acceptance Rate
                              </Typography>
                            </Box>
                            <Typography variant="h4" sx={{ fontWeight: 700 }}>
                              {analytics.kpis.first_pass_acceptance_rate?.toFixed(1)}%
                            </Typography>
                            <Typography variant="caption" sx={{ opacity: 0.9 }}>
                              Target: ≥95%
                            </Typography>
                          </CardContent>
                        </Card>
                      </Tooltip>
                    </Grid>
                    <Grid item xs={12} md={3}>
                      <Tooltip
                        title="Percentage of claims denied by payers. Lower rates indicate better coding accuracy and documentation. Industry average is 5-10%."
                        arrow
                        placement="top"
                      >
                        <Card sx={{
                          background: analytics.kpis.denial_rate > 10
                            ? 'linear-gradient(135deg, #c97171 0%, #b35d5d 100%)'
                            : 'linear-gradient(135deg, #d4a574 0%, #b88a5d 100%)',
                          color: 'white',
                          cursor: 'help',
                          transition: 'transform 0.2s',
                          '&:hover': { transform: 'translateY(-4px)' }
                        }}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                              <Cancel fontSize="small" />
                              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                                Denial Rate
                              </Typography>
                            </Box>
                            <Typography variant="h4" sx={{ fontWeight: 700 }}>
                              {analytics.kpis.denial_rate?.toFixed(1)}%
                            </Typography>
                            <Typography variant="caption" sx={{ opacity: 0.9 }}>
                              Target: ≤5%
                            </Typography>
                          </CardContent>
                        </Card>
                      </Tooltip>
                    </Grid>
                    <Grid item xs={12} md={3}>
                      <Tooltip
                        title="Average number of days claims remain in Accounts Receivable before payment. Lower numbers indicate faster payment cycles and better cash flow."
                        arrow
                        placement="top"
                      >
                        <Card sx={{
                          background: analytics.kpis.average_days_in_ar > 45
                            ? 'linear-gradient(135deg, #d4a574 0%, #b88a5d 100%)'
                            : 'linear-gradient(135deg, #6b91c9 0%, #5574ab 100%)',
                          color: 'white',
                          cursor: 'help',
                          transition: 'transform 0.2s',
                          '&:hover': { transform: 'translateY(-4px)' }
                        }}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                              <Timer fontSize="small" />
                              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                                Avg Days in A/R
                              </Typography>
                            </Box>
                            <Typography variant="h4" sx={{ fontWeight: 700 }}>
                              {analytics.kpis.average_days_in_ar?.toFixed(1)}
                            </Typography>
                            <Typography variant="caption" sx={{ opacity: 0.9 }}>
                              Target: ≤30 days
                            </Typography>
                          </CardContent>
                        </Card>
                      </Tooltip>
                    </Grid>
                    <Grid item xs={12} md={3}>
                      <Tooltip
                        title="Total number of claims submitted in the last 30 days. This metric helps track practice volume and workload trends."
                        arrow
                        placement="top"
                      >
                        <Card sx={{
                          background: 'linear-gradient(135deg, #9181c4 0%, #7766a8 100%)',
                          color: 'white',
                          cursor: 'help',
                          transition: 'transform 0.2s',
                          '&:hover': { transform: 'translateY(-4px)' }
                        }}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                              <Receipt fontSize="small" />
                              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                                Total Claims (30d)
                              </Typography>
                            </Box>
                            <Typography variant="h4" sx={{ fontWeight: 700 }}>
                              {analytics.kpis.total_claims_last_30_days}
                            </Typography>
                            <Typography variant="caption" sx={{ opacity: 0.9 }}>
                              Last 30 days
                            </Typography>
                          </CardContent>
                        </Card>
                      </Tooltip>
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <Tooltip
                        title="Total billed amount for all claims submitted in the last 30 days. This represents the gross revenue potential before adjustments and denials."
                        arrow
                        placement="top"
                      >
                        <Card sx={{
                          background: 'linear-gradient(135deg, #64a89d 0%, #4f8b82 100%)',
                          color: 'white',
                          cursor: 'help',
                          transition: 'transform 0.2s',
                          '&:hover': { transform: 'translateY(-4px)' }
                        }}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                              <AttachMoney fontSize="small" />
                              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                                Total Charges (30d)
                              </Typography>
                            </Box>
                            <Typography variant="h4" sx={{ fontWeight: 700 }}>
                              {formatCurrency(analytics.kpis.total_charges_last_30_days)}
                            </Typography>
                            <Typography variant="caption" sx={{ opacity: 0.9 }}>
                              Gross billing amount
                            </Typography>
                          </CardContent>
                        </Card>
                      </Tooltip>
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <Tooltip
                        title="Total payments received from payers in the last 30 days. This is the actual revenue collected after adjustments, denials, and patient responsibilities."
                        arrow
                        placement="top"
                      >
                        <Card sx={{
                          background: 'linear-gradient(135deg, #6db387 0%, #579970 100%)',
                          color: 'white',
                          cursor: 'help',
                          transition: 'transform 0.2s',
                          '&:hover': { transform: 'translateY(-4px)' }
                        }}>
                          <CardContent>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                              <TrendingUp fontSize="small" />
                              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                                Total Payments (30d)
                              </Typography>
                            </Box>
                            <Typography variant="h4" sx={{ fontWeight: 700 }}>
                              {formatCurrency(analytics.kpis.total_payments_last_30_days)}
                            </Typography>
                            <Typography variant="caption" sx={{ opacity: 0.9 }}>
                              Collected revenue
                            </Typography>
                          </CardContent>
                        </Card>
                      </Tooltip>
                    </Grid>
                  </>
                )}

                {/* Fallback to old analytics format */}
                {!analytics.kpis && (
                  <>
                    <Grid item xs={12} md={3}>
                      <Card>
                        <CardContent>
                          <Typography color="textSecondary" gutterBottom>
                            Total Claims
                          </Typography>
                          <Typography variant="h4">
                            {analytics.total_claims || 0}
                          </Typography>
                        </CardContent>
                      </Card>
                    </Grid>
                    <Grid item xs={12} md={3}>
                      <Card>
                        <CardContent>
                          <Typography color="textSecondary" gutterBottom>
                            Approval Rate
                          </Typography>
                          <Typography variant="h4">
                            {analytics.approval_rate || 0}%
                          </Typography>
                        </CardContent>
                      </Card>
                    </Grid>
                    <Grid item xs={12} md={3}>
                      <Card>
                        <CardContent>
                          <Typography color="textSecondary" gutterBottom>
                            Total Amount
                          </Typography>
                          <Typography variant="h4">
                            {formatCurrency(analytics.total_amount || 0)}
                          </Typography>
                        </CardContent>
                      </Card>
                    </Grid>
                    <Grid item xs={12} md={3}>
                      <Card>
                        <CardContent>
                          <Typography color="textSecondary" gutterBottom>
                            Pending Claims
                          </Typography>
                          <Typography variant="h4">
                            {analytics.pending_claims || 0}
                          </Typography>
                        </CardContent>
                      </Card>
                    </Grid>
                  </>
                )}
            </Grid>
            </>
          )}
        </TabPanel>
      </Paper>

      {/* View Claim Dialog */}
      <Dialog
        open={viewDialogOpen}
        onClose={() => setViewDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Claim Details</DialogTitle>
        <DialogContent>
          {selectedClaim && (
            <Box>
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Claim Number
                  </Typography>
                  <Typography variant="body1">{selectedClaim.claim_number}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Status
                  </Typography>
                  <Chip
                    icon={getStatusIcon(selectedClaim.status)}
                    label={selectedClaim.status}
                    color={getStatusColor(selectedClaim.status)}
                    size="small"
                  />
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Patient
                  </Typography>
                  <Typography variant="body1">{selectedClaim.patient_name}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Session Date
                  </Typography>
                  <Typography variant="body1">{formatDate(selectedClaim.session_date)}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Claim Amount
                  </Typography>
                  <Typography variant="body1">{formatCurrency(selectedClaim.claim_amount)}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Approved Amount
                  </Typography>
                  <Typography variant="body1">{formatCurrency(selectedClaim.approved_amount)}</Typography>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="textSecondary">
                    CPT Codes
                  </Typography>
                  <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mt: 0.5 }}>
                    {selectedClaim.cpt_codes && selectedClaim.cpt_codes.length > 0 ? (
                      selectedClaim.cpt_codes.map((code, idx) => (
                        <Chip
                          key={idx}
                          label={typeof code === 'object'
                            ? `${code.code}${code.description ? `: ${code.description}` : ''}`
                            : code}
                          size="small"
                          variant="outlined"
                          color="primary"
                        />
                      ))
                    ) : (
                      <Typography variant="body2" color="textSecondary">N/A</Typography>
                    )}
                  </Box>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="textSecondary">
                    DSM Codes
                  </Typography>
                  <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mt: 0.5 }}>
                    {selectedClaim.dsm_codes && selectedClaim.dsm_codes.length > 0 ? (
                      selectedClaim.dsm_codes.map((code, idx) => (
                        <Chip
                          key={idx}
                          label={typeof code === 'object'
                            ? `${code.code}${code.description ? `: ${code.description}` : ''}`
                            : code}
                          size="small"
                          variant="outlined"
                          color="secondary"
                        />
                      ))
                    ) : (
                      <Typography variant="body2" color="textSecondary">N/A</Typography>
                    )}
                  </Box>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="textSecondary">
                    ICD Codes
                  </Typography>
                  <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mt: 0.5 }}>
                    {selectedClaim.icd_codes && selectedClaim.icd_codes.length > 0 ? (
                      selectedClaim.icd_codes.map((code, idx) => (
                        <Chip
                          key={idx}
                          label={typeof code === 'object'
                            ? `${code.code}${code.description ? `: ${code.description}` : ''}`
                            : code}
                          size="small"
                          variant="outlined"
                          color="info"
                        />
                      ))
                    ) : (
                      <Typography variant="body2" color="textSecondary">N/A</Typography>
                    )}
                  </Box>
                </Grid>
                {selectedClaim.denial_reason && (
                  <Grid item xs={12}>
                    <Typography variant="subtitle2" color="textSecondary">
                      Denial Reason
                    </Typography>
                    <Typography variant="body1" color="error">
                      {selectedClaim.denial_reason}
                    </Typography>
                  </Grid>
                )}
                {selectedClaim.notes && (
                  <Grid item xs={12}>
                    <Typography variant="subtitle2" color="textSecondary">
                      Notes
                    </Typography>
                    <Typography variant="body1">{selectedClaim.notes}</Typography>
                  </Grid>
                )}
              </Grid>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setViewDialogOpen(false)}>Close</Button>
        </DialogActions>
      </Dialog>

      {/* Edit Claim Dialog */}
      <Dialog
        open={editDialogOpen}
        onClose={() => setEditDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Edit Claim</DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            <FormControl fullWidth sx={{ mb: 2 }}>
              <InputLabel>Status</InputLabel>
              <Select
                value={claimForm.status}
                onChange={(e) => setClaimForm({ ...claimForm, status: e.target.value })}
                label="Status"
              >
                {claimStatuses && claimStatuses.length > 0 ? (
                  claimStatuses.map((status) => (
                    <MenuItem key={status.value || status} value={status.value || status}>
                      {status.label || status}
                    </MenuItem>
                  ))
                ) : (
                  <>
                    <MenuItem value="draft">Draft</MenuItem>
                    <MenuItem value="submitted">Submitted</MenuItem>
                    <MenuItem value="approved">Approved</MenuItem>
                    <MenuItem value="denied">Denied</MenuItem>
                    <MenuItem value="pending">Pending</MenuItem>
                  </>
                )}
              </Select>
            </FormControl>
            <TextField
              fullWidth
              label="Claim Amount"
              type="number"
              value={claimForm.claim_amount}
              onChange={(e) => setClaimForm({ ...claimForm, claim_amount: e.target.value })}
              sx={{ mb: 2 }}
            />
            <TextField
              fullWidth
              label="Notes"
              multiline
              rows={3}
              value={claimForm.notes}
              onChange={(e) => setClaimForm({ ...claimForm, notes: e.target.value })}
              sx={{ mb: 2 }}
            />

            {/* Service Lines (Sessions) Section */}
            {selectedClaim?.canonical_claim_json?.service_lines && selectedClaim.canonical_claim_json.service_lines.length > 0 && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="subtitle2" gutterBottom sx={{ mb: 1, color: 'text.secondary' }}>
                  Service Lines ({selectedClaim.canonical_claim_json.service_lines.length} session{selectedClaim.canonical_claim_json.service_lines.length !== 1 ? 's' : ''})
                </Typography>
                <Box sx={{ maxHeight: 300, overflowY: 'auto' }}>
                  {selectedClaim.canonical_claim_json.service_lines.map((line, idx) => (
                    <Paper
                      key={idx}
                      variant="outlined"
                      sx={{ p: 1.5, mb: 1, bgcolor: 'action.hover' }}
                    >
                      <Grid container spacing={1}>
                        <Grid item xs={12}>
                          <Typography variant="body2" fontWeight="bold">
                            Session {idx + 1}
                          </Typography>
                        </Grid>
                        <Grid item xs={6} sm={3}>
                          <Typography variant="caption" color="text.secondary">Date</Typography>
                          <Typography variant="body2">{line.date_of_service}</Typography>
                        </Grid>
                        <Grid item xs={6} sm={3}>
                          <Typography variant="caption" color="text.secondary">CPT Code</Typography>
                          <Typography variant="body2">{line.cpt_code}</Typography>
                        </Grid>
                        <Grid item xs={6} sm={3}>
                          <Typography variant="caption" color="text.secondary">POS</Typography>
                          <Typography variant="body2">{line.place_of_service}</Typography>
                        </Grid>
                        <Grid item xs={6} sm={3}>
                          <Typography variant="caption" color="text.secondary">Charges</Typography>
                          <Typography variant="body2">${line.charges?.toFixed(2) || '0.00'}</Typography>
                        </Grid>
                        {line.modifiers && line.modifiers.length > 0 && (
                          <Grid item xs={12}>
                            <Typography variant="caption" color="text.secondary">Modifiers: </Typography>
                            <Typography variant="body2" component="span">{line.modifiers.join(', ')}</Typography>
                          </Grid>
                        )}
                        {line.diagnosis_pointers && line.diagnosis_pointers.length > 0 && (
                          <Grid item xs={12}>
                            <Typography variant="caption" color="text.secondary">Diagnosis Pointers: </Typography>
                            <Typography variant="body2" component="span">{line.diagnosis_pointers.join(', ')}</Typography>
                          </Grid>
                        )}
                      </Grid>
                    </Paper>
                  ))}
                </Box>
              </Box>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setEditDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleUpdateClaim} variant="contained">
            Update Claim
          </Button>
        </DialogActions>
      </Dialog>

      {/* Generate Claim Dialog */}
      <GenerateClaimDialog
        open={generateDialogOpen}
        onClose={() => setGenerateDialogOpen(false)}
        onSuccess={handleGenerateSuccess}
      />

      {/* Delete Confirmation Dialog */}
      <Dialog
        open={deleteDialogOpen}
        onClose={() => setDeleteDialogOpen(false)}
      >
        <DialogTitle>Confirm Delete</DialogTitle>
        <DialogContent>
          <Typography>
            Are you sure you want to delete this claim? This action cannot be undone.
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDeleteDialogOpen(false)}>Cancel</Button>
          <Button onClick={confirmDelete} variant="contained" color="error" disabled={loading}>
            {loading ? 'Deleting...' : 'Delete'}
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default Claims;
