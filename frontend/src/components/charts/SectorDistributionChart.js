import React, { useEffect, useState } from 'react';
import { Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend
} from 'chart.js';
import { Box, CircularProgress, Typography, Paper } from '@mui/material';
import { visualizationService } from '../../services/visualizationService';

// Register ChartJS components
ChartJS.register(
  ArcElement,
  Tooltip,
  Legend
);

// Generate colors for chart segments
const generateColors = (count) => {
  const baseColors = [
    'rgba(255, 99, 132, 0.8)',
    'rgba(54, 162, 235, 0.8)',
    'rgba(255, 206, 86, 0.8)',
    'rgba(75, 192, 192, 0.8)',
    'rgba(153, 102, 255, 0.8)',
    'rgba(255, 159, 64, 0.8)',
    'rgba(199, 199, 199, 0.8)',
    'rgba(83, 102, 255, 0.8)',
    'rgba(40, 159, 64, 0.8)',
    'rgba(210, 199, 199, 0.8)',
  ];
  
  const borderColors = baseColors.map(color => color.replace('0.8', '1'));
  
  // If we need more colors than in our base set, generate them
  if (count > baseColors.length) {
    for (let i = baseColors.length; i < count; i++) {
      const r = Math.floor(Math.random() * 255);
      const g = Math.floor(Math.random() * 255);
      const b = Math.floor(Math.random() * 255);
      baseColors.push(`rgba(${r}, ${g}, ${b}, 0.8)`);
      borderColors.push(`rgba(${r}, ${g}, ${b}, 1)`);
    }
  }
  
  return { backgroundColor: baseColors.slice(0, count), borderColor: borderColors.slice(0, count) };
};

/**
 * Sector Distribution Chart component for insider trading data
 */
const SectorDistributionChart = ({ filters = {}, height = 300 }) => {
  const [chartData, setChartData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const data = await visualizationService.getSectorDistribution(filters);
        
        const { backgroundColor, borderColor } = generateColors(data.sectors.length);
        
        setChartData({
          labels: data.sectors,
          datasets: [
            {
              data: data.values,
              backgroundColor,
              borderColor,
              borderWidth: 1,
            },
          ],
        });
        setError(null);
      } catch (err) {
        console.error('Error fetching sector distribution data:', err);
        setError('Failed to load sector distribution data');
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
        position: 'right',
      },
      title: {
        display: true,
        text: 'Insider Trading by Sector',
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            const label = context.label || '';
            const value = context.raw;
            const total = context.chart.data.datasets[0].data.reduce((a, b) => a + b, 0);
            const percentage = Math.round((value / total) * 100);
            
            return `${label}: ${new Intl.NumberFormat('en-US', {
              style: 'currency',
              currency: 'USD',
              minimumFractionDigits: 0,
              maximumFractionDigits: 0,
            }).format(value)} (${percentage}%)`;
          }
        }
      }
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
      <Doughnut data={chartData} options={options} />
    </Box>
  );
};

export default SectorDistributionChart;
