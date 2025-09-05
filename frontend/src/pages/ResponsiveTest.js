import React, { useState, useEffect } from 'react';
import { 
  Box, 
  Typography, 
  Container, 
  Paper, 
  Grid, 
  Card, 
  CardContent, 
  CardHeader,
  Tabs,
  Tab,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  useTheme,
  useMediaQuery
} from '@mui/material';
import ResponsiveTester from '../components/ResponsiveTester';
import { Bar, Line, Pie } from 'react-chartjs-2';
import { Chart as ChartJS, registerables } from 'chart.js';
import DataExportButton from '../components/DataExportButton';

// Register ChartJS components
ChartJS.register(...registerables);

/**
 * ResponsiveTest Page
 * 
 * A comprehensive test page for verifying responsive design across all components
 */
const ResponsiveTest = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));
  const isTablet = useMediaQuery(theme.breakpoints.between('sm', 'md'));
  
  const [tabValue, setTabValue] = useState(0);
  const [mockData, setMockData] = useState({
    trades: [],
    chartData: null,
    loading: true
  });

  // Generate mock data for testing
  useEffect(() => {
    // Mock trades data
    const mockTrades = Array(20).fill().map((_, index) => ({
      id: `trade-${index}`,
      date: new Date(2025, 7, index + 1).toISOString().split('T')[0],
      company: `Company ${String.fromCharCode(65 + (index % 26))}`,
      ticker: `TKR${index}`,
      insider: `John Doe ${index}`,
      position: index % 3 === 0 ? 'CEO' : index % 3 === 1 ? 'CFO' : 'Director',
      tradeType: index % 2 === 0 ? 'Buy' : 'Sell',
      shares: Math.floor(Math.random() * 10000) + 1000,
      price: (Math.random() * 200 + 10).toFixed(2),
      value: (Math.random() * 1000000 + 50000).toFixed(2),
    }));

    // Mock chart data
    const chartLabels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug'];
    const mockChartData = {
      labels: chartLabels,
      datasets: [
        {
          label: 'Buy Transactions',
          data: chartLabels.map(() => Math.floor(Math.random() * 100)),
          backgroundColor: 'rgba(75, 192, 192, 0.6)',
          borderColor: 'rgba(75, 192, 192, 1)',
          borderWidth: 1,
        },
        {
          label: 'Sell Transactions',
          data: chartLabels.map(() => Math.floor(Math.random() * 100)),
          backgroundColor: 'rgba(255, 99, 132, 0.6)',
          borderColor: 'rgba(255, 99, 132, 1)',
          borderWidth: 1,
        },
      ],
    };

    // Set mock data with a delay to simulate loading
    setTimeout(() => {
      setMockData({
        trades: mockTrades,
        chartData: mockChartData,
        loading: false
      });
    }, 500);
  }, []);

  // Handle tab change
  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  // Chart options with responsive settings
  const getChartOptions = (title) => {
    return {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: isMobile ? 'bottom' : 'top',
          labels: {
            boxWidth: isMobile ? 10 : 20,
            font: {
              size: isMobile ? 10 : 12
            }
          }
        },
        title: {
          display: true,
          text: title,
          font: {
            size: isMobile ? 14 : 16
          }
        },
        tooltip: {
          titleFont: {
            size: isMobile ? 10 : 12
          },
          bodyFont: {
            size: isMobile ? 10 : 12
          }
        }
      },
      scales: {
        x: {
          ticks: {
            font: {
              size: isMobile ? 8 : 12
            }
          }
        },
        y: {
          ticks: {
            font: {
              size: isMobile ? 8 : 12
            }
          }
        }
      }
    };
  };

  return (
    <ResponsiveTester>
      <Container maxWidth="xl" sx={{ 
        mt: isMobile ? 2 : 4, 
        mb: isMobile ? 2 : 4,
        px: isMobile ? 1 : 3 
      }}>
        <Box sx={{ mb: isMobile ? 2 : 4 }}>
          <Typography variant={isMobile ? "h5" : "h4"} component="h1" gutterBottom>
            Responsive Design Test Page
          </Typography>
          <Typography variant="body1" color="text.secondary" paragraph>
            This page demonstrates responsive design across all major components.
          </Typography>
        </Box>

        {/* Test Section: Header with Export Buttons */}
        <Paper sx={{ p: isMobile ? 2 : 3, mb: isMobile ? 2 : 4 }}>
          <Box sx={{ 
            display: 'flex', 
            flexDirection: isMobile ? 'column' : 'row',
            justifyContent: 'space-between',
            alignItems: isMobile ? 'flex-start' : 'center',
            mb: 2
          }}>
            <Typography variant={isMobile ? "h6" : "h5"} component="h2">
              Export Functionality Test
            </Typography>
            
            <Box sx={{ 
              display: 'flex', 
              gap: 1, 
              mt: isMobile ? 1 : 0,
              flexWrap: 'wrap'
            }}>
              <DataExportButton 
                data={mockData.trades} 
                filename="trades_data" 
                label={isMobile ? "CSV" : "Export CSV"}
                format="csv"
                size={isMobile ? "small" : "medium"}
              />
              <DataExportButton 
                data={mockData.trades} 
                filename="trades_data" 
                label={isMobile ? "Excel" : "Export Excel"}
                format="xlsx"
                size={isMobile ? "small" : "medium"}
              />
              <DataExportButton 
                data={mockData.trades} 
                filename="trades_data" 
                label={isMobile ? "PDF" : "Export PDF"}
                format="pdf"
                size={isMobile ? "small" : "medium"}
              />
            </Box>
          </Box>
          
          <Typography variant="body2">
            The export buttons above demonstrate responsive sizing and labeling.
          </Typography>
        </Paper>

        {/* Test Section: Tabs */}
        <Paper sx={{ mb: isMobile ? 2 : 4 }}>
          <Tabs 
            value={tabValue} 
            onChange={handleTabChange}
            variant={isMobile ? "scrollable" : "fullWidth"}
            scrollButtons={isMobile ? "auto" : false}
            sx={{
              '& .MuiTab-root': {
                fontSize: isMobile ? '0.75rem' : '0.875rem',
                minWidth: isMobile ? 'auto' : 120,
                px: isMobile ? 1 : 2
              }
            }}
          >
            <Tab label="Dashboard Components" />
            <Tab label="Trades Table" />
            <Tab label="Analytics Charts" />
          </Tabs>
          
          <Box sx={{ p: isMobile ? 2 : 3 }}>
            {/* Tab 1: Dashboard Components */}
            {tabValue === 0 && (
              <Grid container spacing={isMobile ? 2 : 3}>
                {/* Stats Cards */}
                {[1, 2, 3, 4].map((item) => (
                  <Grid item xs={12} sm={6} md={3} key={`stat-${item}`}>
                    <Card>
                      <CardContent sx={{ p: isMobile ? 1.5 : 2 }}>
                        <Typography variant="h6" sx={{ fontSize: isMobile ? '1rem' : '1.25rem' }}>
                          Stat Card {item}
                        </Typography>
                        <Typography variant="h4" sx={{ fontSize: isMobile ? '1.5rem' : '2.125rem' }}>
                          {Math.floor(Math.random() * 1000)}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Sample statistic description
                        </Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
                
                {/* Alerts Widget */}
                <Grid item xs={12} md={6}>
                  <Card>
                    <CardHeader 
                      title="Recent Alerts" 
                      titleTypographyProps={{ 
                        variant: isMobile ? 'subtitle1' : 'h6' 
                      }}
                      sx={{ pb: 0 }}
                    />
                    <CardContent>
                      {[1, 2, 3].map((item) => (
                        <Box 
                          key={`alert-${item}`}
                          sx={{ 
                            display: 'flex', 
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            mb: 1,
                            pb: 1,
                            borderBottom: '1px solid',
                            borderColor: 'divider'
                          }}
                        >
                          <Box>
                            <Typography variant={isMobile ? "body2" : "body1"}>
                              Alert {item}: Unusual activity detected
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              2 hours ago
                            </Typography>
                          </Box>
                          <Chip 
                            label={item % 2 === 0 ? "High" : "Medium"} 
                            color={item % 2 === 0 ? "error" : "warning"}
                            size={isMobile ? "small" : "medium"}
                          />
                        </Box>
                      ))}
                    </CardContent>
                  </Card>
                </Grid>
                
                {/* Recent Activity Widget */}
                <Grid item xs={12} md={6}>
                  <Card>
                    <CardHeader 
                      title="Recent Activity" 
                      titleTypographyProps={{ 
                        variant: isMobile ? 'subtitle1' : 'h6' 
                      }}
                      sx={{ pb: 0 }}
                    />
                    <CardContent>
                      {[1, 2, 3].map((item) => (
                        <Box 
                          key={`activity-${item}`}
                          sx={{ 
                            display: 'flex', 
                            justifyContent: 'space-between',
                            mb: 1,
                            pb: 1,
                            borderBottom: '1px solid',
                            borderColor: 'divider'
                          }}
                        >
                          <Box>
                            <Typography variant={isMobile ? "body2" : "body1"}>
                              {item % 2 === 0 ? "Buy" : "Sell"} transaction recorded
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              Company XYZ • {item} hour{item !== 1 ? 's' : ''} ago
                            </Typography>
                          </Box>
                          <Chip 
                            label={item % 2 === 0 ? "Buy" : "Sell"} 
                            color={item % 2 === 0 ? "success" : "error"}
                            size={isMobile ? "small" : "medium"}
                          />
                        </Box>
                      ))}
                    </CardContent>
                  </Card>
                </Grid>
              </Grid>
            )}
            
            {/* Tab 2: Trades Table */}
            {tabValue === 1 && (
              <Box>
                <Box sx={{ 
                  display: 'flex', 
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  mb: 2,
                  flexDirection: isMobile ? 'column' : 'row'
                }}>
                  <Typography variant={isMobile ? "subtitle1" : "h6"} sx={{ mb: isMobile ? 1 : 0 }}>
                    Recent Insider Trades
                  </Typography>
                  
                  <Button 
                    variant="outlined" 
                    size={isMobile ? "small" : "medium"}
                  >
                    {isMobile ? "Filters" : "Show Filters"}
                  </Button>
                </Box>
                
                <TableContainer component={Paper} sx={{ mb: 2 }}>
                  <Table size={isMobile ? "small" : "medium"}>
                    <TableHead>
                      <TableRow>
                        <TableCell>Date</TableCell>
                        <TableCell>Company</TableCell>
                        {!isMobile && <TableCell>Insider</TableCell>}
                        <TableCell>Type</TableCell>
                        {!isMobile && <TableCell align="right">Shares</TableCell>}
                        {!isMobile && <TableCell align="right">Price</TableCell>}
                        <TableCell align="right">Value</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {mockData.trades.slice(0, isMobile ? 5 : 10).map((trade) => (
                        <TableRow key={trade.id}>
                          <TableCell>{trade.date}</TableCell>
                          <TableCell>{trade.company}</TableCell>
                          {!isMobile && <TableCell>{trade.insider}</TableCell>}
                          <TableCell>
                            <Chip 
                              label={trade.tradeType} 
                              color={trade.tradeType === 'Buy' ? 'success' : 'error'}
                              size={isMobile ? "small" : "medium"}
                              sx={{ 
                                fontSize: isMobile ? '0.625rem' : '0.75rem',
                                height: isMobile ? '24px' : '32px'
                              }}
                            />
                          </TableCell>
                          {!isMobile && <TableCell align="right">{trade.shares.toLocaleString()}</TableCell>}
                          {!isMobile && <TableCell align="right">${trade.price}</TableCell>}
                          <TableCell align="right">${parseInt(trade.value).toLocaleString()}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
                
                <Box sx={{ 
                  display: 'flex', 
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexDirection: isMobile ? 'column' : 'row',
                  gap: isMobile ? 1 : 0
                }}>
                  <Typography variant="caption" sx={{ fontSize: isMobile ? '0.625rem' : '0.75rem' }}>
                    Showing {isMobile ? 5 : 10} of {mockData.trades.length} trades
                  </Typography>
                  
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Button size={isMobile ? "small" : "medium"} disabled>Previous</Button>
                    <Button size={isMobile ? "small" : "medium"}>Next</Button>
                  </Box>
                </Box>
              </Box>
            )}
            
            {/* Tab 3: Analytics Charts */}
            {tabValue === 2 && mockData.chartData && (
              <Grid container spacing={isMobile ? 2 : 3}>
                {/* Bar Chart */}
                <Grid item xs={12} md={6}>
                  <Card>
                    <CardHeader 
                      title="Monthly Transactions" 
                      titleTypographyProps={{ 
                        variant: isMobile ? 'subtitle1' : 'h6' 
                      }}
                    />
                    <CardContent>
                      <Box sx={{ height: isMobile ? 200 : 300 }}>
                        <Bar 
                          data={mockData.chartData} 
                          options={getChartOptions('Transaction Volume by Month')} 
                        />
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
                
                {/* Line Chart */}
                <Grid item xs={12} md={6}>
                  <Card>
                    <CardHeader 
                      title="Transaction Trends" 
                      titleTypographyProps={{ 
                        variant: isMobile ? 'subtitle1' : 'h6' 
                      }}
                    />
                    <CardContent>
                      <Box sx={{ height: isMobile ? 200 : 300 }}>
                        <Line 
                          data={mockData.chartData} 
                          options={getChartOptions('Transaction Trends Over Time')} 
                        />
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
                
                {/* Pie Chart */}
                <Grid item xs={12} md={6}>
                  <Card>
                    <CardHeader 
                      title="Transaction Distribution" 
                      titleTypographyProps={{ 
                        variant: isMobile ? 'subtitle1' : 'h6' 
                      }}
                    />
                    <CardContent>
                      <Box sx={{ 
                        height: isMobile ? 200 : 300,
                        display: 'flex',
                        justifyContent: 'center'
                      }}>
                        <Pie 
                          data={{
                            labels: ['Buy', 'Sell'],
                            datasets: [{
                              data: [60, 40],
                              backgroundColor: [
                                'rgba(75, 192, 192, 0.6)',
                                'rgba(255, 99, 132, 0.6)'
                              ],
                              borderColor: [
                                'rgba(75, 192, 192, 1)',
                                'rgba(255, 99, 132, 1)'
                              ],
                              borderWidth: 1
                            }]
                          }} 
                          options={{
                            ...getChartOptions('Buy vs Sell Distribution'),
                            maintainAspectRatio: false
                          }} 
                        />
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
                
                {/* Stats Summary */}
                <Grid item xs={12} md={6}>
                  <Card>
                    <CardHeader 
                      title="Key Metrics" 
                      titleTypographyProps={{ 
                        variant: isMobile ? 'subtitle1' : 'h6' 
                      }}
                    />
                    <CardContent>
                      <Grid container spacing={2}>
                        {['Buy Volume', 'Sell Volume', 'Net Volume', 'Avg Transaction'].map((metric, index) => (
                          <Grid item xs={6} key={metric}>
                            <Typography variant="body2" color="text.secondary">
                              {metric}
                            </Typography>
                            <Typography variant={isMobile ? "h6" : "h5"}>
                              {index % 2 === 0 ? '$' : ''}{Math.floor(Math.random() * 1000000).toLocaleString()}
                            </Typography>
                          </Grid>
                        ))}
                      </Grid>
                    </CardContent>
                  </Card>
                </Grid>
              </Grid>
            )}
          </Box>
        </Paper>
        
        {/* Device Information */}
        <Paper sx={{ p: isMobile ? 2 : 3 }}>
          <Typography variant="h6" gutterBottom>
            Current Device Information
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={6} sm={3}>
              <Typography variant="body2" color="text.secondary">Device Type</Typography>
              <Typography variant="body1">
                {isMobile ? 'Mobile' : isTablet ? 'Tablet' : 'Desktop'}
              </Typography>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Typography variant="body2" color="text.secondary">Screen Width</Typography>
              <Typography variant="body1">{window.innerWidth}px</Typography>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Typography variant="body2" color="text.secondary">Screen Height</Typography>
              <Typography variant="body1">{window.innerHeight}px</Typography>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Typography variant="body2" color="text.secondary">Pixel Ratio</Typography>
              <Typography variant="body1">{window.devicePixelRatio}</Typography>
            </Grid>
          </Grid>
          
          <Box sx={{ mt: 2 }}>
            <Typography variant="body2" color="text.secondary">Material-UI Breakpoints</Typography>
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mt: 1 }}>
              {Object.entries(theme.breakpoints.values).map(([key, value]) => (
                <Chip 
                  key={key}
                  label={`${key}: ${value}px`}
                  variant={window.innerWidth >= value ? "filled" : "outlined"}
                  size={isMobile ? "small" : "medium"}
                />
              ))}
            </Box>
          </Box>
        </Paper>
      </Container>
    </ResponsiveTester>
  );
};

export default ResponsiveTest;
