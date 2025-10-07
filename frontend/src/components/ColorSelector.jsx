import React, { useState } from 'react';
import {
  Box,
  Button,
  Popover,
  Typography,
  TextField,
  InputAdornment,
  Tooltip,
} from '@mui/material';
import {
  Palette as PaletteIcon,
  ColorLens as ColorLensIcon,
} from '@mui/icons-material';
import { useTheme } from '../contexts/ThemeContext';

const ColorSelector = () => {
  const { colors, customColor, changeCustomColor } = useTheme();
  const [anchorEl, setAnchorEl] = useState(null);
  const [customColorInput, setCustomColorInput] = useState(customColor);

  const handleClick = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleClose = () => {
    setAnchorEl(null);
  };

  const handleCustomColorChange = (event) => {
    const color = event.target.value;
    setCustomColorInput(color);
    
    // Validate hex color
    if (/^#[0-9A-F]{6}$/i.test(color)) {
      changeCustomColor(color);
    }
  };

  const open = Boolean(anchorEl);

  return (
    <>
      <Tooltip title="Change Theme Color">
        <Button
          onClick={handleClick}
          variant="outlined"
          startIcon={<PaletteIcon />}
          sx={{
            color: colors.text,
            borderColor: colors.border,
            backgroundColor: colors.cardBackground,
            '&:hover': {
              backgroundColor: colors.hover,
              borderColor: colors.primary,
            },
            fontWeight: 600,
            textTransform: 'none',
            minWidth: '120px',
          }}
        >
          Theme
        </Button>
      </Tooltip>

      <Popover
        open={open}
        anchorEl={anchorEl}
        onClose={handleClose}
        anchorOrigin={{
          vertical: 'bottom',
          horizontal: 'right',
        }}
        transformOrigin={{
          vertical: 'top',
          horizontal: 'right',
        }}
        PaperProps={{
          sx: {
            p: 2,
            minWidth: 280,
            borderRadius: 2,
            boxShadow: '0 10px 40px rgba(0, 0, 0, 0.2)',
          },
        }}
      >
        <Typography variant="h6" sx={{ mb: 2, fontWeight: 600, color: colors.text }}>
          Choose Theme Color
        </Typography>
        <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
          <TextField
            size="small"
            value={customColorInput}
            onChange={handleCustomColorChange}
            placeholder="#667eea"
            sx={{
              flexGrow: 1,
              '& .MuiOutlinedInput-root': {
                borderRadius: 1,
              },
            }}
            InputProps={{
              startAdornment: (
                <InputAdornment position="start">
                  <ColorLensIcon sx={{ fontSize: 20, color: colors.textSecondary }} />
                </InputAdornment>
              ),
            }}
          />
          <Box
            sx={{
              width: 40,
              height: 40,
              borderRadius: 1,
              background: customColor,
              border: `2px solid ${colors.border}`,
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
            onClick={() => {
              const input = document.createElement('input');
              input.type = 'color';
              input.value = customColor;
              input.onchange = (e) => {
                const color = e.target.value;
                setCustomColorInput(color);
                changeCustomColor(color);
              };
              input.click();
            }}
          >
            <ColorLensIcon sx={{ color: 'white', fontSize: 20 }} />
          </Box>
        </Box>

        <Typography variant="caption" sx={{ mt: 1, display: 'block', color: colors.textSecondary }}>
          Choose a custom color or use the color picker
        </Typography>
      </Popover>
    </>
  );
};

export default ColorSelector;
