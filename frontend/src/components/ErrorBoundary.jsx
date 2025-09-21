/**
 * Error Boundary Component for catching and displaying errors
 */

import React from 'react';
import {
  Alert,
  AlertTitle,
  Box,
  Button,
  Typography,
  Collapse,
  IconButton,
  Card,
  CardContent
} from '@mui/material';
import {
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Refresh as RefreshIcon,
  ExpandMore as ExpandMoreIcon,
  ExpandLess as ExpandLessIcon
} from '@mui/icons-material';

/**
 * Error Display Component
 */
export const ErrorDisplay = ({ 
  error, 
  onRetry, 
  onDismiss, 
  showDetails = false,
  context = 'Error',
  retryCount = 0,
  isFallback = false,
  warning = null
}) => {
  const [showErrorDetails, setShowErrorDetails] = React.useState(showDetails);

  if (!error && !warning) return null;

  const getErrorSeverity = () => {
    if (error?.type === 'NETWORK_OFFLINE') return 'warning';
    if (error?.type === 'SERVER_ERROR') return 'error';
    if (error?.type === 'UNAUTHORIZED') return 'warning';
    if (error?.type === 'FORBIDDEN') return 'error';
    if (isFallback) return 'info';
    return 'error';
  };

  const getErrorIcon = () => {
    if (error?.type === 'NETWORK_OFFLINE') return <WarningIcon />;
    if (isFallback) return <InfoIcon />;
    return <ErrorIcon />;
  };

  const getErrorTitle = () => {
    if (error?.type === 'NETWORK_OFFLINE') return 'Offline';
    if (error?.type === 'SERVER_ERROR') return 'Server Error';
    if (error?.type === 'UNAUTHORIZED') return 'Session Expired';
    if (error?.type === 'FORBIDDEN') return 'Access Denied';
    if (isFallback) return 'Using Fallback Data';
    return 'Error';
  };

  const getErrorMessage = () => {
    if (warning) return warning;
    if (error?.userMessage) return error.userMessage;
    if (error?.message) return error.message;
    return 'An unexpected error occurred';
  };

  return (
    <Box sx={{ mb: 2 }}>
      {/* Warning for fallback data */}
      {warning && !error && (
        <Alert 
          severity="info" 
          icon={<InfoIcon />}
          onClose={onDismiss}
          sx={{ mb: 1 }}
        >
          {warning}
        </Alert>
      )}

      {/* Main error display */}
      {error && (
        <Alert 
          severity={getErrorSeverity()}
          icon={getErrorIcon()}
          action={
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              {onRetry && (
                <Button
                  color="inherit"
                  size="small"
                  startIcon={<RefreshIcon />}
                  onClick={onRetry}
                  disabled={retryCount >= 3}
                >
                  {retryCount > 0 ? `Retry (${retryCount}/3)` : 'Retry'}
                </Button>
              )}
              {onDismiss && (
                <Button
                  color="inherit"
                  size="small"
                  onClick={onDismiss}
                >
                  Dismiss
                </Button>
              )}
              <IconButton
                size="small"
                onClick={() => setShowErrorDetails(!showErrorDetails)}
              >
                {showErrorDetails ? <ExpandLessIcon /> : <ExpandMoreIcon />}
              </IconButton>
            </Box>
          }
        >
          <AlertTitle>{getErrorTitle()}</AlertTitle>
          {getErrorMessage()}
          
          {/* Error details */}
          <Collapse in={showErrorDetails}>
            <Card sx={{ mt: 2, bgcolor: 'background.paper' }}>
              <CardContent>
                <Typography variant="subtitle2" gutterBottom>
                  Error Details
                </Typography>
                <Typography variant="body2" component="pre" sx={{ 
                  fontFamily: 'monospace', 
                  fontSize: '0.75rem',
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word'
                }}>
                  {JSON.stringify({
                    type: error.type,
                    context: error.context,
                    statusCode: error.statusCode,
                    timestamp: error.timestamp,
                    message: error.message
                  }, null, 2)}
                </Typography>
              </CardContent>
            </Card>
          </Collapse>
        </Alert>
      )}
    </Box>
  );
};

/**
 * Loading State Component
 */
export const LoadingState = ({ 
  message = 'Loading...', 
  showRetry = false, 
  onRetry,
  retryCount = 0 
}) => (
  <Box sx={{ 
    display: 'flex', 
    flexDirection: 'column',
    alignItems: 'center', 
    justifyContent: 'center', 
    p: 4,
    gap: 2
  }}>
    <Typography variant="h6" color="text.secondary">
      {message}
    </Typography>
    {showRetry && onRetry && (
      <Button
        variant="outlined"
        startIcon={<RefreshIcon />}
        onClick={onRetry}
        disabled={retryCount >= 3}
      >
        {retryCount > 0 ? `Retry (${retryCount}/3)` : 'Retry'}
      </Button>
    )}
  </Box>
);

/**
 * Empty State Component
 */
export const EmptyState = ({ 
  message = 'No data available',
  action = null,
  icon = null
}) => (
  <Box sx={{ 
    display: 'flex', 
    flexDirection: 'column',
    alignItems: 'center', 
    justifyContent: 'center', 
    p: 4,
    gap: 2
  }}>
    {icon}
    <Typography variant="h6" color="text.secondary">
      {message}
    </Typography>
    {action}
  </Box>
);

/**
 * Network Status Indicator
 */
export const NetworkStatusIndicator = ({ isOnline, onRetry }) => {
  if (isOnline) return null;

  return (
    <Alert 
      severity="warning" 
      icon={<WarningIcon />}
      action={
        onRetry && (
          <Button
            color="inherit"
            size="small"
            startIcon={<RefreshIcon />}
            onClick={onRetry}
          >
            Retry
          </Button>
        )
      }
      sx={{ mb: 2 }}
    >
      <AlertTitle>Offline</AlertTitle>
      You are currently offline. Some features may not be available.
    </Alert>
  );
};

/**
 * Error Boundary Class Component
 */
export class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { 
      hasError: false, 
      error: null, 
      errorInfo: null 
    };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true };
  }

  componentDidCatch(error, errorInfo) {
    this.setState({
      error,
      errorInfo
    });
    
    // Log error to console in development
    if (process.env.NODE_ENV === 'development') {
      console.error('ErrorBoundary caught an error:', error, errorInfo);
    }
  }

  handleRetry = () => {
    this.setState({ 
      hasError: false, 
      error: null, 
      errorInfo: null 
    });
  };

  render() {
    if (this.state.hasError) {
      return (
        <Box sx={{ p: 3 }}>
          <ErrorDisplay
            error={{
              type: 'RENDER_ERROR',
              message: 'Something went wrong while rendering this component',
              userMessage: 'An unexpected error occurred. Please try refreshing the page.',
              context: 'ErrorBoundary'
            }}
            onRetry={this.handleRetry}
            showDetails={true}
          />
        </Box>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
