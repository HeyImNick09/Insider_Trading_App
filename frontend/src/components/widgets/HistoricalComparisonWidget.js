import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  Card,
  CardContent,
  CardHeader,
  Divider,
  Typography,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Grid,
  CircularProgress,
  Alert,
  Button,
  Tooltip,
  IconButton,
  TextField,
  Autocomplete,
} from '@mui/material';
import {
  InfoOutlined as InfoIcon,
  DateRange as DateRangeIcon,
  CompareArrows as CompareIcon,
} from '@mui/icons-material';
import { 
  Chart as ChartJS, 
  CategoryScale, 
  LinearScale, 
  PointElement, 
  LineElement, 
  BarElement,
  Title, 
  Tooltip as ChartTooltip, 
  Legend,
  TimeScale,
} from 'chart.js';
import { Line, Bar } from 'react-chartjs-2';
import 'chartjs-adapter-date-fns';
import axios from 'axios';
import ExportMenu from '../common/ExportMenu';
import { useSnackbar } from 'notistack';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  ChartTooltip,
  Legend,
  TimeScale
);

// Mock data for development
const mockCompanies = [
  { id: 'c-1', ticker: 'AAPL', name: 'Apple Inc.' },
  { id: 'c-2', ticker: 'MSFT', name: 'Microsoft Corporation' },
  { id: 'c-3', ticker: 'GOOGL', name: 'Alphabet Inc.' },
  { id: 'c-4', ticker: 'AMZN', name: 'Amazon.com, Inc.' },
  { id: 'c-5', ticker: 'META', name: 'Meta Platforms, Inc.' },
];

const mockInsiders = [
  { id: 'i-1', name: 'Tim Cook', title: 'CEO', company: 'Apple Inc.', ticker: 'AAPL' },
  { id: 'i-2', name: 'Satya Nadella', title: 'CEO', company: 'Microsoft Corporation', ticker: 'MSFT' },
  { id: 'i-3', name: 'Sundar Pichai', title: 'CEO', company: 'Alphabet Inc.', ticker: 'GOOGL' },
];

