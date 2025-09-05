import React, { memo } from 'react';
import { 
  Card, 
  CardContent, 
  Typography, 
  Box, 
  CircularProgress,
  Tooltip,
  IconButton
} from '@mui/material';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';

/**
 * A reusable statistics card widget for displaying key metrics
 * @param {Object} props - Component props
 * @param {string} props.title - Card title
 * @param {string|number} props.value - Main value to display
 * @param {string|React.ReactNode} props.subtitle - Subtitle or additional context
 * @param {React.ReactNode} props.icon - Icon to display
 * @param {string} props.color - Color theme for the icon
 * @param {boolean} props.loading - Whether the card is in loading state
 * @param {string} props.tooltipText - Optional tooltip text
 * @param {Function} props.onClick - Optional click handler
 * @param {boolean} props.compact - Whether to use compact mode for mobile
 */
const StatsCard = ({ 
  title, 
  value, 
  subtitle, 
  icon, 
  color = 'primary.main', 
  loading = false,
  tooltipText = '',
  onClick = null,
  compact = false
}) => {
  return (
    <Card 
      sx={{ 
        height: '100%', 
        cursor: onClick ? 'pointer' : 'default',
        transition: 'transform 0.2s',
        '&:hover': onClick ? { transform: 'translateY(-4px)', boxShadow: 4 } : {}
      }}
      onClick={onClick}
    >
      <CardContent sx={{ p: compact ? 1.5 : 2 }}>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start">
          <Box>
            <Box display="flex" alignItems="center">
              <Typography 
                variant={compact ? "subtitle2" : "h6"} 
                color="text.secondary" 
                gutterBottom
                sx={{ fontSize: compact ? '0.875rem' : undefined }}
              >
                {title}
              </Typography>
              {tooltipText && (
                <Tooltip title={tooltipText} arrow placement="top">
                  <IconButton size="small" sx={{ ml: 0.5, p: 0 }}>
                    <InfoOutlinedIcon fontSize="small" />
                  </IconButton>
                </Tooltip>
              )}
            </Box>
            
            {loading ? (
              <Box display="flex" alignItems="center" height={compact ? "32px" : "42px"}>
                <CircularProgress size={compact ? 20 : 24} />
              </Box>
            ) : (
              <Typography 
                variant={compact ? "h5" : "h4"} 
                component="div" 
                sx={{ 
                  fontWeight: 'bold',
                  fontSize: compact ? '1.25rem' : undefined,
                  lineHeight: compact ? 1.2 : undefined,
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  whiteSpace: 'nowrap'
                }}
              >
                {value}
              </Typography>
            )}
            
            {subtitle && (
              <Typography 
                variant="body2" 
                color="text.secondary" 
                sx={{ 
                  mt: compact ? 0.5 : 1,
                  fontSize: compact ? '0.75rem' : undefined,
                  display: '-webkit-box',
                  WebkitLineClamp: 1,
                  WebkitBoxOrient: 'vertical',
                  overflow: 'hidden'
                }}
              >
                {subtitle}
              </Typography>
            )}
          </Box>
          
          {icon && (
            <Box 
              sx={{ 
                backgroundColor: `${color}20`, 
                borderRadius: '50%', 
                p: compact ? 0.75 : 1,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}
            >
              {React.cloneElement(icon, { 
                sx: { 
                  color: color, 
                  fontSize: compact ? 20 : 28 
                } 
              })}
            </Box>
          )}
        </Box>
      </CardContent>
    </Card>
  );
};

// Custom prop comparison function to prevent unnecessary re-renders
const areEqual = (prevProps, nextProps) => {
  return (
    prevProps.title === nextProps.title &&
    prevProps.value === nextProps.value &&
    prevProps.subtitle === nextProps.subtitle &&
    prevProps.loading === nextProps.loading &&
    prevProps.compact === nextProps.compact
    // We don't compare icon and color as they rarely change and comparing React elements is complex
  );
};

// Export memoized version of the component
export default memo(StatsCard, areEqual);
