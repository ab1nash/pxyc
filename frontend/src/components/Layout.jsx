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
  Divider,
} from '@mui/material';
import {
  Dashboard as DashboardIcon,
  People as PeopleIcon,
  Schedule as ScheduleIcon,
  MedicalServices as MedicalIcon,
  Receipt as ClaimsIcon,
  AdminPanelSettings as UserManagementIcon,
  SmartToy as AIManagementIcon,
  Policy as PolicyIcon,
  Menu as MenuIcon,
  ChevronLeft as ChevronLeftIcon,
  Business as BusinessIcon,
  Logout as LogoutIcon,
} from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import { logout } from '../store/slices/authSlice';
import { getClinicDisplayName } from '../utils/clinicUtils';
import { useTheme } from '../contexts/ThemeContext';

const drawerWidth = 240;
const collapsedDrawerWidth = 64;

const menuItems = [
  { text: 'Dashboard', icon: <DashboardIcon />, path: '/' },
  { text: 'Patient Intake', icon: <PeopleIcon />, path: '/patients' },
  { text: 'Schedule', icon: <ScheduleIcon />, path: '/schedule' },
  { text: 'Medical Coding', icon: <MedicalIcon />, path: '/medical-coding' },
  { text: 'Claims', icon: <ClaimsIcon />, path: '/claims' },
  { text: 'Admin', icon: <UserManagementIcon />, path: '/user-management', adminOnly: true },
  { text: 'AI Services', icon: <AIManagementIcon />, path: '/ai-management', adminOnly: true },
  { text: 'Billing Rules', icon: <PolicyIcon />, path: '/rules-management', adminOnly: true },
];

const Layout = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const dispatch = useDispatch();
  const [isCollapsed, setIsCollapsed] = useState(false);
  const { user } = useSelector((state) => state.auth);
  const { colors } = useTheme();

  const toggleDrawer = () => {
    setIsCollapsed(!isCollapsed);
  };

  const handleLogout = async () => {
    await dispatch(logout());
    navigate('/login');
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
          <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1, fontWeight: 600 }}>
            Pxyc - Behavioral Health RCM
          </Typography>

          {/* User info and logout */}
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Typography variant="body2" sx={{ color: 'white', fontWeight: 500 }}>
              {user?.full_name || user?.username}
            </Typography>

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
            {visibleMenuItems.map((item) => (
              <Tooltip
                key={item.text}
                title={isCollapsed ? item.text : ''}
                placement="right"
                arrow
              >
                <ListItem
                  button
                  onClick={() => navigate(item.path)}
                  selected={location.pathname === item.path}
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
            ))}
          </List>

          {/* Clinic name at bottom - shows current user's clinic */}
          <Box sx={{
            mt: 'auto',
            p: 2,
            borderTop: '1px solid',
            borderColor: 'divider',
            backgroundColor: 'background.paper',
            overflow: 'hidden',
            width: '100%'
          }}>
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
              }}>
                <BusinessIcon sx={{ fontSize: 16 }} />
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
    </Box>
  );
};

export default Layout;
