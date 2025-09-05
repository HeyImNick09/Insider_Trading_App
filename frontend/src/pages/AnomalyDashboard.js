import React, { useState, useEffect } from 'react';
import { 
  Container, Grid, Typography, Paper, Box, 
  CircularProgress, Divider, Chip, Button,
  Card, CardContent, CardHeader, Alert, Tab, Tabs
} from '@mui/material';
import { useTheme } from '@mui/material/styles';
import WarningIcon from '@mui/icons-material/Warning';
import NotificationsActiveIcon from '@mui/icons-material/NotificationsActive';
import RefreshIcon from '@mui/icons-material/Refresh';
import FilterListIcon from '@mui/icons-material/FilterList';

// Custom components
import AnomalyVisualization from '../components/anomalies/AnomalyVisualization';
import AnomalyTable from '../components/anomalies/AnomalyTable';
import AnomalyFilters from '../components/anomalies/AnomalyFilters';
import PageHeader from '../components/common/PageHeader';
import { useAuth } from '../contexts/AuthContext';
import { api } from '../services/api';
import { formatCurrency, formatDate } from '../utils/formatters';

const AnomalyDashboard = () => {
  const theme = useTheme();
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [anomalyData, setAnomalyData] = useState(null);
  const [notificationStatus, setNotificationStatus] = useState(null);
  const [tabValue, setTabValue] = useState(0);
  const [filters, setFilters] = useState({
    minSeverity: 'medium',
    anomalyTypes: ['volume', 'timing', 'cluster'],
    dateRange: {
      startDate: null,
      endDate: null
    },
    minValue: 0
  });
  const [showFilters, setShowFilters] = useState(false);
  const [refreshing, setRefreshing] = useState(false);

  // Fetch anomaly data
  const fetchAnomalyData = async () => {
    try {
      setRefreshing(true);
      const response = await api.get('/v1/anomalies', {
        params: {
          min_severity: filters.minSeverity,
          anomaly_types: filters.anomalyTypes.join(','),
          min_value: filters.minValue,
          start_date: filters.dateRange.startDate,
          end_date: filters.dateRange.endDate
        }
      });
      setAnomalyData(response.data);
      setError(null);
    } catch (err) {
      console.error('Error fetching anomaly data:', err);
      setError(err.response?.data?.detail || 'Failed to load anomaly data');
    } finally {
      setRefreshing(false);
      setLoading(false);
    }
  };

  // Fetch notification status
  const fetchNotificationStatus = async () => {
    try {
      const response = await api.get('/v1/anomaly-notifications');
      setNotificationStatus(response.data);
    } catch (err) {
      console.error('Error fetching notification status:', err);
    }
  };

  // Initial data load
  useEffect(() => {
    fetchAnomalyData();
    fetchNotificationStatus();
  }, []);

  // Refresh data when filters change
  useEffect(() => {
    if (!loading) {
      fetchAnomalyData();
    }
  }, [filters]);

  const handleRefresh = () => {
    fetchAnomalyData();
    fetchNotificationStatus();
  };

  const handleFilterChange = (newFilters) => {
    setFilters({ ...filters, ...newFilters });
  };

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const handleSendDigest = async () => {
    try {
      await api.get('/v1/anomaly-notifications/digest', {
        params: {
          min_severity: filters.minSeverity,
          anomaly_types: filters.anomalyTypes.join(',')
        }
      });
      // Show success message
      alert('Anomaly digest email has been sent to your inbox');
    } catch (err) {
      console.error('Error sending digest:', err);
      alert('Failed to send anomaly digest');
    }
  };

  // Render loading state
  if (loading) {
    return (
      <Container>
        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80vh' }}>
          <CircularProgress />
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="xl">
      <PageHeader 
        title="Anomaly Detection Dashboard" 
        icon={<WarningIcon fontSize="large" color="warning" />}
        actions={
          <>
            <Button 
              startIcon={<FilterListIcon />} 
              onClick={() => setShowFilters(!showFilters)}
              variant={showFilters ? "contained" : "outlined"}
              color="primary"
              sx={{ mr: 1 }}
            >
              Filters
            </Button>
            <Button 
              startIcon={<RefreshIcon />} 
              onClick={handleRefresh}
              variant="outlined"
              color="primary"
              disabled={refreshing}
            >
              {refreshing ? 'Refreshing...' : 'Refresh'}
            </Button>
          </>
        }
      />

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {showFilters && (
        <Paper sx={{ p: 2, mb: 3 }}>
          <AnomalyFilters 
            filters={filters} 
            onFilterChange={handleFilterChange} 
          />
        </Paper>
      )}

      <Grid container spacing={3}>
        {/* Summary Cards */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardHeader 
              title="Anomaly Summary" 
              subheader={`Last updated: ${formatDate(new Date())}`}
            />
            <CardContent>
              <Typography variant="h3" color="text.primary" gutterBottom>
                {anomalyData?.total_anomalies_found || 0}
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Total anomalies detected
              </Typography>
              <Box sx={{ mt: 2 }}>
                <Grid container spacing={1}>
                  <Grid item>
                    <Chip 
                      label={`${anomalyData?.anomalies_by_severity?.critical || 0} Critical`} 
                      color="error" 
                      size="small" 
                      sx={{ mr: 1 }}
                    />
                  </Grid>
                  <Grid item>
                    <Chip 
                      label={`${anomalyData?.anomalies_by_severity?.high || 0} High`} 
                      color="warning" 
                      size="small" 
                      sx={{ mr: 1 }}
                    />
                  </Grid>
                  <Grid item>
                    <Chip 
                      label={`${anomalyData?.anomalies_by_severity?.medium || 0} Medium`} 
                      color="info" 
                      size="small" 
                      sx={{ mr: 1 }}
                    />
                  </Grid>
                  <Grid item>
                    <Chip 
                      label={`${anomalyData?.anomalies_by_severity?.low || 0} Low`} 
                      color="success" 
                      size="small" 
                    />
                  </Grid>
                </Grid>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={4}>
          <Card>
            <CardHeader 
              title="Anomaly Types" 
              subheader="Distribution by category"
            />
            <CardContent>
              <Grid container spacing={2}>
                <Grid item xs={4}>
                  <Typography variant="h5" color="primary.main">
                    {anomalyData?.anomalies_by_type?.volume?.length || 0}
                  </Typography>
                  <Typography variant="body2">Volume</Typography>
                </Grid>
                <Grid item xs={4}>
                  <Typography variant="h5" color="secondary.main">
                    {anomalyData?.anomalies_by_type?.timing?.length || 0}
                  </Typography>
                  <Typography variant="body2">Timing</Typography>
                </Grid>
                <Grid item xs={4}>
                  <Typography variant="h5" color="info.main">
                    {anomalyData?.anomalies_by_type?.cluster?.length || 0}
                  </Typography>
                  <Typography variant="body2">Cluster</Typography>
                </Grid>
              </Grid>
              <Divider sx={{ my: 2 }} />
              <Typography variant="body2" color="text.secondary">
                Highest value anomaly: {formatCurrency(anomalyData?.highest_value_anomaly?.total_value || 0)}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={4}>
          <Card>
            <CardHeader 
              title="Notifications" 
              subheader="Anomaly alerts"
              avatar={<NotificationsActiveIcon color="primary" />}
            />
            <CardContent>
              {notificationStatus ? (
                <>
                  <Typography variant="body2" gutterBottom>
                    Email alerts: {notificationStatus.alert_settings.email_alerts ? 'Enabled' : 'Disabled'}
                  </Typography>
                  <Typography variant="body2" gutterBottom>
                    Minimum trade value: {formatCurrency(notificationStatus.alert_settings.min_trade_value)}
                  </Typography>
                  <Typography variant="body2" gutterBottom>
                    Recent notifications: {notificationStatus.recent_notifications.length}
                  </Typography>
                  <Button 
                    variant="contained" 
                    color="primary" 
                    fullWidth 
                    sx={{ mt: 2 }}
                    onClick={handleSendDigest}
                  >
                    Send Digest Email
                  </Button>
                </>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  Notification settings not available
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Visualization and Table */}
        <Grid item xs={12}>
          <Paper sx={{ p: 0 }}>
            <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
              <Tabs 
                value={tabValue} 
                onChange={handleTabChange} 
                aria-label="anomaly view tabs"
                indicatorColor="primary"
                textColor="primary"
              >
                <Tab label="Visualization" />
                <Tab label="Data Table" />
              </Tabs>
            </Box>
            <Box sx={{ p: 3 }}>
              {tabValue === 0 && (
                <AnomalyVisualization 
                  anomalyData={anomalyData} 
                  loading={refreshing} 
                  error={error} 
                />
              )}
              {tabValue === 1 && (
                <AnomalyTable 
                  anomalies={anomalyData?.anomalies || []} 
                  loading={refreshing} 
                />
              )}
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default AnomalyDashboard;
