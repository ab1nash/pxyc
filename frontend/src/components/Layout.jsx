import React, { useState } from 'react';
import {
  AppBar,
  Toolbar,
  Typography,
  Drawer,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Box,
  CssBaseline,
  IconButton,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Alert,
  CircularProgress,
} from '@mui/material';
import TurtleLogo from './TurtleLogo';
import {
  Dashboard as DashboardIcon,
  People as PeopleIcon,
  Schedule as ScheduleIcon,
  MedicalServices as MedicalIcon,
  Receipt as ClaimsIcon,
  AdminPanelSettings as UserManagementIcon,
  SmartToy as AIManagementIcon,
  Gavel as PolicyIcon,
  Menu as MenuIcon,
  ChevronLeft as ChevronLeftIcon,
  Business as BusinessIcon,
  Logout as LogoutIcon,
  Favorite as FeedbackIcon,
  Settings as SettingsIcon,
  MenuBook as BookIcon,
} from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import { logout } from '../store/slices/authSlice';
import { getClinicDisplayName } from '../utils/clinicUtils';
import { useTheme } from '../contexts/ThemeContext';
import { openDocs } from '../utils/docsHelper';

const drawerWidth = 240;
const collapsedDrawerWidth = 64;

const menuItems = [
  { text: 'Dashboard', icon: <DashboardIcon />, path: '/' },
  { text: 'Patient Intake', icon: <PeopleIcon />, path: '/patients' },
  { text: 'Appointments', icon: <ScheduleIcon />, path: '/schedule' },
  { text: 'Session Coding', icon: <MedicalIcon />, path: '/medical-coding' },
  { text: 'Claims', icon: <ClaimsIcon />, path: '/claims' },
  { text: 'AI Services', icon: <AIManagementIcon />, path: '/ai-management', adminOnly: true },
  { text: 'Billing Rules', icon: <PolicyIcon />, path: '/rules-management', adminOnly: true },
  { text: 'Admin', icon: <UserManagementIcon />, path: '/user-management', adminOnly: true },
];

