import React, { useState, useEffect, useCallback, useMemo } from 'react';
import useApiCache from '../hooks/useApiCache';
import { useNavigate } from 'react-router-dom';
import { useTheme } from '@mui/material/styles';
import useMediaQuery from '@mui/material/useMediaQuery';
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  CardHeader,
  Button,
  Divider,
  CircularProgress,
  Paper,
  Container,
  Stack,
} from '@mui/material';

// Import skeleton component
import DashboardSkeleton from '../components/skeletons/DashboardSkeleton';
import {
  Notifications as NotificationsIcon,
  TrendingUp as TrendingUpIcon,
  AttachMoney as AttachMoneyIcon,
  Business as BusinessIcon,
  Person as PersonIcon,
  BarChart as BarChartIcon,
  ShowChart as ShowChartIcon,
} from '@mui/icons-material';

// Import our custom widgets
import StatsCard from '../components/widgets/StatsCard';
import TrendIndicator from '../components/widgets/TrendIndicator';
import TopInsidersWidget from '../components/widgets/TopInsidersWidget';
import AlertsWidget from '../components/widgets/AlertsWidget';
import MarketSentimentWidget from '../components/widgets/MarketSentimentWidget';
import RecentTradesWidget from '../components/widgets/RecentTradesWidget';
import PatternDetectionWidget from '../components/widgets/PatternDetectionWidget';
import WatchlistWidget from '../components/widgets/WatchlistWidget';
import { format } from 'date-fns';
import DataExportButton from '../components/common/DataExportButton';
import { useSnackbar } from 'notistack';
import axios from 'axios';

