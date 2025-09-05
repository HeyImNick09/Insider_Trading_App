import React, { useEffect, useState } from 'react';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import { Box, CircularProgress, Typography, Paper } from '@mui/material';
import { visualizationService } from '../../services/visualizationService';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

/**
 * Trading Volume Chart component for insider trading data
 */
const TradingVolumeChart = ({ filters = {}, height = 300 }) => {
  const [chartData, setChartData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const data = await visualizationService.getTradingVolumeData(filters);
        
        setChartData({
          labels: data.dates,
          datasets: [
            {
              type: 'bar',
              label: 'Trade Count',
              data: data.counts,
              backgroundColor: 'rgba(75, 192, 192, 0.8)',
              borderColor: 'rgba(75, 192, 192, 1)',
              borderWidth: 1,
              yAxisID: 'y',
            },
            {
              type: 'line',
              label: 'Trade Value',
              data: data.values,
              backgroundColor: 'rgba(255, 99, 132, 0.2)',
              borderColor: 'rgba(255, 99, 132, 1)',
              borderWidth: 2,
              fill: false,
              yAxisID: 'y1',
              tension: 0.1,
            },
          ],
        });
        setError(null);
      } catch (err) {
        console.error('Error fetching trading volume data:', err);
        setError('Failed to load trading volume data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [filters]);

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Insider Trading Volume and Value',
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            let label = context.dataset.label || '';
            if (label) {
              label += ': ';
            }
            
            if (context.datasetIndex === 0) {
              // Trade count
              label += context.raw.toLocaleString();
              return label + ' trades';
            } else {
              // Trade value
              return label + new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: 'USD',
                minimumFractionDigits: 0,
                maximumFractionDigits: 0,
              }).format(context.raw);
            }
          }
        }
      }
    },
    scales: {
      y: {
        type: 'linear',
        display: true,
        position: 'left',
        title: {
          display: true,
          text: 'Trade Count'
        },
        beginAtZero: true,
      },
      y1: {
        type: 'linear',
        display: true,
        position: 'right',
        title: {
          display: true,
          text: 'Trade Value ($)'
        },
        beginAtZero: true,
        grid: {
          drawOnChartArea: false,
        },
        ticks: {
          callback: function(value) {
            return new Intl.NumberFormat('en-US', {
              style: 'currency',
              currency: 'USD',
              minimumFractionDigits: 0,
              maximumFractionDigits: 0,
              notation: 'compact',
              compactDisplay: 'short'
            }).format(value);
          }
        }
      },
    },
  };

  if (loading) {
    return (
      <Box 
        display="flex" 
        justifyContent="center" 
        alignItems="center" 
        height={height}
        component={Paper}
        elevation={2}
        p={2}
      >
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Box 
        display="flex" 
        justifyContent="center" 
        alignItems="center" 
        height={height}
        component={Paper}
        elevation={2}
        p={2}
      >
        <Typography color="error">{error}</Typography>
      </Box>
    );
  }

  if (!chartData || chartData.labels.length === 0) {
    return (
      <Box 
        display="flex" 
        justifyContent="center" 
        alignItems="center" 
        height={height}
        component={Paper}
        elevation={2}
        p={2}
      >
        <Typography>No data available</Typography>
      </Box>
    );
  }

  return (
    <Box 
      height={height} 
      component={Paper}
      elevation={2}
      p={2}
    >
      <Bar data={chartData} options={options} />
    </Box>
  );
};

export default TradingVolumeChart;