const Layout = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const dispatch = useDispatch();
  const [isCollapsed, setIsCollapsed] = useState(false);
  const [feedbackOpen, setFeedbackOpen] = useState(false);
  const [feedbackMessage, setFeedbackMessage] = useState('');
  const [feedbackSubmitting, setFeedbackSubmitting] = useState(false);
  const [feedbackError, setFeedbackError] = useState('');
  const [feedbackSuccess, setFeedbackSuccess] = useState(false);
  const { user } = useSelector((state) => state.auth);
  const { colors } = useTheme();

  const toggleDrawer = () => {
    setIsCollapsed(!isCollapsed);
  };

  const handleLogout = async () => {
    await dispatch(logout());
    navigate('/login');
  };

  const handleFeedbackOpen = () => {
    setFeedbackOpen(true);
    setFeedbackError('');
    setFeedbackSuccess(false);
    setFeedbackMessage('');
  };

  const handleFeedbackClose = () => {
    setFeedbackOpen(false);
    setFeedbackMessage('');
    setFeedbackError('');
    setFeedbackSuccess(false);
  };

  const handleFeedbackSubmit = async () => {
    if (!feedbackMessage.trim() || feedbackMessage.length < 10) {
      setFeedbackError('Please enter at least 10 characters');
      return;
    }

    setFeedbackSubmitting(true);
    setFeedbackError('');

    try {
      const token = localStorage.getItem('access_token');

      // Use relative URL to work with load balancer
      const response = await fetch('/api/v1/feedback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          message: feedbackMessage,
          category: 'general',
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to submit feedback');
      }

      setFeedbackSuccess(true);
      setTimeout(() => {
        handleFeedbackClose();
      }, 2000);

    } catch (error) {
      setFeedbackError(error.message);
    } finally {
      setFeedbackSubmitting(false);
    }
  };

  const clinicName = user?.clinic_id ? getClinicDisplayName(user.clinic_id) : 'Unknown Clinic';

  // Filter menu items based on user role
  const visibleMenuItems = menuItems.filter(item =>
    !item.adminOnly || user?.role === 'admin'
  );

  return (
    <Box sx={{ display: 'flex' }}>
      <CssBaseline />
      <AppBar
        position="fixed"
        sx={{
          width: `calc(100% - ${isCollapsed ? collapsedDrawerWidth : drawerWidth}px)`,
          ml: `${isCollapsed ? collapsedDrawerWidth : drawerWidth}px`,
          transition: 'width 0.3s cubic-bezier(0.4, 0, 0.2, 1), margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          background: colors.gradient,
          boxShadow: '0 4px 20px rgba(0, 0, 0, 0.1)',
        }}
      >
        <Toolbar>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, flexGrow: 1 }}>
            <TurtleLogo color={colors.primary} size={32} />
            <Typography variant="h6" noWrap component="div" sx={{ fontWeight: 600 }}>
              Turtle RCM for Behavioral Health
            </Typography>
          </Box>

          {/* User info and actions */}
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Typography variant="body2" sx={{ color: 'white', fontWeight: 500 }}>
              {user?.full_name || user?.username}
            </Typography>

            {/* Settings button for admin users */}
            {user?.role === 'admin' && (
              <Tooltip title="Admin Settings">
                <IconButton
                  color="inherit"
                  onClick={() => navigate('/user-management')}
                  sx={{
                    '&:hover': {
                      backgroundColor: 'rgba(255, 255, 255, 0.1)',
                    },
                  }}
                >
                  <SettingsIcon />
                </IconButton>
              </Tooltip>
            )}

            <Tooltip title="Logout">
              <IconButton
                color="inherit"
                onClick={handleLogout}
                sx={{
                  '&:hover': {
                    backgroundColor: 'rgba(255, 255, 255, 0.1)',
                  },
                }}
              >
                <LogoutIcon />
              </IconButton>
            </Tooltip>
          </Box>
        </Toolbar>
      </AppBar>
      
      <Drawer
        sx={{
          width: isCollapsed ? collapsedDrawerWidth : drawerWidth,
          flexShrink: 0,
          transition: 'width 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          '& .MuiDrawer-paper': {
            width: isCollapsed ? collapsedDrawerWidth : drawerWidth,
            boxSizing: 'border-box',
            transition: 'width 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            overflowX: 'hidden',
            overflowY: 'hidden',
            borderRight: '1px solid',
            borderColor: colors.border,
            background: colors.cardBackground,
            boxShadow: '2px 0 10px rgba(0, 0, 0, 0.1)',
          },
        }}
        variant="permanent"
        anchor="left"
      >
        <Toolbar>
          <Box sx={{
            display: 'flex',
            alignItems: 'center',
            width: '100%',
            justifyContent: isCollapsed ? 'center' : 'space-between'
          }}>
            {!isCollapsed && (
              <Typography variant="h6" noWrap>
                Menu
              </Typography>
            )}
            <IconButton
              onClick={toggleDrawer}
              sx={{
                color: 'inherit'
              }}
            >
              {isCollapsed ? <MenuIcon /> : <ChevronLeftIcon />}
            </IconButton>
          </Box>
        </Toolbar>
        <Box sx={{
          overflowY: 'auto',
          overflowX: 'hidden',
          display: 'flex',
          flexDirection: 'column',
          height: '100%'
        }}>
          <List sx={{
            flexGrow: 1,
            overflowX: 'hidden',
            width: '100%'
          }}>
            {visibleMenuItems.map((item) => {
              // Check if this item is selected
              // For Dashboard, match both '/' and '/dashboard' paths
              const isSelected = item.path === '/'
                ? (location.pathname === '/' || location.pathname === '/dashboard')
                : location.pathname === item.path;

              return (
              <Tooltip
                key={item.text}
                title={isCollapsed ? item.text : ''}
                placement="right"
                arrow
              >
                <ListItem
                  button
                  onClick={() => navigate(item.path)}
                    selected={isSelected}
                  sx={{
                    minHeight: 48,
                    justifyContent: isCollapsed ? 'center' : 'flex-start',
                    px: isCollapsed ? 1.5 : 2,
                    transition: 'all 0.2s ease-in-out',
                    borderRadius: 1,
                    margin: '4px 8px',
                    width: 'calc(100% - 16px)',
                    maxWidth: 'calc(100% - 16px)',
                    overflow: 'hidden',
                    '&:hover': {
                      backgroundColor: colors.hover,
                      '& .MuiListItemIcon-root': {
                        color: colors.primary,
                      },
                    },
                    '&.Mui-selected': {
                      background: colors.gradient,
                      color: 'white',
                      '&:hover': {
                        background: colors.gradient,
                        filter: 'brightness(1.1)',
                      },
                      '& .MuiListItemIcon-root': {
                        color: 'white',
                      },
                    },
                  }}
                >
                  <ListItemIcon
                    sx={{
                      minWidth: isCollapsed ? 'auto' : 56,
                      justifyContent: 'center',
                    }}
                  >
                    {item.icon}
                  </ListItemIcon>
                  {!isCollapsed && <ListItemText primary={item.text} />}
                </ListItem>
              </Tooltip>
              )
            }
            )}
          </List>

          {/* Bottom section with feedback and clinic info */}
          <Box sx={{
            mt: 'auto', 
            width: '100%',
            borderTop: '1px solid',
            borderColor: 'divider',
            backgroundColor: 'background.paper',
            p: 1,
          }}>
            {/* Documentation link */}
            <Tooltip
              title={isCollapsed ? 'Documentation' : ''}
              placement="right"
              arrow
            >
              <Box
                onClick={() => openDocs()}
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: isCollapsed ? 'center' : 'flex-start',
                  gap: 1,
                  color: 'text.secondary',
                  fontSize: '0.875rem',
                  fontWeight: 500,
                  cursor: 'pointer',
                  py: 1,
                  px: 1,
                  borderRadius: 1,
                  transition: 'background-color 0.2s',
                  '&:hover': {
                    backgroundColor: colors.hover,
                    '& .MuiSvgIcon-root': {
                      color: colors.primary,
                    },
                  },
                }}
              >
                <BookIcon sx={{ fontSize: '1rem', color: 'text.secondary' }} />
                {!isCollapsed && (
                  <Typography
                    variant="body2"
                    sx={{
                      fontSize: '0.875rem',
                      fontWeight: 500,
                      color: 'text.secondary',
                      lineHeight: '1rem',
                      mt: 0.25,
                    }}
                  >
                    Documentation
                  </Typography>
                )}
              </Box>
            </Tooltip>

            {/* Feedback button */}
            <Tooltip
              title={isCollapsed ? 'Send Feedback' : ''}
              placement="right"
              arrow
            >
              <Box
                onClick={handleFeedbackOpen}
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: isCollapsed ? 'center' : 'flex-start',
                  gap: 1,
                  color: 'text.secondary',
                  fontSize: '0.875rem',
                  fontWeight: 500,
                  cursor: 'pointer',
                  py: 1,
                  px: 1,
                  borderRadius: 1,
                  transition: 'background-color 0.2s',
                  '&:hover': {
                    backgroundColor: colors.hover,
                    '& .MuiSvgIcon-root': {
                      color: colors.primary,
                    },
                  },
                }}
              >
                <FeedbackIcon sx={{ fontSize: '1rem', color: 'text.secondary' }} />
                {!isCollapsed && (
                  <Typography
                    variant="body2"
                    sx={{
                      fontSize: '0.875rem',
                      fontWeight: 500,
                      color: 'text.secondary',
                      lineHeight: '1rem',
                      mt: 0.25,
                    }}
                  >
                    Send us feedback
                  </Typography>
                )}
              </Box>
            </Tooltip>

            {/* Clinic name */}
            <Tooltip
              title={isCollapsed ? clinicName : ''}
              placement="right"
              arrow
            >
              <Box sx={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: isCollapsed ? 'center' : 'flex-start',
                gap: 1,
                color: 'text.secondary',
                fontSize: '0.875rem',
                fontWeight: 500,
                py: 1,
                px: 1,
              }}>
                <BusinessIcon sx={{ fontSize: '1rem', color: 'text.secondary', pb: '3px' }} />
                {!isCollapsed && (
                  <Typography
                    variant="body2"
                    sx={{
                      fontSize: '0.875rem',
                      fontWeight: 500,
                      color: 'text.secondary',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap'
                    }}
                  >
                    {clinicName}
                  </Typography>
                )}
              </Box>
            </Tooltip>
          </Box>
        </Box>
      </Drawer>
      
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          background: colors.background,
          minHeight: '100vh',
          p: 3,
          width: `calc(100% - ${isCollapsed ? collapsedDrawerWidth : drawerWidth}px)`,
          transition: 'width 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
        }}
      >
        <Toolbar />
        {children}
      </Box>

      {/* Feedback Dialog */}
      <Dialog
        open={feedbackOpen}
        onClose={handleFeedbackClose}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>Send Feedback</DialogTitle>
        <DialogContent>
          {feedbackSuccess ? (
            <Alert severity="success" sx={{ mt: 1 }}>
              Thank you for your feedback! We'll review it shortly.
            </Alert>
          ) : (
            <>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2, mt: 1 }}>
                  Share your thoughts, report issues, or suggest improvements. We are listening.
              </Typography>

              {feedbackError && (
                <Alert severity="error" sx={{ mb: 2 }}>
                  {feedbackError}
                </Alert>
              )}

              <TextField
                autoFocus
                multiline
                rows={6}
                fullWidth
                placeholder="What's on your mind? (minimum 10 characters)"
                value={feedbackMessage}
                onChange={(e) => setFeedbackMessage(e.target.value)}
                disabled={feedbackSubmitting}
                inputProps={{ maxLength: 5000 }}
                helperText={`${feedbackMessage.length}/5000 characters`}
              />
            </>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={handleFeedbackClose} disabled={feedbackSubmitting}>
            Cancel
          </Button>
          {!feedbackSuccess && (
            <Button
              onClick={handleFeedbackSubmit}
              variant="contained"
              disabled={feedbackSubmitting || feedbackMessage.length < 10}
              startIcon={feedbackSubmitting ? <CircularProgress size={16} /> : null}
            >
              {feedbackSubmitting ? 'Sending...' : 'Send Feedback'}
            </Button>
          )}
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Layout;
