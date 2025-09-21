import React from 'react';
import {
  Box,
  Grid,
  TextField,
  Typography,
  Card,
  CardContent,
  Button,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
} from '@mui/material';
import { Add, Delete } from '@mui/icons-material';

const MedicalCodeInput = ({
  title,
  codeField,
  descriptionField,
  addedCodesField,
  formData,
  onFormChange,
  onAddCode,
  onRemoveCode,
}) => {
  const addedCodes = formData[addedCodesField] || [];

  return (
    <Grid item xs={12} md={6}>
      <Typography variant="h6" gutterBottom>{title}</Typography>
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Grid container spacing={2}>
            <Grid item xs={6}>
              <TextField
                fullWidth
                label={`${title} Code`}
                value={formData[codeField]}
                onChange={(e) => onFormChange(codeField, e.target.value)}
                size="small"
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                fullWidth
                label="Description"
                value={formData[descriptionField]}
                onChange={(e) => onFormChange(descriptionField, e.target.value)}
                size="small"
              />
            </Grid>
            <Grid item xs={12}>
              <Button
                onClick={onAddCode}
                variant="contained"
                size="small"
                startIcon={<Add />}
                disabled={!formData[codeField]?.trim()}
              >
                Add {title} Code
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Added Codes Display */}
      {addedCodes.length > 0 && (
        <Card sx={{ mt: 2 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Added {title} Codes
            </Typography>
            <List dense>
              {addedCodes.map((code) => (
                <ListItem key={code.id} divider>
                  <ListItemText
                    primary={code.code}
                    secondary={code.description}
                  />
                  <ListItemSecondaryAction>
                    <IconButton
                      edge="end"
                      aria-label="delete"
                      onClick={() => onRemoveCode(code.id)}
                      size="small"
                    >
                      <Delete />
                    </IconButton>
                  </ListItemSecondaryAction>
                </ListItem>
              ))}
            </List>
          </CardContent>
        </Card>
      )}
    </Grid>
  );
};

export default React.memo(MedicalCodeInput);
