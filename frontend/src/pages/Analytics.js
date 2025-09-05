import React, { useState, useEffect, useCallback, useMemo } from 'react';
import useApiCache from '../hooks/useApiCache';
import { useTheme } from '@mui/material/styles';
import useMediaQuery from '@mui/material/useMediaQuery';
import AnalyticsSkeleton from '../components/skeletons/AnalyticsSkeleton';
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  CardHeader,
  Divider,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  CircularProgress,
  Alert,
  Paper,
  Tabs,
  Tab,
  Container,
  IconButton,
} from '@mui/material';
import axios from 'axios';
import DataExportButton from '../components/common/DataExportButton';
import { useSnackbar } from 'notistack';

// Import dynamic chart components
import { 
  DynamicLineChart, 
  DynamicBarChart, 
  DynamicPieChart,
  preloadLineChart,
  preloadBarChart,
  preloadPieChart
} from '../components/charts/DynamicCharts';

const Analytics = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));
  const isTablet = useMediaQuery(theme.breakpoints.down('md'));
  
  const [tabValue, setTabValue] = useState(0);
  const [timeframe, setTimeframe] = useState('month');
  const [sectorData, setSectorData] = useState({
    labels: [],
    values: [],
  });
  const [companyData, setCompanyData] = useState({
    labels: [],
    values: [],
  });
  const [timeSeriesData, setTimeSeriesData] = useState({
    labels: [],
    buys: [],
    sells: [],
  });
  const [insiderData, setInsiderData] = useState({
    labels: [],
    values: [],
  });

  // Use API cache hook for sector data
  const { 
    data: sectorApiData, 
    loading: sectorLoading, 
    error: sectorError,
    refetch: refetchSectorData 
  } = useApiCache('/api/v1/analytics/sectors/distribution', {
    params: { timeframe },
    cacheDuration: 5 * 60 * 1000, // 5 minutes cache
    transformResponse: (data) => ({
      labels: data?.sectors || [],
      values: data?.values || []
    })
  });
  
  // Use API cache hook for company data
  const { 
    data: companyApiData, 
    loading: companyLoading, 
    error: companyError,
    refetch: refetchCompanyData 
  } = useApiCache('/api/v1/analytics/companies/top', {
    params: { timeframe, limit: 10 },
    cacheDuration: 5 * 60 * 1000, // 5 minutes cache
    transformResponse: (data) => ({
      labels: data?.companies?.map(c => c.ticker) || [],
      values: data?.companies?.map(c => c.total_value) || []
    })
  });
  
  // Use API cache hook for time series data
  const { 
    data: timeSeriesApiData, 
    loading: timeSeriesLoading, 
    error: timeSeriesError,
    refetch: refetchTimeSeriesData 
  } = useApiCache('/api/v1/analytics/trades/timeseries', {
    params: { timeframe },
    cacheDuration: 5 * 60 * 1000, // 5 minutes cache
    transformResponse: (data) => ({
      labels: data?.dates || [],
      buys: data?.buys || [],
      sells: data?.sells || []
    })
  });
  
  // Use API cache hook for insider data
  const { 
    data: insiderApiData, 
    loading: insiderLoading, 
    error: insiderError,
    refetch: refetchInsiderData 
  } = useApiCache('/api/v1/analytics/insiders/top', {
    params: { timeframe, limit: 10 },
    cacheDuration: 5 * 60 * 1000, // 5 minutes cache
    transformResponse: (data) => ({
      labels: data?.insiders?.map(i => i.name) || [],
      values: data?.insiders?.map(i => i.total_value) || []
    })
  });
  
  // Preload charts on component mount
  useEffect(() => {
    // Preload the charts needed for the initial view (Overview tab)
    preloadLineChart();
    preloadPieChart();
    preloadBarChart();
  }, []);
  
  // Update state from API cache data
  useEffect(() => {
    if (sectorApiData) setSectorData(sectorApiData);
  }, [sectorApiData]);
  
  useEffect(() => {
    if (companyApiData) setCompanyData(companyApiData);
  }, [companyApiData]);
  
  useEffect(() => {
    if (timeSeriesApiData) setTimeSeriesData(timeSeriesApiData);
  }, [timeSeriesApiData]);
  
  useEffect(() => {
    if (insiderApiData) setInsiderData(insiderApiData);
  }, [insiderApiData]);
  
  // Determine overall loading and error states
  const loading = sectorLoading || companyLoading || timeSeriesLoading || insiderLoading;
  const error = sectorError || companyError || timeSeriesError || insiderError;
  
  // Function to refresh all data
  const refreshAnalyticsData = useCallback(() => {
    refetchSectorData();
    refetchCompanyData();
    refetchTimeSeriesData();
    refetchInsiderData();
  }, [refetchSectorData, refetchCompanyData, refetchTimeSeriesData, refetchInsiderData]);

  // Memoize event handlers
  const handleTabChange = useCallback((event, newValue) => {
    setTabValue(newValue);
    
    // Preload charts for the selected tab
    switch(newValue) {
      case 0: // Overview tab
        preloadLineChart();
        preloadPieChart();
        preloadBarChart();
        break;
      case 1: // Sector tab
        preloadPieChart();
        break;
      case 2: // Company tab
        preloadBarChart();
        break;
      case 3: // Insider tab
        preloadBarChart();
        break;
      default:
        break;
    }
  }, []);

  const handleTimeframeChange = useCallback((event) => {
    setTimeframe(event.target.value);
  }, []);

  // Memoize formatCurrency function
  const formatCurrency = useCallback((value) => {
    if (!value) return '$0';
    if (value >= 1000000) {
      return `$${(value / 1000000).toFixed(2)}M`;
    } else if (value >= 1000) {
      return `$${(value / 1000).toFixed(2)}K`;
    }
    return `$${value.toFixed(2)}`;
  }, []);

  // Prepare export data for different analytics views
  const sectorExportData = useMemo(() => {
    return sectorData.labels.map((sector, index) => ({
      Sector: sector,
      Value: sectorData.values[index] || 0
    }));
  }, [sectorData]);

  const companyExportData = useMemo(() => {
    return companyData.labels.map((ticker, index) => ({
      Ticker: ticker,
      Value: companyData.values[index] || 0
    }));
  }, [companyData]);

  const timeSeriesExportData = useMemo(() => {
    return timeSeriesData.labels.map((date, index) => ({
      Date: date,
      BuyTransactions: timeSeriesData.buys[index] || 0,
      SellTransactions: timeSeriesData.sells[index] || 0
    }));
  }, [timeSeriesData]);

  const insiderExportData = useMemo(() => {
    return insiderData.labels.map((name, index) => ({
      InsiderName: name,
      Value: insiderData.values[index] || 0
    }));
  }, [insiderData]);

  const { enqueueSnackbar } = useSnackbar();

  // Memoize export handlers
  const handleExportComplete = useCallback((format) => {
    enqueueSnackbar(`Successfully exported analytics data as ${format.toUpperCase()}`, { variant: 'success' });
    // Refresh data after export to ensure we have the latest
    refreshAnalyticsData();
  }, [enqueueSnackbar, refreshAnalyticsData]);

  const handleExportError = useCallback((error) => {
    enqueueSnackbar(`Export failed: ${error}`, { variant: 'error' });
  }, [enqueueSnackbar]);

  // Memoize chart data to prevent recreation on each render
  const sectorChartData = useMemo(() => ({
    labels: sectorData.labels,
    datasets: [
      {
        label: 'Trade Value by Sector',
        data: sectorData.values,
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
  }), [sectorData.labels, sectorData.values]);

  const companyChartData = useMemo(() => ({
    labels: companyData.labels,
    datasets: [
      {
        label: 'Trade Value by Company',
        data: companyData.values,
        backgroundColor: 'rgba(54, 162, 235, 0.7)',
        borderColor: 'rgba(54, 162, 235, 1)',
        borderWidth: 1,
      },
    ],
  }), [companyData.labels, companyData.values]);

  const timeSeriesChartData = useMemo(() => ({
    labels: timeSeriesData.labels,
    datasets: [
      {
        label: 'Buy Transactions',
        data: timeSeriesData.buys,
        backgroundColor: 'rgba(75, 192, 192, 0.7)',
        borderColor: 'rgba(75, 192, 192, 1)',
        borderWidth: 2,
        tension: 0.4,
      },
      {
        label: 'Sell Transactions',
        data: timeSeriesData.sells,
        backgroundColor: 'rgba(255, 99, 132, 0.7)',
        borderColor: 'rgba(255, 99, 132, 1)',
        borderWidth: 2,
        tension: 0.4,
      },
    ],
  }), [timeSeriesData.labels, timeSeriesData.buys, timeSeriesData.sells]);

  const insiderChartData = useMemo(() => ({
    labels: insiderData.labels,
    datasets: [
      {
        label: 'Trade Value by Insider',
        data: insiderData.values,
        backgroundColor: 'rgba(153, 102, 255, 0.7)',
        borderColor: 'rgba(153, 102, 255, 1)',
        borderWidth: 1,
      },
    ],
  }), [insiderData.labels, insiderData.values]);

  // Memoize chart options to prevent recreation on each render
  const chartOptions = useMemo(() => ({
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: isMobile ? 'bottom' : 'top',
        labels: {
          boxWidth: isMobile ? 12 : 40,
          padding: isMobile ? 10 : 20,
          font: {
            size: isMobile ? 10 : 12
          }
        }
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            const label = context.dataset.label || '';
            const value = context.raw || 0;
            return `${label}: ${formatCurrency(value)}`;
          }
        },
        bodyFont: {
          size: isMobile ? 10 : 12
        },
        titleFont: {
          size: isMobile ? 10 : 12
        }
      }
    },
    scales: isMobile ? {
      x: {
        ticks: {
          font: { size: 8 },
          maxRotation: 90,
          minRotation: 45
        },
        grid: {
          display: false
        }
      },
      y: {
        ticks: {
          font: { size: 8 }
        },
        grid: {
          color: 'rgba(200, 200, 200, 0.2)'
        }
      }
    } : undefined
  }), [isMobile, formatCurrency]);

  if (loading) {
    return <AnalyticsSkeleton />;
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
          Insider Trading Analytics
        </Typography>
        {tabValue === 0 && (
          <DataExportButton
            data={timeSeriesExportData}
            filename="insider-trading-activity"
            title="Insider Trading Activity Over Time"
            options={{
              dateFields: ['Date'],
              currencyFields: ['BuyTransactions', 'SellTransactions']
            }}
            onExportComplete={(format) => handleExportComplete(format, 'time series')}
            onExportError={handleExportError}
            label={isMobile ? "Export Data" : "Export Activity Data"}
            size={isMobile ? "small" : "medium"}
          />
        )}
        {tabValue === 1 && (
          <DataExportButton
            data={sectorExportData}
            filename="sector-analytics"
            title="Trading Volume by Sector"
            options={{
              currencyFields: ['Value']
            }}
            onExportComplete={(format) => handleExportComplete(format, 'sector')}
            onExportError={handleExportError}
            label={isMobile ? "Export Data" : "Export Sector Data"}
            size={isMobile ? "small" : "medium"}
          />
        )}
        {tabValue === 2 && (
          <DataExportButton
            data={companyExportData}
            filename="company-analytics"
            title="Top Companies by Trading Volume"
            options={{
              currencyFields: ['Value']
            }}
            onExportComplete={(format) => handleExportComplete(format, 'company')}
            onExportError={handleExportError}
            label={isMobile ? "Export Data" : "Export Company Data"}
            size={isMobile ? "small" : "medium"}
          />
        )}
        {tabValue === 3 && (
          <DataExportButton
            data={insiderExportData}
            filename="insider-analytics"
            title="Top Insiders by Trading Volume"
            options={{
              currencyFields: ['Value']
            }}
            onExportComplete={(format) => handleExportComplete(format, 'insider')}
            onExportError={handleExportError}
            label={isMobile ? "Export Data" : "Export Insider Data"}
            size={isMobile ? "small" : "medium"}
          />
        )}
      </Box>
      
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}
      
      <Paper sx={{ mb: 3, overflowX: 'auto' }}>
        <Tabs 
          value={tabValue} 
          onChange={handleTabChange} 
          indicatorColor="primary"
          textColor="primary"
          centered
          variant={isMobile ? "scrollable" : "standard"}
          scrollButtons={isMobile ? "auto" : false}
          sx={{
            minHeight: isMobile ? 40 : 48,
            '& .MuiTab-root': {
              fontSize: isMobile ? '0.75rem' : '0.875rem',
              minWidth: isMobile ? 80 : 90,
              py: isMobile ? 0.5 : 1.5,
              px: isMobile ? 1 : 2,
            }
          }}
        >
          <Tab label="Overview" />
          <Tab label="By Sector" />
          <Tab label="By Company" />
          <Tab label="By Insider" />
        </Tabs>
      </Paper>
      
      {/* Overview Tab */}
      {tabValue === 0 && (
        <Grid container spacing={isMobile ? 2 : 3}>
          <Grid item xs={12}>
            <Card>
              <CardHeader 
                title={
                  <Typography variant={isMobile ? "h6" : "h5"} component="h2">
                    Insider Trading Activity Over Time
                  </Typography>
                }
                sx={{ 
                  p: isMobile ? 1.5 : 2,
                  '& .MuiCardHeader-action': {
                    mt: isMobile ? 0 : undefined,
                    mr: isMobile ? 0 : undefined
                  }
                }}
                action={
                  <FormControl sx={{ minWidth: isMobile ? 100 : 120 }} size={isMobile ? "small" : "medium"}>
                    <InputLabel>Timeframe</InputLabel>
                    <Select
                      value={timeframe}
                      label="Timeframe"
                      onChange={handleTimeframeChange}
                      sx={{ fontSize: isMobile ? '0.75rem' : '0.875rem' }}
                    >
                      <MenuItem value="week">Weekly</MenuItem>
                      <MenuItem value="month">Monthly</MenuItem>
                      <MenuItem value="quarter">Quarterly</MenuItem>
                      <MenuItem value="year">Yearly</MenuItem>
                    </Select>
                  </FormControl>
                }
              />
              <Divider />
              <CardContent sx={{ p: isMobile ? 1.5 : 2 }}>
                <Box sx={{ height: isMobile ? 300 : 400 }}>
                  <DynamicLineChart 
                    data={timeSeriesChartData} 
                    options={chartOptions}
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={6}>
            <Card sx={{ height: '100%' }}>
              <CardHeader 
                title={
                  <Typography variant={isMobile ? "h6" : "h5"} component="h2">
                    Trading Volume by Sector
                  </Typography>
                }
                sx={{ p: isMobile ? 1.5 : 2 }}
              />
              <Divider />
              <CardContent sx={{ p: isMobile ? 1.5 : 2 }}>
                <Box sx={{ height: isMobile ? 250 : 300 }}>
                  <DynamicPieChart 
                    data={sectorChartData} 
                    options={chartOptions}
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={6}>
            <Card sx={{ height: '100%' }}>
              <CardHeader 
                title={
                  <Typography variant={isMobile ? "h6" : "h5"} component="h2">
                    Top 10 Companies by Trading Volume
                  </Typography>
                }
                sx={{ p: isMobile ? 1.5 : 2 }}
              />
              <Divider />
              <CardContent sx={{ p: isMobile ? 1.5 : 2 }}>
                <Box sx={{ height: isMobile ? 250 : 300 }}>
                  <DynamicBarChart 
                    data={companyChartData} 
                    options={chartOptions}
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}
      
      {/* Sector Tab */}
      {tabValue === 1 && (
        <Card>
          <CardHeader 
            title={
              <Typography variant={isMobile ? "h6" : "h5"} component="h2">
                Trading Volume by Sector
              </Typography>
            }
            sx={{ p: isMobile ? 1.5 : 2 }}
          />
          <Divider />
          <CardContent sx={{ p: isMobile ? 1.5 : 2 }}>
            <Box sx={{ height: isMobile ? 400 : 500 }}>
              <DynamicPieChart 
                data={sectorChartData} 
                options={{
                  ...chartOptions,
                  plugins: {
                    ...chartOptions.plugins,
                    legend: {
                      position: isMobile ? 'bottom' : 'right',
                      labels: {
                        boxWidth: isMobile ? 12 : 40,
                        padding: isMobile ? 10 : 20,
                        font: {
                          size: isMobile ? 10 : 12
                        }
                      }
                    },
                  },
                }}
              />
            </Box>
          </CardContent>
        </Card>
      )}
      
      {/* Company Tab */}
      {tabValue === 2 && (
        <Card>
          <CardHeader 
            title={
              <Typography variant={isMobile ? "h6" : "h5"} component="h2">
                Top 10 Companies by Trading Volume
              </Typography>
            }
            sx={{ p: isMobile ? 1.5 : 2 }}
          />
          <Divider />
          <CardContent sx={{ p: isMobile ? 1.5 : 2 }}>
            <Box sx={{ height: isMobile ? 400 : 500 }}>
              <DynamicBarChart 
                data={companyChartData} 
                options={{
                  ...chartOptions,
                  indexAxis: 'y',
                  plugins: {
                    ...chartOptions.plugins,
                    legend: {
                      display: !isMobile,
                    },
                  },
                }}
              />
            </Box>
          </CardContent>
        </Card>
      )}
      
      {/* Insider Tab */}
      {tabValue === 3 && (
        <Card>
          <CardHeader 
            title={
              <Typography variant={isMobile ? "h6" : "h5"} component="h2">
                Top 10 Insiders by Trading Volume
              </Typography>
            }
            sx={{ p: isMobile ? 1.5 : 2 }}
          />
          <Divider />
          <CardContent sx={{ p: isMobile ? 1.5 : 2 }}>
            <Box sx={{ height: isMobile ? 400 : 500 }}>
              <DynamicBarChart 
                data={insiderChartData} 
                options={{
                  ...chartOptions,
                  indexAxis: 'y',
                  plugins: {
                    ...chartOptions.plugins,
                    legend: {
                      display: !isMobile,
                    },
                  },
                }}
              />
            </Box>
          </CardContent>
        </Card>
      )}
    </Container>
  );
};

// Wrap the Analytics component with React.memo for top-level optimization
export default React.memo(Analytics);
