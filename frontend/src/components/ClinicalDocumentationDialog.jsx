import React, { useCallback } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  CircularProgress,
  Divider,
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
            <Box sx={{ maxHeight: '70vh', overflowY: 'auto' }}>
              {/* Assessment & Diagnosis Section */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', color: 'primary.main' }}>
                  Assessment & Diagnosis
                </Typography>
                <AssessmentTab formData={formData} onFormChange={onFormChange} />
            </Box>

              <Divider sx={{ my: 3 }} />

              {/* Treatment Plan Section */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', color: 'primary.main' }}>
                  Treatment Plan
                </Typography>
              <TreatmentTab formData={formData} onFormChange={onFormChange} />
              </Box>

              <Divider sx={{ my: 3 }} />

              {/* Medical Codes Section */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', color: 'primary.main' }}>
                  Medical Codes
                </Typography>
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
              </Box>

              <Divider sx={{ my: 3 }} />

              {/* Notes Section */}
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 'bold', color: 'primary.main' }}>
                  Session Notes
                </Typography>
              <NotesTab formData={formData} onFormChange={onFormChange} />
              </Box>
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
