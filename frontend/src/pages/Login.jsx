import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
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
  const [wipMessage, setWipMessage] = useState('');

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

  const handleWipClick = (event, message) => {
    setWipAnchor(event.currentTarget);
    setWipMessage(message);
  };

  const handleWipClose = () => {
    setWipAnchor(null);
    setWipMessage('');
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
            <Link
              to="/docs"
              className="docs-link"
            >
              Access user guide and documentation →
            </Link>
          </p>
        </div>

        <div className="login-footer">
          {/* 
            HIPAA-Aligned Badge with WIP indicator
            We implement HIPAA technical safeguards but have not completed a formal audit
          */}
          <div style={{ position: 'relative', display: 'inline-block', marginBottom: '12px' }}>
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
                  alt="HIPAA-Aligned - Work in Progress"
                  width="140"
                  height="50"
                />
              </div>
            </a>
            {/* WIP Icon - click for compliance status */}
            <Tooltip title="HIPAA Compliance Status">
              <IconButton
                size="small"
                onClick={(e) => handleWipClick(e, 'hipaa')}
                sx={{
                  position: 'absolute',
                  top: -8,
                  right: -8,
                  bgcolor: '#FFF9C4',
                  border: '1px solid #F9A825',
                  width: 24,
                  height: 24,
                  '&:hover': {
                    bgcolor: '#FFF59D',
                    borderColor: '#F57F17'
                  }
                }}
              >
                <Construction sx={{ fontSize: 14, color: '#F57F17' }} />
              </IconButton>
            </Tooltip>
          </div>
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
                onClick={(e) => handleWipClick(e, 'google-auth')}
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

      {/* WIP Popover - reusable for both Google Auth and HIPAA */}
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
            maxWidth: wipMessage === 'hipaa' ? 400 : 320,
            p: wipMessage === 'hipaa' ? 3 : 2,
            bgcolor: wipMessage === 'hipaa' ? '#e3f2fd' : '#FFF9C4',
            border: wipMessage === 'hipaa' ? '2px solid #1976d2' : '2px solid #F9A825',
            boxShadow: wipMessage === 'hipaa' ? '0 4px 12px rgba(25, 118, 210, 0.3)' : '0 4px 12px rgba(249, 168, 37, 0.3)'
          }
        }}
      >
        {wipMessage === 'hipaa' ? (
          <Box>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
              <Construction sx={{ color: '#F57F17', fontSize: 24 }} />
              <Typography variant="h6" sx={{ fontWeight: 600, color: '#1565c0' }}>
                ⚕️ HIPAA Compliance Status 🚧
              </Typography>
            </Box>

            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1, color: '#1565c0' }}>
              Technical Safeguards Implemented:
            </Typography>
            <Box component="ul" sx={{ pl: 2, mb: 2, '& li': { color: '#424242', fontSize: '0.875rem', mb: 0.5 } }}>
              <li>✓ Encryption in transit & at rest</li>
              <li>✓ Access controls & authentication</li>
              <li>✓ Audit logging</li>
              <li>✓ Multi-clinic data isolation</li>
            </Box>

            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1, color: '#f57c00' }}>
              ⚠️ Work in Progress:
            </Typography>
            <Box component="ul" sx={{ pl: 2, mb: 2, '& li': { color: '#424242', fontSize: '0.875rem', mb: 0.5 } }}>
              <li>• Formal HIPAA audit (not yet completed)</li>
              <li>• Full compliance documentation</li>
              <li>• BAA templates</li>
            </Box>

            <Typography variant="body2" sx={{ color: '#424242', mb: 2, fontSize: '0.875rem' }}>
              We implement HIPAA technical requirements but have not completed a formal compliance audit.
              Consult your compliance officer before handling PHI.
            </Typography>

            <Box sx={{ display: 'flex', gap: 1, pt: 1, borderTop: '1px solid #90caf9' }}>
              <a
                href="https://discord.gg/SwE7zq8fbF"
                target="_blank"
                rel="noopener noreferrer"
                style={{
                  fontSize: '0.75rem',
                  color: '#1976d2',
                  textDecoration: 'none',
                  fontWeight: 600
                }}
              >
                💬 Questions? Join our Discord
              </a>
            </Box>
          </Box>
        ) : (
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
        )}
      </Popover>
    </div>
  );
};

export default Login;

