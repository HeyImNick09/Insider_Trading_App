import React from 'react';
import { Box, Typography, Tooltip } from '@mui/material';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import TrendingDownIcon from '@mui/icons-material/TrendingDown';
import TrendingFlatIcon from '@mui/icons-material/TrendingFlat';

/**
 * A trend indicator widget that shows the direction and percentage change
 */
const TrendIndicator = ({ 
  value, 
  previousValue, 
  label = '', 
  positiveIsGood = true,
  showIcon = true,
  size = 'medium',
  tooltipText = ''
}) => {
  // Calculate percentage change
  const calculateChange = () => {
    if (!previousValue || previousValue === 0) return 0;
    return ((value - previousValue) / Math.abs(previousValue)) * 100;
  };

  const percentChange = calculateChange();
  
  // Determine if trend is positive, negative, or neutral
  const getTrendType = () => {
    if (percentChange > 0) return 'positive';
    if (percentChange < 0) return 'negative';
    return 'neutral';
  };
  
  const trendType = getTrendType();
  
  // Determine color based on trend type and whether positive is good
  const getColor = () => {
    if (trendType === 'positive') {
      return positiveIsGood ? 'success.main' : 'error.main';
    }
    if (trendType === 'negative') {
      return positiveIsGood ? 'error.main' : 'success.main';
    }
    return 'text.secondary';
  };
  
  const color = getColor();
  
  // Get appropriate icon based on trend
  const getIcon = () => {
    if (trendType === 'positive') return <TrendingUpIcon fontSize={size} />;
    if (trendType === 'negative') return <TrendingDownIcon fontSize={size} />;
    return <TrendingFlatIcon fontSize={size} />;
  };
  
  // Format percentage for display
  const formattedPercentage = Math.abs(percentChange).toFixed(2) + '%';
  
  const content = (
    <Box display="flex" alignItems="center">
      {showIcon && (
        <Box display="flex" alignItems="center" color={color} mr={0.5}>
          {getIcon()}
        </Box>
      )}
      <Typography 
        variant={size === 'small' ? 'body2' : 'body1'} 
        component="span" 
        color={color} 
        fontWeight="bold"
      >
        {trendType !== 'neutral' && (trendType === 'positive' ? '+' : '-')}
        {formattedPercentage}
      </Typography>
      {label && (
        <Typography 
          variant={size === 'small' ? 'caption' : 'body2'} 
          component="span" 
          color="text.secondary" 
          ml={0.5}
        >
          {label}
        </Typography>
      )}
    </Box>
  );
  
  // Wrap in tooltip if tooltipText is provided
  if (tooltipText) {
    return (
      <Tooltip title={tooltipText} arrow placement="top">
        {content}
      </Tooltip>
    );
  }
  
  return content;
};

export default TrendIndicator;