const mockHistoricalData = {
  // Mock price history data
  priceHistory: {
    'AAPL': [
      { date: '2023-01-01', price: 130.28 },
      { date: '2023-02-01', price: 143.90 },
      { date: '2023-03-01', price: 151.03 },
      { date: '2023-04-01', price: 165.21 },
      { date: '2023-05-01', price: 173.57 },
      { date: '2023-06-01', price: 180.95 },
      { date: '2023-07-01', price: 188.61 },
      { date: '2023-08-01', price: 178.85 },
      { date: '2023-09-01', price: 171.21 },
      { date: '2023-10-01', price: 170.77 },
      { date: '2023-11-01', price: 189.37 },
      { date: '2023-12-01', price: 192.53 },
    ],
    'MSFT': [
      { date: '2023-01-01', price: 239.58 },
      { date: '2023-02-01', price: 249.22 },
      { date: '2023-03-01', price: 272.23 },
      { date: '2023-04-01', price: 288.45 },
      { date: '2023-05-01', price: 308.97 },
      { date: '2023-06-01', price: 328.60 },
      { date: '2023-07-01', price: 335.92 },
      { date: '2023-08-01', price: 321.86 },
      { date: '2023-09-01', price: 312.79 },
      { date: '2023-10-01', price: 326.67 },
      { date: '2023-11-01', price: 369.85 },
      { date: '2023-12-01', price: 374.51 },
    ],
    'GOOGL': [
      { date: '2023-01-01', price: 88.73 },
      { date: '2023-02-01', price: 89.35 },
      { date: '2023-03-01', price: 103.37 },
      { date: '2023-04-01', price: 108.22 },
      { date: '2023-05-01', price: 123.48 },
      { date: '2023-06-01', price: 119.70 },
      { date: '2023-07-01', price: 132.58 },
      { date: '2023-08-01', price: 126.67 },
      { date: '2023-09-01', price: 131.85 },
      { date: '2023-10-01', price: 123.40 },
      { date: '2023-11-01', price: 136.93 },
      { date: '2023-12-01', price: 139.69 },
    ],
  },
  // Mock insider trading volume data
  insiderTradingVolume: {
    'AAPL': [
      { date: '2023-01-01', buyVolume: 12500, sellVolume: 45000 },
      { date: '2023-02-01', buyVolume: 8000, sellVolume: 32000 },
      { date: '2023-03-01', buyVolume: 15000, sellVolume: 28000 },
      { date: '2023-04-01', buyVolume: 9500, sellVolume: 51000 },
      { date: '2023-05-01', buyVolume: 7200, sellVolume: 38000 },
      { date: '2023-06-01', buyVolume: 18000, sellVolume: 25000 },
      { date: '2023-07-01', buyVolume: 22000, sellVolume: 19000 },
      { date: '2023-08-01', buyVolume: 14500, sellVolume: 42000 },
      { date: '2023-09-01', buyVolume: 9800, sellVolume: 37000 },
      { date: '2023-10-01', buyVolume: 11200, sellVolume: 29000 },
      { date: '2023-11-01', buyVolume: 16800, sellVolume: 22000 },
      { date: '2023-12-01', buyVolume: 19500, sellVolume: 31000 },
    ],
    'MSFT': [
      { date: '2023-01-01', buyVolume: 9800, sellVolume: 38000 },
      { date: '2023-02-01', buyVolume: 11200, sellVolume: 29000 },
      { date: '2023-03-01', buyVolume: 7500, sellVolume: 42000 },
      { date: '2023-04-01', buyVolume: 13200, sellVolume: 31000 },
      { date: '2023-05-01', buyVolume: 18500, sellVolume: 27000 },
      { date: '2023-06-01', buyVolume: 15800, sellVolume: 33000 },
      { date: '2023-07-01', buyVolume: 12300, sellVolume: 39000 },
      { date: '2023-08-01', buyVolume: 9500, sellVolume: 45000 },
      { date: '2023-09-01', buyVolume: 14200, sellVolume: 28000 },
      { date: '2023-10-01', buyVolume: 16800, sellVolume: 32000 },
      { date: '2023-11-01', buyVolume: 21500, sellVolume: 19000 },
      { date: '2023-12-01', buyVolume: 18900, sellVolume: 25000 },
    ],
    'GOOGL': [
      { date: '2023-01-01', buyVolume: 14200, sellVolume: 32000 },
      { date: '2023-02-01', buyVolume: 9800, sellVolume: 41000 },
      { date: '2023-03-01', buyVolume: 12500, sellVolume: 35000 },
      { date: '2023-04-01', buyVolume: 16800, sellVolume: 28000 },
      { date: '2023-05-01', buyVolume: 21500, sellVolume: 22000 },
      { date: '2023-06-01', buyVolume: 18900, sellVolume: 31000 },
      { date: '2023-07-01', buyVolume: 15200, sellVolume: 37000 },
      { date: '2023-08-01', buyVolume: 11800, sellVolume: 43000 },
      { date: '2023-09-01', buyVolume: 13500, sellVolume: 29000 },
      { date: '2023-10-01', buyVolume: 17200, sellVolume: 25000 },
      { date: '2023-11-01', buyVolume: 22800, sellVolume: 19000 },
      { date: '2023-12-01', buyVolume: 19500, sellVolume: 27000 },
    ],
  },
  // Mock insider trading by individual
  insiderTradingByPerson: {
    'i-1': [
      { date: '2023-02-15', type: 'SELL', shares: 25000, value: 3750000 },
      { date: '2023-05-20', type: 'SELL', shares: 30000, value: 5250000 },
      { date: '2023-08-10', type: 'BUY', shares: 10000, value: 1750000 },
      { date: '2023-11-05', type: 'SELL', shares: 15000, value: 2850000 },
    ],
    'i-2': [
      { date: '2023-03-12', type: 'SELL', shares: 20000, value: 5600000 },
      { date: '2023-06-18', type: 'BUY', shares: 8000, value: 2640000 },
      { date: '2023-09-25', type: 'SELL', shares: 12000, value: 3720000 },
      { date: '2023-12-08', type: 'BUY', shares: 5000, value: 1875000 },
    ],
    'i-3': [
      { date: '2023-01-30', type: 'BUY', shares: 15000, value: 1350000 },
      { date: '2023-04-22', type: 'SELL', shares: 10000, value: 1100000 },
      { date: '2023-07-15', type: 'BUY', shares: 12000, value: 1620000 },
      { date: '2023-10-28', type: 'SELL', shares: 18000, value: 2250000 },
    ],
  },
};

