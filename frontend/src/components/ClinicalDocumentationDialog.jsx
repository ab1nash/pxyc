import React, { useState, useCallback } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Tabs,
  Tab,
  Typography,
  CircularProgress,
} from '@mui/material';
import AssessmentTab from './tabs/AssessmentTab';
import TreatmentTab from './tabs/TreatmentTab';
import CodesTab from './tabs/CodesTab';
import NotesTab from './tabs/NotesTab';

const ClinicalDocumentationDialog = ({
  open = false,
  onClose,
  selectedSession = null,
  formData = {},
  onFormChange,
  onAddDsmCode,
  onAddIcdCode,
  onRemoveDsmCode,
  onRemoveIcdCode,
  onSelectCptCode,
  suggestedCptCodes = [],
  onSubmit,
  loadingDocumentation = false,
}) => {
  const [tabValue, setTabValue] = useState(0);

  const handleTabChange = useCallback((event, newValue) => {
    setTabValue(newValue);
  }, []);

  const handleSubmit = useCallback(() => {
    onSubmit();
  }, [onSubmit]);

  return (
    <Dialog
      open={open}
      onClose={() => !loadingDocumentation && onClose()}
      maxWidth="lg"
      fullWidth
    >
      <DialogTitle>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          Clinical Documentation
          {selectedSession && (
            <Typography variant="subtitle1" color="textSecondary">
              {selectedSession.patient_name} • {new Date(selectedSession.session_date).toLocaleString()}
            </Typography>
          )}
        </Box>
      </DialogTitle>
      <DialogContent>
        {loadingDocumentation ? (
          <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', py: 4 }}>
            <CircularProgress size={40} sx={{ mb: 2 }} />
            <Typography variant="body1" color="textSecondary">
              Loading clinical documentation...
            </Typography>
          </Box>
        ) : (
          <Box>
            <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
              <Tabs value={tabValue} onChange={handleTabChange}>
                <Tab label="Assessment & Diagnosis" />
                <Tab label="Treatment Plan" />
                <Tab label="Medical Codes" />
                <Tab label="Notes" />
              </Tabs>
            </Box>

            {tabValue === 0 && (
              <AssessmentTab formData={formData} onFormChange={onFormChange} />
            )}
            {tabValue === 1 && (
              <TreatmentTab formData={formData} onFormChange={onFormChange} />
            )}
            {tabValue === 2 && (
              <CodesTab 
                formData={formData} 
                onFormChange={onFormChange}
                onAddDsmCode={onAddDsmCode}
                onAddIcdCode={onAddIcdCode}
                onRemoveDsmCode={onRemoveDsmCode}
                onRemoveIcdCode={onRemoveIcdCode}
                onSelectCptCode={onSelectCptCode}
                suggestedCptCodes={suggestedCptCodes}
              />
            )}
            {tabValue === 3 && (
              <NotesTab formData={formData} onFormChange={onFormChange} />
            )}
          </Box>
        )}
      </DialogContent>
      <DialogActions>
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
          data-testid="save-clinical-docs-btn"
          startIcon={loadingDocumentation ? <CircularProgress size={16} /> : null}
        >
          {loadingDocumentation ? 'Saving...' : 'Save Documentation'}
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default React.memo(ClinicalDocumentationDialog);
