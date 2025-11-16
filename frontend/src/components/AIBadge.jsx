import React from 'react';
import { Chip, Tooltip } from '@mui/material';
import { AutoAwesome } from '@mui/icons-material';

/**
 * Unified AI Badge Component
 * 
 * Displays a consistent AI indicator across the application with optional tooltips
 * 
 * @param {string} variant - 'chip' | 'icon' (default: 'chip')
 * @param {string} label - Custom label text (default: 'AI-Assisted')
 * @param {string} size - 'small' | 'medium' (default: 'small')
 * @param {string} color - MUI color (default: 'primary')
 * @param {string} message - Optional specific message for tooltip
 * @param {object} sx - Additional sx props
 */
const AIBadge = ({
  variant = 'chip',
  label = 'AI-Assisted',
  size = 'small',
  color = 'primary',
  message = null,
  sx = {},
  ...props
}) => {
  const genericMessage = 'This feature uses AI to assist you. AI suggestions should be reviewed by a licensed professional before use.';
  const tooltipMessage = message || genericMessage;

  if (variant === 'icon') {
    return (
      <Tooltip title={tooltipMessage} arrow placement="top">
        <AutoAwesome 
          color={color} 
          sx={{ 
            fontSize: size === 'small' ? 18 : 24,
            ...sx 
          }}
          {...props}
        />
      </Tooltip>
    );
  }

  return (
    <Tooltip title={tooltipMessage} arrow placement="top">
      <Chip
        icon={<AutoAwesome />}
        label={label}
        size={size}
        color={color}
        variant="outlined"
        sx={{ 
          fontSize: size === 'small' ? '0.7rem' : '0.8rem',
          transition: 'all 0.2s ease-in-out',
          '&:hover': {
            transform: 'scale(0.96)',
            backgroundColor: 'action.hover',
            boxShadow: 1,
          },
          ...sx 
        }}
        {...props}
      />
    </Tooltip>
  );
};

export default AIBadge;

