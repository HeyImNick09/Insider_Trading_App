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
 * Insider Activity Chart component for insider trading data
 */
const InsiderActivityChart = ({ filters = {}, height = 300 }) => {
  const [chartData, setChartData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const data = await visualizationService.getInsiderActivity(filters);
        
        setChartData({
          labels: data.insider_names,
          datasets: [
            {
              label: 'Trading Value',
              data: data.trade_values,
              backgroundColor: 'rgba(54, 162, 235, 0.8)',
              borderColor: 'rgba(54, 162, 235, 1)',
              borderWidth: 1,
            },
          ],
        });
        
        // Store insider titles for tooltip display
        setChartData(prev => ({
          ...prev,
          insiderTitles: data.insider_titles,
          tradeCounts: data.trade_counts
        }));
        
        setError(null);
      } catch (err) {
        console.error('Error fetching insider activity data:', err);
        setError('Failed to load insider activity data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [filters]);

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    indexAxis: 'y', // Horizontal bar chart
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Top Insider Trading Activity',
      },
      tooltip: {
        callbacks: {
          title: function(context) {
            const index = context[0].dataIndex;
            const name = chartData.labels[index];
            const title = chartData.insiderTitles[index];
            return `${name} (${title})`;
          },
          label: function(context) {
            const value = context.raw;
            const index = context.dataIndex;
            const tradeCount = chartData.tradeCounts[index];
            
            return [
              `Value: ${new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: 'USD',
                minimumFractionDigits: 0,
                maximumFractionDigits: 0,
              }).format(value)}`,
              `Trades: ${tradeCount}`
            ];
          }
        }
      }
    },
    scales: {
      x: {
        beginAtZero: true,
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
      }
    }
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

export default InsiderActivityChart;