// Chart components
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';
import { Bar, Pie } from 'react-chartjs-2';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const Dashboard = () => {
  const navigate = useNavigate();
  const { enqueueSnackbar } = useSnackbar();
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));
  const isTablet = useMediaQuery(theme.breakpoints.down('md'));
  // Memoize navigation handlers to prevent unnecessary re-renders
  const handleNavigateToTrades = useCallback(() => navigate('/trades'), [navigate]);
  const handleNavigateToNotifications = useCallback(() => navigate('/notifications'), [navigate]);
  const handleNavigateToVisualization = useCallback(() => navigate('/visualization'), [navigate]);

  // Use API cache hook for dashboard data
  const { 
    data: dashboardData, 
    loading, 
    error, 
    refetch: refetchDashboardData
  } = useApiCache('/api/v1/dashboard', {
    cacheDuration: 2 * 60 * 1000, // 2 minutes cache
    transformResponse: (data) => ({
      recentNotifications: data?.recentNotifications || [],
      significantTrades: data?.significantTrades || [],
      sectorAnalytics: {
        labels: data?.sectorAnalytics?.labels || [],
        data: data?.sectorAnalytics?.data || [],
      },
      tradeStats: {
        totalTrades: data?.tradeStats?.totalTrades || 0,
        averageValue: data?.tradeStats?.averageValue || 0,
        percentChange: data?.tradeStats?.percentChange || 0,
        trend: data?.tradeStats?.trend || 'neutral',
        largestTrade: 0,
      },
    }),
  });

  // Refresh dashboard data using the refetch function from useApiCache
  const refreshDashboardData = useCallback(() => {
    refetchDashboardData();
  }, [refetchDashboardData]);

  const formatCurrency = useCallback((value) => {
    if (!value) return '$0';
    if (value >= 1000000) {
      return `$${(value / 1000000).toFixed(2)}M`;
    } else if (value >= 1000) {
      return `$${(value / 1000).toFixed(2)}K`;
    }
    return `$${value.toFixed(2)}`;
  }, []);
  
  // Prepare sector analytics data for export
  const sectorExportData = useMemo(() => {
    return dashboardData.sectorAnalytics.labels.map((sector, index) => ({
      Sector: sector,
      Value: dashboardData.sectorAnalytics.data[index] || 0
    }));
  }, [dashboardData.sectorAnalytics]);

  // Handle export completion
  const handleExportComplete = useCallback((format) => {
    enqueueSnackbar(`Successfully exported dashboard data as ${format.toUpperCase()}`, { variant: 'success' });
    // Refresh data after export to ensure we have the latest
    refreshDashboardData();
  }, [enqueueSnackbar, refreshDashboardData]);
  
  // Handle export error
  const handleExportError = useCallback((error) => {
    enqueueSnackbar(`Export failed: ${error}`, { variant: 'error' });
  }, [enqueueSnackbar]);

  // Memoize chart data to prevent recreation on each render
  const sectorChartData = useMemo(() => ({
    labels: dashboardData.sectorAnalytics.labels,
    datasets: [
      {
        label: 'Trade Value by Sector',
        data: dashboardData.sectorAnalytics.data,
        backgroundColor: [
          'rgba(255, 99, 132, 0.7)',
          'rgba(54, 162, 235, 0.7)',
          'rgba(255, 206, 86, 0.7)',
          'rgba(75, 192, 192, 0.7)',
          'rgba(153, 102, 255, 0.7)',
          'rgba(255, 159, 64, 0.7)',
          'rgba(199, 199, 199, 0.7)',
        ],
        borderColor: [
          'rgba(255, 99, 132, 1)',
          'rgba(54, 162, 235, 1)',
          'rgba(255, 206, 86, 1)',
          'rgba(75, 192, 192, 1)',
          'rgba(153, 102, 255, 1)',
          'rgba(255, 159, 64, 1)',
          'rgba(199, 199, 199, 1)',
        ],
        borderWidth: 1,
      },
    ],
  }), [dashboardData.sectorAnalytics.labels, dashboardData.sectorAnalytics.data]);

  if (loading) {
    return <DashboardSkeleton />;
  }

  return (
    <Container maxWidth="xl" sx={{ mt: 2, mb: 4, px: isMobile ? 1 : 3 }}>
      <Box 
        sx={{
          display: 'flex', 
          flexDirection: isMobile ? 'column' : 'row',
          justifyContent: 'space-between', 
          alignItems: isMobile ? 'flex-start' : 'center',
          mb: 2,
          gap: 2
        }}
      >
        <Typography variant="h4" component="h1" sx={{ fontSize: isMobile ? '1.5rem' : '2.125rem' }}>
          Insider Trading Dashboard
        </Typography>
        <DataExportButton
          data={sectorExportData}
          filename="sector-analytics"
          title="Sector Analytics Data"
          options={{
            currencyFields: ['Value']
          }}
          onExportComplete={handleExportComplete}
          onExportError={handleExportError}
          label="Export Sector Data"
          size={isMobile ? 'small' : 'medium'}
        />
      </Box>
      
      {error && (
        <Paper sx={{ p: 2, mb: 3, bgcolor: 'error.light', color: 'error.contrastText' }}>
          <Typography>{error}</Typography>
        </Paper>
      )}
      
      <Grid container spacing={isMobile ? 2 : 3}>
        {/* Stats Cards */}
        <Grid item xs={6} sm={6} md={3}>
          <StatsCard
            title="Total Trades"
            value={dashboardData.tradeStats.totalTrades.toLocaleString()}
            subtitle="Last 30 days"
            icon={<AttachMoneyIcon />}
            color="primary.main"
            loading={loading}
            onClick={handleNavigateToTrades}
            compact={isMobile}
          />
        </Grid>
        
        <Grid item xs={6} sm={6} md={3}>
          <StatsCard
            title="Average Trade Value"
            value={formatCurrency(dashboardData.tradeStats.averageValue)}
            subtitle={
              <Box display="flex" alignItems="center">
                <TrendIndicator 
                  value={dashboardData.tradeStats.averageValue}
                  previousValue={dashboardData.tradeStats.previousAverageValue || dashboardData.tradeStats.averageValue * 0.9}
                  size="small"
                  label={isMobile ? undefined : "vs previous period"}
                />
              </Box>
            }
            icon={<TrendingUpIcon />}
            color="success.main"
            loading={loading}
            compact={isMobile}
          />
        </Grid>
        
        <Grid item xs={6} sm={6} md={3}>
          <StatsCard
            title="Largest Trade"
            value={formatCurrency(dashboardData.tradeStats.largestTrade)}
            subtitle="Last 30 days"
            icon={<ShowChartIcon />}
            color="info.main"
            loading={loading}
            compact={isMobile}
          />
        </Grid>
        
        <Grid item xs={6} sm={6} md={3}>
          <StatsCard
            title="Unread Alerts"
            value={dashboardData.recentNotifications.filter(n => !n.is_read).length}
            subtitle="Click to view all"
            icon={<NotificationsIcon />}
            color="warning.main"
            loading={loading}
            onClick={handleNavigateToNotifications}
            compact={isMobile}
          />
        </Grid>
        
        {/* Market Sentiment Widget */}
        <Grid item xs={12} md={4}>
          <MarketSentimentWidget compact={isMobile} />
        </Grid>
        
        {/* Alerts Widget */}
        <Grid item xs={12} md={8}>
          <AlertsWidget limit={isMobile ? 3 : 5} compact={isMobile} />
        </Grid>
        
        {/* Top Insiders Widget */}
        <Grid item xs={12} md={6} lg={4}>
          <TopInsidersWidget limit={isMobile ? 3 : 5} compact={isMobile} />
        </Grid>
        
        {/* Recent Trades Widget */}
        <Grid item xs={12} md={6} lg={8}>
          <RecentTradesWidget limit={isMobile ? 5 : 10} compact={isMobile} />
        </Grid>
        
        {/* Pattern Detection Widget */}
        <Grid item xs={12} lg={8}>
          <PatternDetectionWidget limit={isMobile ? 3 : 5} compact={isMobile} />
        </Grid>
        
        {/* Watchlist Widget */}
        <Grid item xs={12} lg={4}>
          <WatchlistWidget limit={isMobile ? 3 : 5} compact={isMobile} />
        </Grid>
        
        {/* Link to Visualization Dashboard */}
        <Grid item xs={12}>
          <Card>
            <CardContent sx={{ 
              display: 'flex', 
              flexDirection: isMobile ? 'column' : 'row',
              justifyContent: isMobile ? 'center' : 'space-between', 
              alignItems: 'center',
              gap: 2
            }}>
              <Box display="flex" alignItems="center">
                <BarChartIcon sx={{ fontSize: isMobile ? 24 : 32, mr: 2, color: 'primary.main' }} />
                <Box>
                  <Typography variant="h6" sx={{ fontSize: isMobile ? '1rem' : '1.25rem' }}>
                    Advanced Data Visualization
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {isMobile ? 'Explore charts and trends' : 'Explore interactive charts, trends, and patterns in insider trading data'}
                  </Typography>
                </Box>
              </Box>
              <Button 
                variant="contained" 
                color="primary"
                size={isMobile ? 'small' : 'medium'}
                fullWidth={isMobile}
                onClick={handleNavigateToVisualization}
              >
                Open Visualization Dashboard
              </Button>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
};

export default Dashboard;
