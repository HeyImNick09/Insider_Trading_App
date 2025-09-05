import React, { useState, useEffect, useCallback, useMemo, memo } from 'react';
import { 
  Card, 
  CardHeader, 
  CardContent, 
  List, 
  ListItem, 
  ListItemText, 
  ListItemIcon, 
  Typography, 
  Box,
  CircularProgress,
  IconButton,
  Badge,
  Chip,
  Divider,
  Button
} from '@mui/material';
import NotificationsIcon from '@mui/icons-material/Notifications';
import WarningIcon from '@mui/icons-material/Warning';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import TrendingDownIcon from '@mui/icons-material/TrendingDown';
import MoreHorizIcon from '@mui/icons-material/MoreHoriz';
import { format, formatDistanceToNow } from 'date-fns';
import axios from 'axios';
import { API_BASE_URL } from '../../config';

/**
 * Widget displaying recent insider trading alerts with interactive features
 * @param {Object} props - Component props
 * @param {number} props.limit - Maximum number of alerts to display
 * @param {boolean} props.compact - Whether to use compact mode for mobile
 */
const AlertsWidget = ({ limit = 5, compact = false }) => {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    fetchAlerts();
  }, []);

  // Memoize fetchAlerts to prevent recreation on each render
  const fetchAlerts = useCallback(async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/api/v1/alerts/recent`, {
        params: { limit }
      });
      setAlerts(response.data.alerts);
      setUnreadCount(response.data.unread_count);
      setError(null);
    } catch (err) {
      console.error('Error fetching alerts:', err);
      setError('Failed to load alerts data');
    } finally {
      setLoading(false);
    }
  }, [limit]);

  // Memoize markAsRead to prevent recreation on each render
  const markAsRead = useCallback(async (alertId) => {
    try {
      await axios.post(`${API_BASE_URL}/api/v1/alerts/${alertId}/read`);
      setAlerts(currentAlerts => currentAlerts.map(alert => 
        alert.id === alertId ? { ...alert, is_read: true } : alert
      ));
      setUnreadCount(prev => Math.max(0, prev - 1));
    } catch (err) {
      console.error('Error marking alert as read:', err);
    }
  }, []);

  // Memoize handleAlertClick to prevent recreation on each render
  const handleAlertClick = useCallback((alert) => {
    if (!alert.is_read) {
      markAsRead(alert.id);
    }
    // Navigate to the relevant page based on alert type
    if (alert.entity_type === 'trade') {
      window.location.href = `/trades/${alert.entity_id}`;
    } else if (alert.entity_type === 'insider') {
      window.location.href = `/insiders/${alert.entity_id}`;
    } else if (alert.entity_type === 'company') {
      window.location.href = `/companies/${alert.entity_id}`;
    }
  }, [markAsRead]);

  // Memoize alert icons to prevent recreation on each render
  const alertIcons = useMemo(() => ({
    'LARGE_PURCHASE': <TrendingUpIcon color="success" />,
    'LARGE_SALE': <TrendingDownIcon color="error" />,
    'UNUSUAL_ACTIVITY': <WarningIcon color="warning" />,
    'DEFAULT': <NotificationsIcon color="primary" />
  }), []);
  
  const getAlertIcon = useCallback((alertType) => {
    return alertIcons[alertType] || alertIcons['DEFAULT'];
  }, [alertIcons]);

  // Memoize alert type labels
  const alertTypeLabels = useMemo(() => ({
    'LARGE_PURCHASE': 'Large Purchase',
    'LARGE_SALE': 'Large Sale',
    'UNUSUAL_ACTIVITY': 'Unusual Activity',
    'PATTERN_DETECTED': 'Pattern Detected',
    'DEFAULT': 'Notification'
  }), []);
  
  const getAlertTypeLabel = useCallback((alertType) => {
    return alertTypeLabels[alertType] || alertTypeLabels['DEFAULT'];
  }, [alertTypeLabels]);

  // Memoize alert type colors
  const alertTypeColors = useMemo(() => ({
    'LARGE_PURCHASE': 'success',
    'LARGE_SALE': 'error',
    'UNUSUAL_ACTIVITY': 'warning',
    'PATTERN_DETECTED': 'info',
    'DEFAULT': 'default'
  }), []);
  
  const getAlertTypeColor = useCallback((alertType) => {
    return alertTypeColors[alertType] || alertTypeColors['DEFAULT'];
  }, [alertTypeColors]);

  // Memoize currency formatter
  const currencyFormatter = useMemo(() => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    });
  }, []);
  
  const formatCurrency = useCallback((value) => {
    return currencyFormatter.format(value);
  }, [currencyFormatter]);

  const renderAlertContent = (alert) => {
    switch (alert.alert_type) {
      case 'LARGE_PURCHASE':
      case 'LARGE_SALE':
        return (
          <>
            <Typography variant="body2" component="span">
              {alert.insider_name} ({alert.insider_title}) at {alert.company_name} ({alert.company_ticker})
            </Typography>
            <Box sx={{ mt: 0.5 }}>
              <Typography variant="body2" fontWeight="bold" component="span">
                {formatCurrency(alert.transaction_value)}
              </Typography>
              <Typography variant="body2" component="span" sx={{ ml: 1 }}>
                {alert.alert_type === 'LARGE_PURCHASE' ? 'purchased' : 'sold'} at {format(new Date(alert.transaction_date), 'MMM d, yyyy')}
              </Typography>
            </Box>
          </>
        );
      case 'UNUSUAL_ACTIVITY':
        return (
          <>
            <Typography variant="body2" component="span">
              Unusual trading activity detected at {alert.company_name} ({alert.company_ticker})
            </Typography>
            <Box sx={{ mt: 0.5 }}>
              <Typography variant="body2" component="span">
                {alert.description}
              </Typography>
            </Box>
          </>
        );
      case 'PATTERN_DETECTED':
        return (
          <>
            <Typography variant="body2" component="span">
              Trading pattern detected: {alert.pattern_name}
            </Typography>
            <Box sx={{ mt: 0.5 }}>
              <Typography variant="body2" component="span">
                {alert.description}
              </Typography>
            </Box>
          </>
        );
      default:
        return (
          <Typography variant="body2" component="span">
            {alert.description}
          </Typography>
        );
    }
  };

  if (loading) {
    return (
      <Card sx={{ height: '100%', minHeight: compact ? 200 : 300 }}>
        <CardHeader 
          title="Recent Alerts"
          titleTypographyProps={{ variant: compact ? 'h6' : 'h5' }}
          sx={{ pb: compact ? 1 : 1.5 }}
          action={
            <Badge badgeContent={unreadCount} color="error">
              <NotificationsIcon fontSize={compact ? 'small' : 'medium'} />
            </Badge>
          }
        />
        <CardContent sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80%' }}>
          <CircularProgress size={compact ? 24 : 40} />
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card sx={{ height: '100%', minHeight: compact ? 200 : 300 }}>
        <CardHeader 
          title="Recent Alerts" 
          titleTypographyProps={{ variant: compact ? 'h6' : 'h5' }}
          sx={{ pb: compact ? 1 : 1.5 }}
        />
        <CardContent sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80%' }}>
          <Typography color="error" variant={compact ? 'body2' : 'body1'}>{error}</Typography>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card sx={{ height: '100%' }}>
      <CardHeader 
        title="Recent Alerts" 
        titleTypographyProps={{ variant: compact ? 'h6' : 'h5' }}
        sx={{ pb: compact ? 1 : 1.5 }}
        action={
          <Badge badgeContent={unreadCount} color="error">
            <NotificationsIcon fontSize={compact ? 'small' : 'medium'} />
          </Badge>
        }
      />
      <CardContent sx={{ p: 0, '&:last-child': { pb: 0 } }}>
        <List sx={{ width: '100%', p: 0 }}>
          {alerts.length > 0 ? (
            alerts.map((alert, index) => (
              <React.Fragment key={alert.id}>
                <ListItem 
                  alignItems="flex-start"
                  onClick={() => handleAlertClick(alert)}
                  sx={{ 
                    px: compact ? 1.5 : 2, 
                    py: compact ? 1 : 1.5,
                    backgroundColor: !alert.is_read ? 'action.selected' : 'inherit',
                    '&:hover': { 
                      backgroundColor: 'action.hover',
                      cursor: 'pointer'
                    }
                  }}
                >
                  <ListItemIcon sx={{ minWidth: compact ? 32 : 40 }}>
                    {React.cloneElement(getAlertIcon(alert.alert_type), { fontSize: compact ? 'small' : 'medium' })}
                  </ListItemIcon>
                  <ListItemText
                    primary={
                      <Box display="flex" justifyContent="space-between" alignItems="center">
                        <Chip 
                          label={getAlertTypeLabel(alert.alert_type)} 
                          size="small" 
                          color={getAlertTypeColor(alert.alert_type)}
                          sx={{ mr: 1, height: compact ? 20 : 24, '& .MuiChip-label': { px: compact ? 0.75 : 1, fontSize: compact ? '0.675rem' : '0.75rem' } }}
                        />
                        <Typography variant="caption" color="text.secondary" sx={{ fontSize: compact ? '0.675rem' : '0.75rem' }}>
                          {formatDistanceToNow(new Date(alert.created_at), { addSuffix: true })}
                        </Typography>
                      </Box>
                    }
                    secondaryTypographyProps={{ sx: { fontSize: compact ? '0.75rem' : '0.875rem' } }}
                    secondary={renderAlertContent(alert)}
                  />
                </ListItem>
                {index < alerts.length - 1 && <Divider component="li" />}
              </React.Fragment>
            ))
          ) : (
            <ListItem>
              <ListItemText
                primary="No alerts available"
                secondary="You're all caught up!"
              />
            </ListItem>
          )}
        </List>
        {alerts.length > 0 && (
          <Box sx={{ p: compact ? 1 : 2, textAlign: 'center' }}>
            <Button 
              variant="text" 
              size={compact ? 'small' : 'medium'}
              endIcon={<MoreHorizIcon fontSize={compact ? 'small' : 'medium'} />}
              onClick={() => window.location.href = '/notifications'}
            >
              View All Alerts
            </Button>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

// Custom prop comparison function to prevent unnecessary re-renders
const areEqual = (prevProps, nextProps) => {
  return (
    prevProps.limit === nextProps.limit &&
    prevProps.compact === nextProps.compact
  );
};

// Export memoized version of the component
export default memo(AlertsWidget, areEqual);
