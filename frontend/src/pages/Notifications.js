import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  IconButton,
  Button,
  Divider,
  CircularProgress,
  Tabs,
  Tab,
  Paper,
  Menu,
  MenuItem,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogContentText,
  DialogActions,
} from '@mui/material';
import {
  MoreVert as MoreVertIcon,
  Delete as DeleteIcon,
  CheckCircle as CheckCircleIcon,
  AttachMoney as AttachMoneyIcon,
  Business as BusinessIcon,
  Notifications as NotificationsIcon,
} from '@mui/icons-material';
import { format } from 'date-fns';
import axios from 'axios';

const Notifications = () => {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [tabValue, setTabValue] = useState(0);
  const [anchorEl, setAnchorEl] = useState(null);
  const [selectedNotification, setSelectedNotification] = useState(null);
  const [openDialog, setOpenDialog] = useState(false);

  // Fetch notifications
  useEffect(() => {
    const fetchNotifications = async () => {
      try {
        setLoading(true);
        const response = await axios.get('/api/v1/notifications/');
        setNotifications(response.data);
        setError(null);
      } catch (err) {
        setError('Failed to load notifications. Please try again later.');
        console.error('Error fetching notifications:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchNotifications();
  }, []);

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const handleMenuOpen = (event, notification) => {
    setAnchorEl(event.currentTarget);
    setSelectedNotification(notification);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const handleMarkAsRead = async () => {
    if (!selectedNotification) return;
    
    try {
      await axios.put(`/api/v1/notifications/${selectedNotification.id}/read`);
      setNotifications(notifications.map(n => 
        n.id === selectedNotification.id ? { ...n, is_read: true } : n
      ));
      handleMenuClose();
    } catch (err) {
      console.error('Error marking notification as read:', err);
    }
  };

  const handleDeleteConfirmation = () => {
    setOpenDialog(true);
    handleMenuClose();
  };

  const handleDeleteCancel = () => {
    setOpenDialog(false);
  };

  const handleDeleteConfirm = async () => {
    if (!selectedNotification) return;
    
    try {
      await axios.delete(`/api/v1/notifications/${selectedNotification.id}`);
      setNotifications(notifications.filter(n => n.id !== selectedNotification.id));
      setOpenDialog(false);
    } catch (err) {
      console.error('Error deleting notification:', err);
    }
  };

  const filteredNotifications = tabValue === 0 
    ? notifications 
    : tabValue === 1 
      ? notifications.filter(n => !n.is_read) 
      : notifications.filter(n => n.is_read);

  const renderNotificationIcon = (type) => {
    switch (type) {
      case 'insider_trade':
        return <AttachMoneyIcon color="primary" />;
      case 'company_event':
        return <BusinessIcon color="secondary" />;
      default:
        return <NotificationsIcon color="action" />;
    }
  };

  const renderNotificationCard = (notification) => (
    <Card 
      key={notification.id} 
      sx={{ 
        mb: 2, 
        opacity: notification.is_read ? 0.8 : 1,
        borderLeft: notification.is_read ? 'none' : '4px solid #2196f3',
      }}
    >
      <CardContent>
        <Grid container spacing={2}>
          <Grid item xs={1}>
            {renderNotificationIcon(notification.type)}
          </Grid>
          <Grid item xs={10}>
            <Typography variant="h6" component="div">
              {notification.title}
              {!notification.is_read && (
                <Chip 
                  label="New" 
                  size="small" 
                  color="primary" 
                  sx={{ ml: 1, height: 20 }} 
                />
              )}
            </Typography>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              {format(new Date(notification.created_at), 'PPpp')}
            </Typography>
            <Typography variant="body1" paragraph>
              {notification.content}
            </Typography>
            {notification.metadata && (
              <Box sx={{ mt: 1 }}>
                {notification.metadata.trade_value && (
                  <Chip 
                    icon={<AttachMoneyIcon />} 
                    label={`$${(notification.metadata.trade_value / 1000000).toFixed(2)}M`} 
                    color="success" 
                    size="small" 
                    sx={{ mr: 1 }} 
                  />
                )}
                {notification.metadata.sector && (
                  <Chip 
                    icon={<BusinessIcon />} 
                    label={notification.metadata.sector} 
                    color="info" 
                    size="small" 
                    sx={{ mr: 1 }} 
                  />
                )}
                {notification.metadata.company && (
                  <Chip 
                    label={notification.metadata.company} 
                    variant="outlined" 
                    size="small" 
                  />
                )}
              </Box>
            )}
          </Grid>
          <Grid item xs={1} sx={{ textAlign: 'right' }}>
            <IconButton 
              aria-label="notification actions" 
              onClick={(e) => handleMenuOpen(e, notification)}
            >
              <MoreVertIcon />
            </IconButton>
          </Grid>
        </Grid>
      </CardContent>
    </Card>
  );

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h4" component="h1">
          Notifications
        </Typography>
        <Button 
          variant="contained" 
          startIcon={<CheckCircleIcon />}
          onClick={async () => {
            try {
              await axios.put('/api/v1/notifications/mark-all-read');
              setNotifications(notifications.map(n => ({ ...n, is_read: true })));
            } catch (err) {
              console.error('Error marking all as read:', err);
            }
          }}
        >
          Mark All as Read
        </Button>
      </Box>

      <Paper sx={{ mb: 3 }}>
        <Tabs 
          value={tabValue} 
          onChange={handleTabChange} 
          indicatorColor="primary"
          textColor="primary"
        >
          <Tab label="All" />
          <Tab label="Unread" />
          <Tab label="Read" />
        </Tabs>
      </Paper>

      {loading ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
          <CircularProgress />
        </Box>
      ) : error ? (
        <Box sx={{ mt: 2 }}>
          <Typography color="error">{error}</Typography>
        </Box>
      ) : filteredNotifications.length === 0 ? (
        <Box sx={{ mt: 4, textAlign: 'center' }}>
          <NotificationsIcon sx={{ fontSize: 60, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" color="text.secondary">
            No notifications to display
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {tabValue === 0 
              ? "You don't have any notifications yet" 
              : tabValue === 1 
                ? "You don't have any unread notifications" 
                : "You don't have any read notifications"}
          </Typography>
        </Box>
      ) : (
        filteredNotifications.map(renderNotificationCard)
      )}

      {/* Notification Actions Menu */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleMenuClose}
      >
        {selectedNotification && !selectedNotification.is_read && (
          <MenuItem onClick={handleMarkAsRead}>
            <CheckCircleIcon fontSize="small" sx={{ mr: 1 }} />
            Mark as read
          </MenuItem>
        )}
        <MenuItem onClick={handleDeleteConfirmation}>
          <DeleteIcon fontSize="small" sx={{ mr: 1 }} />
          Delete
        </MenuItem>
      </Menu>

      {/* Delete Confirmation Dialog */}
      <Dialog
        open={openDialog}
        onClose={handleDeleteCancel}
      >
        <DialogTitle>Delete Notification</DialogTitle>
        <DialogContent>
          <DialogContentText>
            Are you sure you want to delete this notification? This action cannot be undone.
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleDeleteCancel}>Cancel</Button>
          <Button onClick={handleDeleteConfirm} color="error" autoFocus>
            Delete
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Notifications;