const timeRanges = [
  { value: '1m', label: '1 Month' },
  { value: '3m', label: '3 Months' },
  { value: '6m', label: '6 Months' },
  { value: '1y', label: '1 Year' },
  { value: '2y', label: '2 Years' },
  { value: '5y', label: '5 Years' },
];

const comparisonTypes = [
  { value: 'price_vs_volume', label: 'Stock Price vs. Insider Trading Volume' },
  { value: 'buy_vs_sell', label: 'Insider Buy vs. Sell Volume' },
  { value: 'insider_comparison', label: 'Compare Insider Trading Patterns' },
  { value: 'company_comparison', label: 'Compare Companies' },
];

const HistoricalComparisonWidget = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [comparisonType, setComparisonType] = useState('price_vs_volume');
  const [timeRange, setTimeRange] = useState('1y');
  const [selectedCompanies, setSelectedCompanies] = useState([mockCompanies[0]]);
  const [selectedInsiders, setSelectedInsiders] = useState([]);
  const [chartData, setChartData] = useState(null);
  const [exportData, setExportData] = useState([]);
  const chartRef = useRef(null);
  const { enqueueSnackbar } = useSnackbar();
  
  useEffect(() => {
    fetchData();
  }, [comparisonType, timeRange, selectedCompanies, selectedInsiders]);
  
  // Prepare data for export whenever chart data changes
  useEffect(() => {
    if (chartData && chartData.data && chartData.data.datasets) {
      prepareExportData();
    }
  }, [chartData]);
  
  const fetchData = async () => {
    setLoading(true);
    setError(null);
    
    try {
      // In production, use actual API calls
      // const response = await axios.get('/api/v1/historical-data', {
      //   params: {
      //     comparisonType,
      //     timeRange,
      //     companies: selectedCompanies.map(c => c.ticker).join(','),
      //     insiders: selectedInsiders.map(i => i.id).join(','),
      //   }
      // });
      // const data = response.data;
      
      // Mock implementation
      setTimeout(() => {
        const data = prepareMockData();
        setChartData(data);
        setLoading(false);
      }, 1000);
    } catch (err) {
      console.error('Error fetching historical comparison data:', err);
      setError('Failed to load historical data. Please try again.');
      setLoading(false);
    }
  };
  
  const prepareMockData = () => {
    switch (comparisonType) {
      case 'price_vs_volume':
        return preparePriceVsVolumeData();
      case 'buy_vs_sell':
        return prepareBuyVsSellData();
      case 'insider_comparison':
        return prepareInsiderComparisonData();
      case 'company_comparison':
        return prepareCompanyComparisonData();
      default:
        return null;
    }
  };
  
  const preparePriceVsVolumeData = () => {
    const ticker = selectedCompanies[0]?.ticker;
    if (!ticker) return null;
    
    const priceData = mockHistoricalData.priceHistory[ticker] || [];
    const volumeData = mockHistoricalData.insiderTradingVolume[ticker] || [];
    
    return {
      type: 'line',
      data: {
        labels: priceData.map(d => d.date),
        datasets: [
          {
            label: `${ticker} Stock Price`,
            data: priceData.map(d => d.price),
            borderColor: 'rgba(75, 192, 192, 1)',
            backgroundColor: 'rgba(75, 192, 192, 0.2)',
            yAxisID: 'y',
          },
          {
            label: 'Total Insider Trading Volume',
            data: volumeData.map(d => d.buyVolume + d.sellVolume),
            borderColor: 'rgba(153, 102, 255, 1)',
            backgroundColor: 'rgba(153, 102, 255, 0.2)',
            yAxisID: 'y1',
          }
        ]
      },
      options: {
        responsive: true,
        interaction: {
          mode: 'index',
          intersect: false,
        },
        scales: {
          y: {
            type: 'linear',
            display: true,
            position: 'left',
            title: {
              display: true,
              text: 'Stock Price ($)'
            }
          },
          y1: {
            type: 'linear',
            display: true,
            position: 'right',
            title: {
              display: true,
              text: 'Trading Volume (Shares)'
            },
            grid: {
              drawOnChartArea: false,
            },
          },
        }
      }
    };
  };
  
  const prepareBuyVsSellData = () => {
    const ticker = selectedCompanies[0]?.ticker;
    if (!ticker) return null;
    
    const volumeData = mockHistoricalData.insiderTradingVolume[ticker] || [];
    
    return {
      type: 'bar',
      data: {
        labels: volumeData.map(d => d.date),
        datasets: [
          {
            label: 'Buy Volume',
            data: volumeData.map(d => d.buyVolume),
            backgroundColor: 'rgba(75, 192, 192, 0.7)',
          },
          {
            label: 'Sell Volume',
            data: volumeData.map(d => d.sellVolume),
            backgroundColor: 'rgba(255, 99, 132, 0.7)',
          }
        ]
      },
      options: {
        responsive: true,
        scales: {
          x: {
            stacked: false,
          },
          y: {
            stacked: false,
            title: {
              display: true,
              text: 'Trading Volume (Shares)'
            }
          }
        }
      }
    };
  };
  
  const prepareInsiderComparisonData = () => {
    if (selectedInsiders.length === 0) return null;
    
    const datasets = selectedInsiders.map(insider => {
      const insiderData = mockHistoricalData.insiderTradingByPerson[insider.id] || [];
      return {
        label: insider.name,
        data: insiderData.map(d => ({
          x: d.date,
          y: d.value,
          type: d.type,
          shares: d.shares
        })),
        borderColor: insider.id === 'i-1' ? 'rgba(75, 192, 192, 1)' : 
                    insider.id === 'i-2' ? 'rgba(153, 102, 255, 1)' : 
                    'rgba(255, 159, 64, 1)',
        backgroundColor: insider.id === 'i-1' ? 'rgba(75, 192, 192, 0.5)' : 
                        insider.id === 'i-2' ? 'rgba(153, 102, 255, 0.5)' : 
                        'rgba(255, 159, 64, 0.5)',
        pointStyle: (ctx) => {
          const point = ctx.dataset.data[ctx.dataIndex];
          return point.type === 'BUY' ? 'triangle' : 'circle';
        },
        pointRadius: 8,
      };
    });
    
    return {
      type: 'line',
      data: {
        datasets
      },
      options: {
        responsive: true,
        scales: {
          x: {
            type: 'time',
            time: {
              unit: 'month'
            },
            title: {
              display: true,
              text: 'Date'
            }
          },
          y: {
            title: {
              display: true,
              text: 'Transaction Value ($)'
            }
          }
        },
        plugins: {
          tooltip: {
            callbacks: {
              label: (context) => {
                const point = context.dataset.data[context.dataIndex];
                return [
                  `${context.dataset.label}: ${point.type}`,
                  `Value: $${point.y.toLocaleString()}`,
                  `Shares: ${point.shares.toLocaleString()}`
                ];
              }
            }
          }
        }
      }
    };
  };
  
  const prepareCompanyComparisonData = () => {
    if (selectedCompanies.length === 0) return null;
    
    const datasets = selectedCompanies.map(company => {
      const priceData = mockHistoricalData.priceHistory[company.ticker] || [];
      
      // Normalize prices to percentage change from first data point
      const firstPrice = priceData[0]?.price || 0;
      const normalizedData = priceData.map(d => ({
        x: d.date,
        y: firstPrice ? ((d.price - firstPrice) / firstPrice) * 100 : 0
      }));
      
      return {
        label: company.ticker,
        data: normalizedData,
        borderColor: company.ticker === 'AAPL' ? 'rgba(75, 192, 192, 1)' : 
                    company.ticker === 'MSFT' ? 'rgba(153, 102, 255, 1)' : 
                    'rgba(255, 159, 64, 1)',
        backgroundColor: company.ticker === 'AAPL' ? 'rgba(75, 192, 192, 0.2)' : 
                        company.ticker === 'MSFT' ? 'rgba(153, 102, 255, 0.2)' : 
                        'rgba(255, 159, 64, 0.2)',
      };
    });
    
    return {
      type: 'line',
      data: {
        datasets
      },
      options: {
        responsive: true,
        scales: {
          x: {
            type: 'time',
            time: {
              unit: 'month'
            },
            title: {
              display: true,
              text: 'Date'
            }
          },
          y: {
            title: {
              display: true,
              text: 'Price Change (%)'
            }
          }
        }
      }
    };
  };
  
  const handleComparisonTypeChange = (event) => {
    const newType = event.target.value;
    setComparisonType(newType);
    
    // Reset selections based on comparison type
    if (newType === 'insider_comparison') {
      setSelectedCompanies([]);
      if (selectedInsiders.length === 0) {
        setSelectedInsiders([mockInsiders[0]]);
      }
    } else {
      if (selectedCompanies.length === 0) {
        setSelectedCompanies([mockCompanies[0]]);
      }
      if (newType !== 'company_comparison') {
        setSelectedCompanies([selectedCompanies[0] || mockCompanies[0]]);
      }
      if (newType !== 'insider_comparison') {
        setSelectedInsiders([]);
      }
    }
  };
  
  const prepareExportData = () => {
    if (!chartData || !chartData.data) return;
    
    const { datasets, labels } = chartData.data;
    const exportRows = [];
    
    // For each data point (x-axis label)
    if (Array.isArray(labels)) {
      // Standard chart with labels array
      labels.forEach((label, index) => {
        const row = { date: label };
        
        // Add each dataset's value for this label
        datasets.forEach(dataset => {
          if (dataset.data && dataset.data[index] !== undefined) {
            row[dataset.label] = dataset.data[index];
          }
        });
        
        exportRows.push(row);
      });
    } else if (datasets.length > 0 && Array.isArray(datasets[0].data)) {
      // Time series chart with x,y data points
      const allDates = new Set();
      
      // Collect all dates from all datasets
      datasets.forEach(dataset => {
        dataset.data.forEach(point => {
          if (point.x) allDates.add(point.x);
        });
      });
      
      // Sort dates
      const sortedDates = Array.from(allDates).sort();
      
      // Create a row for each date
      sortedDates.forEach(date => {
        const row = { date };
        
        // Add each dataset's value for this date
        datasets.forEach(dataset => {
          const point = dataset.data.find(p => p.x === date);
          if (point) {
            row[dataset.label] = point.y;
            if (point.type) row[`${dataset.label} Type`] = point.type;
            if (point.shares) row[`${dataset.label} Shares`] = point.shares;
          }
        });
        
        exportRows.push(row);
      });
    }
    
    setExportData(exportRows);
  };
  
  const handleExportStart = () => {
    enqueueSnackbar('Preparing export...', { variant: 'info' });
  };
  
  const handleExportComplete = (format) => {
    enqueueSnackbar(`Data successfully exported as ${format.toUpperCase()}`, { variant: 'success' });
  };
  
  const handleExportError = (error) => {
    enqueueSnackbar(`Export failed: ${error}`, { variant: 'error' });
  };
  
  const renderChart = () => {
    if (!chartData) return null;
    
    switch (chartData.type) {
      case 'line':
        return <Line ref={chartRef} data={chartData.data} options={chartData.options} />;
      case 'bar':
        return <Bar ref={chartRef} data={chartData.data} options={chartData.options} />;
      default:
        return null;
    }
  };
  
  const renderControls = () => {
    return (
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} md={4}>
          <FormControl fullWidth>
            <InputLabel id="comparison-type-label">Comparison Type</InputLabel>
            <Select
              labelId="comparison-type-label"
              id="comparison-type"
              value={comparisonType}
              label="Comparison Type"
              onChange={handleComparisonTypeChange}
            >
              {comparisonTypes.map(type => (
                <MenuItem key={type.value} value={type.value}>{type.label}</MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        
        <Grid item xs={12} md={2}>
          <FormControl fullWidth>
            <InputLabel id="time-range-label">Time Range</InputLabel>
            <Select
              labelId="time-range-label"
              id="time-range"
              value={timeRange}
              label="Time Range"
              onChange={(e) => setTimeRange(e.target.value)}
            >
              {timeRanges.map(range => (
                <MenuItem key={range.value} value={range.value}>{range.label}</MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        
        {(comparisonType === 'price_vs_volume' || comparisonType === 'buy_vs_sell' || comparisonType === 'company_comparison') && (
          <Grid item xs={12} md={comparisonType === 'company_comparison' ? 6 : 3}>
            <Autocomplete
              multiple={comparisonType === 'company_comparison'}
              id="companies-select"
              options={mockCompanies}
              value={selectedCompanies}
              onChange={(event, newValue) => {
                if (comparisonType !== 'company_comparison' && newValue.length > 1) {
                  setSelectedCompanies([newValue[newValue.length - 1]]);
                } else {
                  setSelectedCompanies(newValue);
                }
              }}
              getOptionLabel={(option) => `${option.ticker} - ${option.name}`}
              renderInput={(params) => (
                <TextField
                  {...params}
                  label="Company"
                  placeholder={comparisonType === 'company_comparison' ? "Select companies" : "Select a company"}
                />
              )}
            />
          </Grid>
        )}
        
        {comparisonType === 'insider_comparison' && (
          <Grid item xs={12} md={6}>
            <Autocomplete
              multiple
              id="insiders-select"
              options={mockInsiders}
              value={selectedInsiders}
              onChange={(event, newValue) => setSelectedInsiders(newValue)}
              getOptionLabel={(option) => `${option.name} (${option.title}, ${option.ticker})`}
              renderInput={(params) => (
                <TextField
                  {...params}
                  label="Insiders"
                  placeholder="Select insiders to compare"
                />
              )}
            />
          </Grid>
        )}
        
        <Grid item xs={12} md={comparisonType === 'insider_comparison' || comparisonType === 'company_comparison' ? 12 : 3} 
          sx={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center' }}
        >
          <ExportMenu
            data={exportData}
            filename={`insider-trading-${comparisonType}-${timeRange}`}
            chartRef={chartRef}
            title={`Insider Trading - ${comparisonType.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}`}
            options={{
              dateFields: ['date'],
              currencyFields: ['value', 'price']
            }}
            iconButton
            onExportStart={handleExportStart}
            onExportComplete={handleExportComplete}
            onExportError={handleExportError}
          />
        </Grid>
      </Grid>
    );
  };
  
  return (
    <Card>
      <CardHeader 
        title="Historical Data Comparison" 
        action={
          <Tooltip title="Compare historical insider trading data with stock prices and other metrics">
            <IconButton>
              <InfoIcon />
            </IconButton>
          </Tooltip>
        }
      />
      <Divider />
      <CardContent>
        {renderControls()}
        
        {error && (
          <Alert severity="error" sx={{ mb: 3 }}>
            {error}
          </Alert>
        )}
        
        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
            <CircularProgress />
          </Box>
        ) : chartData ? (
          <Box sx={{ height: 400 }}>
            {renderChart()}
          </Box>
        ) : (
          <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: 300 }}>
            <Typography color="text.secondary">
              Select comparison options to view historical data
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

export default HistoricalComparisonWidget;
