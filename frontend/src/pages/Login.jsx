import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { login, clearError } from '../store/slices/authSlice';
import { useTheme } from '../contexts/ThemeContext';
import PasswordField from '../components/PasswordField';
import TurtleLogo from '../components/TurtleLogo';
import { Construction } from '@mui/icons-material';
import { Popover, Box, Typography, IconButton, Tooltip } from '@mui/material';
import './Login.css';

const Login = () => {
  const [credentials, setCredentials] = useState({
    username: '',
    password: '',
    rememberMe: false,
  });
  const [formErrors, setFormErrors] = useState({});
  const [isLoading, setIsLoading] = useState(false);
  const [wipAnchor, setWipAnchor] = useState(null);

  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { isAuthenticated, error, user } = useSelector((state) => state.auth);
  const { colors } = useTheme();

  useEffect(() => {
    console.log('Login component mounted/updated - error:', error, 'isAuthenticated:', isAuthenticated);
  });

  useEffect(() => {
    // Redirect if already authenticated
    if (isAuthenticated && user) {
      console.log('User is authenticated, redirecting to dashboard');
      navigate('/dashboard');
    }
  }, [isAuthenticated, user, navigate]);

  const validateForm = () => {
    const errors = {};
    if (!credentials.username.trim()) {
      errors.username = 'Username or email is required';
    }
    if (!credentials.password) {
      errors.password = 'Password is required';
    } else if (credentials.password.length < 6) {
      errors.password = 'Password must be at least 6 characters';
    }
    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setCredentials((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
    // Clear field-specific validation error
    if (formErrors[name]) {
      setFormErrors((prev) => ({ ...prev, [name]: '' }));
    }
    // Clear login error when user starts typing
    if (error && (name === 'username' || name === 'password')) {
      console.log('Clearing error because user is typing');
      dispatch(clearError());
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !isLoading) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleSubmit = async (e) => {
    if (e) {
      e.preventDefault();
      e.stopPropagation();
    }

    console.log('Form submitted - isLoading:', isLoading);

    // Prevent double submission
    if (isLoading) {
      console.log('Already loading, ignoring submission');
      return false;
    }

    if (!validateForm()) {
      console.log('Form validation failed');
      return false;
    }

    setIsLoading(true);

    try {
      console.log('Attempting login...');
      const result = await dispatch(
        login({
          username: credentials.username,
          password: credentials.password,
          remember_me: credentials.rememberMe,
        })
      ).unwrap();

      console.log('Login successful:', result);

      // Store remember me preference
      if (credentials.rememberMe) {
        localStorage.setItem('remember_me', 'true');
      } else {
        localStorage.removeItem('remember_me');
      }

      // Redirect to dashboard
      navigate('/dashboard');
    } catch (err) {
      console.error('Login failed - error caught:', err);
      // Error is handled by Redux state and will be displayed
      // Don't do anything else - form inputs should remain filled
    } finally {
      console.log('Setting loading to false');
      setIsLoading(false);
    }
  };

  const handleForgotPassword = () => {
    // Phase 2: Navigate to forgot password page
    alert('Password reset will be implemented in Phase 2 with Firebase');
  };

  const handleWipClick = (event) => {
    setWipAnchor(event.currentTarget);
  };

  const handleWipClose = () => {
    setWipAnchor(null);
  };

  return (
    <div 
      className="login-container"
      style={{
        background: colors.gradient,
      }}
    >
      <div className="login-card">
        <div className="login-header">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px', marginBottom: '8px' }}>
            <TurtleLogo color={colors.primary} size={48} />
            <h1 style={{ color: colors.primary, margin: 0 }}>Turtle RCM</h1>
          </div>
          <p>Behavioral Health RCM Platform</p>
        </div>

        <div className="login-form">
          <div className="form-group">
            <label htmlFor="username">Username or Email</label>
            <input
              type="text"
              id="username"
              name="username"
              value={credentials.username}
              onChange={handleChange}
              className={formErrors.username ? 'error' : ''}
              placeholder="Enter your username or email"
              disabled={isLoading}
              autoComplete="username"
              style={{
                borderColor: formErrors.username ? '#ef4444' : colors.border,
                '&:focus': {
                  borderColor: colors.primary,
                  boxShadow: `0 0 0 3px ${colors.primary}20`,
                }
              }}
            />
            {formErrors.username && (
              <span className="error-message">{formErrors.username}</span>
            )}
          </div>

          <PasswordField
            id="password"
            name="password"
            value={credentials.password}
            onChange={handleChange}
            onKeyPress={handleKeyPress}
            placeholder="Enter your password"
            disabled={isLoading}
            autoComplete="current-password"
            error={!!formErrors.password}
            errorMessage={formErrors.password}
            required
          />

          <div className="form-options">
            <label className="remember-me">
              <input
                type="checkbox"
                name="rememberMe"
                checked={credentials.rememberMe}
                onChange={handleChange}
                disabled={isLoading}
              />
              <span>Remember me</span>
            </label>

            <button
              type="button"
              className="forgot-password-link"
              onClick={handleForgotPassword}
              disabled={isLoading}
              style={{ color: colors.primary }}
            >
              Forgot password?
            </button>
          </div>

          {error && (
            <div className="error-banner">
              <span className="error-icon">⚠️</span>
              <span>{error}</span>
            </div>
          )}

          <button
            type="button"
            className="login-button"
            disabled={isLoading}
            onClick={(e) => handleSubmit(e)}
            style={{
              background: colors.gradient,
              '&:hover': {
                filter: 'brightness(1.1)',
              }
            }}
          >
            {isLoading ? (
              <span className="loading-spinner">Signing in...</span>
            ) : (
              'Sign In'
            )}
          </button>

          <p
            style={{
              marginTop: '16px',
              textAlign: 'center',
              color: '#9ca3af',
              fontSize: '13px',
              fontStyle: 'italic',
              fontWeight: '400',
            }}
          >
            Log in to access user guide and documentation
          </p>
        </div>

        <div className="login-footer">
          {/* 
            IMPORTANT: Only display HIPAA badge after completing compliance requirements:
            - Business Associate Agreements (BAAs) with all vendors
            - HIPAA Security Rule implementation (access controls, encryption, audit logs)
            - HIPAA Privacy Rule implementation (data handling procedures)
            - Risk assessment and mitigation plan
            - Staff training on HIPAA requirements
            - Incident response plan
            See: docs/HIPAA_COMPLIANCE_CHECKLIST.md
            
            Badge inspired by HIPAA Journal compliance badges
            Usage requires linking to patient rights information
          */}
          <a 
            href="https://www.hipaajournal.com/hipaa-right-of-access/" 
            target="_blank" 
            rel="noopener noreferrer"
            className="hipaa-badge-link"
            title="Learn about your HIPAA privacy rights"
          >
            <div className="hipaa-badge">
              <img 
                src="/hipaa-badge.svg" 
                alt="HIPAA Compliant - Click to learn about your privacy rights"
                width="140"
                height="50"
              />
            </div>
          </a>
          <p className="hipaa-attribution">
            Your health information is protected under HIPAA regulations.
            <br />
            <a 
              href="https://www.hipaajournal.com/hipaa-right-of-access/" 
              target="_blank" 
              rel="noopener noreferrer"
              className="patient-rights-link"
            >
              Learn about your patient rights →
            </a>
          </p>
          <div style={{ marginTop: '16px', display: 'flex', alignItems: 'center', gap: '8px', justifyContent: 'center' }}>
            <p className="phase-notice" style={{ margin: 0 }}>
              Google Auth
            </p>
            <Tooltip title="Work in Progress">
              <IconButton
                size="small"
                onClick={handleWipClick}
                sx={{
                  color: '#424242',
                  bgcolor: '#FFF9C4',
                  border: '1px solid #F9A825',
                  '&:hover': {
                    bgcolor: '#FFF59D',
                    color: '#212121'
                  }
                }}
              >
                <Construction fontSize="small" />
              </IconButton>
            </Tooltip>
          </div>
        </div>
      </div>

      {/* WIP Popover */}
      <Popover
        open={Boolean(wipAnchor)}
        anchorEl={wipAnchor}
        onClose={handleWipClose}
        anchorOrigin={{
          vertical: 'bottom',
          horizontal: 'center',
        }}
        transformOrigin={{
          vertical: 'top',
          horizontal: 'center',
        }}
        PaperProps={{
          sx: {
            maxWidth: 320,
            p: 2,
            bgcolor: '#FFF9C4',
            border: '2px solid #F9A825',
            boxShadow: '0 4px 12px rgba(249, 168, 37, 0.3)'
          }
        }}
      >
        <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1 }}>
          <Construction sx={{ color: '#F57F17', fontSize: 20, mt: 0.5 }} />
          <Box>
            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1, color: '#424242' }}>
              Work in Progress
            </Typography>
            <Typography variant="body2" sx={{ color: '#616161' }}>
              Connect Firebase here
            </Typography>
          </Box>
        </Box>
      </Popover>
    </div>
  );
};

export default Login;

