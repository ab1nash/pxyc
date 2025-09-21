/**
 * Enhanced Claims Page with comprehensive error handling and data consolidation
 * This is an example of how to implement the new error handling system
 */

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

// Import enhanced API and hooks
import { claimApi, enumsApi, dataConsolidation } from '../services/enhancedApi';
import { useConsolidatedApiCalls, useNetworkStatus } from '../hooks/useApiCall';
import { ErrorDisplay, LoadingState, EmptyState, NetworkStatusIndicator } from '../components/ErrorBoundary';

const ClaimsEnhanced = () => {
  const [selectedClaim, setSelectedClaim] = useState(null);
  const [viewDialogOpen, setViewDialogOpen] = useState(false);
  const [editDialogOpen, setEditDialogOpen] = useState(false);
  const [tabValue, setTabValue] = useState(0);
  const [claimForm, setClaimForm] = useState({
    status: '',
    claim_amount: '',
    notes: '',
  });

  // Network status
  const isOnline = useNetworkStatus();

  // Consolidated API calls for all claims data
  const {
    data,
    errors,
    warnings,
    loading,
    isComplete,
    isPartial,
    isFailed,
    execute: reloadData
  } = useConsolidatedApiCalls(
    {
      claims: () => claimApi.getClaims('default_clinic'),
      analytics: () => claimApi.getClaimsAnalytics('default_clinic'),
      claimStatuses: () => enumsApi.getClaimStatuses()
    },
    {
      immediate: true,
      context: 'CLAIMS_PAGE',
      requiredData: ['claims'], // Claims are required for the page to function
      optionalData: ['analytics', 'claimStatuses'], // These can fail without breaking the page
      onPartialSuccess: (result) => {
        console.warn('Some data failed to load:', result.errors);
      },
      onCompleteFailure: (result) => {
        console.error('Critical data failed to load:', result.errors);
      }
    }
  );

  // Extract data with fallbacks
  const claims = data.claims || [];
  const analytics = data.analytics || {
    total_claims: 0,
    approval_rate: 0,
    total_amount: 0,
    pending_claims: 0
  };
  const claimStatuses = data.claimStatuses || [
    { value: 'draft', label: 'Draft' },
    { value: 'submitted', label: 'Submitted' },
    { value: 'approved', label: 'Approved' },
    { value: 'denied', label: 'Denied' },
    { value: 'pending', label: 'Pending' }
  ];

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
      await reloadData(); // Reload all data
      setEditDialogOpen(false);
      setSelectedClaim(null);
    } catch (error) {
      console.error('Error updating claim:', error);
    }
  };

  const handleSubmitClaim = async (claimId) => {
    try {
      await claimApi.submitClaim(claimId);
      await reloadData();
    } catch (error) {
      console.error('Error submitting claim:', error);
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

  // Show loading state
  if (loading) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Paper sx={{ p: 3 }}>
          <LoadingState 
            message="Loading claims data..."
            showRetry={isFailed}
            onRetry={reloadData}
          />
        </Paper>
      </Container>
    );
  }

  // Show error state if critical data failed
  if (isFailed) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Paper sx={{ p: 3 }}>
          <ErrorDisplay
            error={errors.general || errors.claims}
            onRetry={reloadData}
            context="Claims Page"
            showDetails={true}
          />
        </Paper>
      </Container>
    );
  }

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
            onClick={reloadData}
            disabled={loading}
          >
            Refresh
          </Button>
        </Box>

        {/* Network status indicator */}
        <NetworkStatusIndicator isOnline={isOnline} onRetry={reloadData} />

        {/* Warnings for partial failures */}
        {warnings.map((warning, index) => (
          <ErrorDisplay
            key={index}
            warning={warning}
            onDismiss={() => {}}
          />
        ))}

        {/* Error display for individual API failures */}
        {Object.entries(errors).map(([key, error]) => (
          <ErrorDisplay
            key={key}
            error={error}
            context={`${key} API`}
            onRetry={() => reloadData()}
          />
        ))}

        <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)} sx={{ mb: 2 }}>
          <Tab label="All Claims" />
          <Tab label="Analytics" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          {claims.length === 0 ? (
            <EmptyState
              message="No claims found"
              action={
                <Button variant="contained" onClick={reloadData}>
                  Refresh
                </Button>
              }
            />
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

export default ClaimsEnhanced;
