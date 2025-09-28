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
  CircularProgress,
  Tabs,
  Tab,
} from '@mui/material';
import {
  Visibility,
  Edit,
  Send,
  CheckCircle,
  Cancel,
  Refresh,
} from '@mui/icons-material';
import { claimApi, enumsApi } from '../services/enhancedApi';

const Claims = () => {
  const [claims, setClaims] = useState([]);
  const [claimStatuses, setClaimStatuses] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedClaim, setSelectedClaim] = useState(null);
  const [viewDialogOpen, setViewDialogOpen] = useState(false);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [analytics, setAnalytics] = useState(null);
  const [tabValue, setTabValue] = useState(0);
  const [claimForm, setClaimForm] = useState({
    status: '',
    claim_amount: '',
    notes: '',
  });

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
      const response = await claimApi.getClaimsAnalytics('default_clinic');
      // Handle both old APIResponse format and new direct object format
      const analyticsData = response.data?.data || response.data || response || null;
      setAnalytics(analyticsData);
    } catch (err) {
      console.error('Error loading analytics:', err);
    }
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
          <Button
            variant="contained"
            startIcon={<Refresh />}
            onClick={loadClaims}
            disabled={loading}
          >
            Refresh
          </Button>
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
            <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
              <CircularProgress />
            </Box>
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
                      <TableCell>{claim.claim_number}</TableCell>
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
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          {analytics && (
            <Grid container spacing={3}>
              <Grid item xs={12} md={3}>
                <Card>
                  <CardContent>
                    <Typography color="textSecondary" gutterBottom>
                      Total Claims
                    </Typography>
                    <Typography variant="h4">
                      {analytics.total_claims}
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
                      {analytics.approval_rate}%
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
                      {formatCurrency(analytics.total_amount)}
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
                      {analytics.pending_claims}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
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
                  <Typography variant="body1">{selectedClaim.cpt_codes || 'N/A'}</Typography>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="textSecondary">
                    DSM Codes
                  </Typography>
                  <Typography variant="body1">{selectedClaim.dsm_codes || 'N/A'}</Typography>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="subtitle2" color="textSecondary">
                    ICD Codes
                  </Typography>
                  <Typography variant="body1">{selectedClaim.icd_codes || 'N/A'}</Typography>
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
        maxWidth="sm"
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
                {claimStatuses.map((status) => (
                  <MenuItem key={status.value} value={status.value}>
                    {status.label}
                  </MenuItem>
                ))}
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
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setEditDialogOpen(false)}>Cancel</Button>
          <Button onClick={handleUpdateClaim} variant="contained">
            Update Claim
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default Claims;
