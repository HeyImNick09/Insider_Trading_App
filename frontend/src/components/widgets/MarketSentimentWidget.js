import React, { useState, useEffect } from 'react';
import { 
  Card, 
  CardHeader, 
  CardContent, 
  Typography, 
  Box,
  CircularProgress,
  LinearProgress,
  Tooltip,
  IconButton,
  Menu,
  MenuItem,
  Divider
} from '@mui/material';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import FilterListIcon from '@mui/icons-material/FilterList';
import TrendIndicator from './TrendIndicator';
import axios from 'axios';
import { API_BASE_URL } from '../../config';

/**
 * Widget displaying market sentiment based on insider trading patterns
 */
const MarketSentimentWidget = () => {
  const [sentiment, setSentiment] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filterAnchorEl, setFilterAnchorEl] = useState(null);
  const [timeRange, setTimeRange] = useState('30'); // days
  const [sector, setSector] = useState('all');
  const [sectors, setSectors] = useState([]);

  useEffect(() => {
    fetchSentimentData();
    fetchSectors();
  }, [timeRange, sector]);

  const fetchSentimentData = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/api/v1/analytics/market-sentiment`, {
        params: {
          days: timeRange,
          sector: sector !== 'all' ? sector : undefined
        }
      });
      setSentiment(response.data);
      setError(null);
    } catch (err) {
      console.error('Error fetching market sentiment:', err);
      setError('Failed to load market sentiment data');
    } finally {
      setLoading(false);
    }
  };

  const fetchSectors = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/v1/companies/sectors`);
      setSectors(response.data);
    } catch (err) {
      console.error('Error fetching sectors:', err);
    }
  };

  const handleFilterMenuOpen = (event) => {
    setFilterAnchorEl(event.currentTarget);
  };

  const handleFilterMenuClose = () => {
    setFilterAnchorEl(null);
  };

  const handleTimeRangeChange = (days) => {
    setTimeRange(days);
    handleFilterMenuClose();
  };

  const handleSectorChange = (selectedSector) => {
    setSector(selectedSector);
    handleFilterMenuClose();
  };

  const getSentimentLabel = (score) => {
    if (score >= 80) return 'Very Bullish';
    if (score >= 60) return 'Bullish';
    if (score >= 40) return 'Neutral';
    if (score >= 20) return 'Bearish';
    return 'Very Bearish';
  };

  const getSentimentColor = (score) => {
    if (score >= 80) return '#2e7d32'; // dark green
    if (score >= 60) return '#4caf50'; // green
    if (score >= 40) return '#ff9800'; // orange
    if (score >= 20) return '#f44336'; // red
    return '#b71c1c'; // dark red
  };

  if (loading) {
    return (
      <Card sx={{ height: '100%', minHeight: 300 }}>
        <CardHeader 
          title="Insider Market Sentiment" 
          action={
            <IconButton aria-label="filter" onClick={handleFilterMenuOpen}>
              <FilterListIcon />
            </IconButton>
          }
        />
        <CardContent sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80%' }}>
          <CircularProgress />
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card sx={{ height: '100%', minHeight: 300 }}>
        <CardHeader title="Insider Market Sentiment" />
        <CardContent sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80%' }}>
          <Typography color="error">{error}</Typography>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card sx={{ height: '100%' }}>
      <CardHeader 
        title="Insider Market Sentiment" 
        action={
          <Box>
            <Tooltip title="Filter sentiment data">
              <IconButton aria-label="filter" onClick={handleFilterMenuOpen}>
                <FilterListIcon />
              </IconButton>
            </Tooltip>
            <Menu
              anchorEl={filterAnchorEl}
              open={Boolean(filterAnchorEl)}
              onClose={handleFilterMenuClose}
            >
              <MenuItem disabled>
                <Typography variant="subtitle2">Time Range</Typography>
              </MenuItem>
              <MenuItem 
                onClick={() => handleTimeRangeChange('7')}
                selected={timeRange === '7'}
              >
                Last 7 Days
              </MenuItem>
              <MenuItem 
                onClick={() => handleTimeRangeChange('30')}
                selected={timeRange === '30'}
              >
                Last 30 Days
              </MenuItem>
              <MenuItem 
                onClick={() => handleTimeRangeChange('90')}
                selected={timeRange === '90'}
              >
                Last 90 Days
              </MenuItem>
              <Divider />
              <MenuItem disabled>
                <Typography variant="subtitle2">Sector</Typography>
              </MenuItem>
              <MenuItem 
                onClick={() => handleSectorChange('all')}
                selected={sector === 'all'}
              >
                All Sectors
              </MenuItem>
              {sectors.map((sectorItem) => (
                <MenuItem 
                  key={sectorItem}
                  onClick={() => handleSectorChange(sectorItem)}
                  selected={sector === sectorItem}
                >
                  {sectorItem}
                </MenuItem>
              ))}
            </Menu>
          </Box>
        }
      />
      <CardContent>
        {sentiment && (
          <>
            <Box sx={{ mb: 3, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <Box>
                <Typography variant="h4" fontWeight="bold" color={getSentimentColor(sentiment.score)}>
                  {getSentimentLabel(sentiment.score)}
                </Typography>
                <Box display="flex" alignItems="center" mt={0.5}>
                  <TrendIndicator 
                    value={sentiment.score}
                    previousValue={sentiment.previous_score}
                    tooltipText={`Previous period: ${getSentimentLabel(sentiment.previous_score)}`}
                  />
                  <Tooltip title="Sentiment score is calculated based on the ratio of insider purchases to sales, weighted by transaction value and insider position importance.">
                    <IconButton size="small" sx={{ ml: 1 }}>
                      <InfoOutlinedIcon fontSize="small" />
                    </IconButton>
                  </Tooltip>
                </Box>
              </Box>
              <Box sx={{ position: 'relative', width: 80, height: 80 }}>
                <CircularProgress 
                  variant="determinate" 
                  value={sentiment.score} 
                  size={80}
                  thickness={5}
                  sx={{ 
                    color: getSentimentColor(sentiment.score),
                    position: 'absolute',
                    top: 0,
                    left: 0
                  }}
                />
                <Box
                  sx={{
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    bottom: 0,
                    right: 0,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  <Typography variant="h5" component="div" fontWeight="bold">
                    {sentiment.score}
                  </Typography>
                </Box>
              </Box>
            </Box>

            <Box sx={{ mb: 2 }}>
              <Box display="flex" justifyContent="space-between" alignItems="center" mb={0.5}>
                <Typography variant="body2">Buy vs Sell Ratio</Typography>
                <Typography variant="body2" fontWeight="bold">
                  {sentiment.buy_sell_ratio.toFixed(2)}
                </Typography>
              </Box>
              <LinearProgress 
                variant="determinate" 
                value={(sentiment.buy_sell_ratio / 3) * 100} // Normalize to 0-100 scale (assuming 3:1 is max)
                sx={{ 
                  height: 8, 
                  borderRadius: 4,
                  backgroundColor: '#f5f5f5',
                  '& .MuiLinearProgress-bar': {
                    backgroundColor: getSentimentColor(sentiment.score),
                  }
                }}
              />
            </Box>

            <Box sx={{ mb: 2 }}>
              <Typography variant="body2" gutterBottom>Key Statistics</Typography>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography variant="body2" color="text.secondary">Total Transactions</Typography>
                <Typography variant="body2" fontWeight="bold">{sentiment.total_transactions}</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography variant="body2" color="text.secondary">Purchase Value</Typography>
                <Typography variant="body2" fontWeight="bold">
                  {new Intl.NumberFormat('en-US', {
                    style: 'currency',
                    currency: 'USD',
                    notation: 'compact',
                    compactDisplay: 'short',
                    maximumFractionDigits: 1
                  }).format(sentiment.purchase_value)}
                </Typography>
              </Box>
              <Box display="flex" justifyContent="space-between" mb={1}>
                <Typography variant="body2" color="text.secondary">Sale Value</Typography>
                <Typography variant="body2" fontWeight="bold">
                  {new Intl.NumberFormat('en-US', {
                    style: 'currency',
                    currency: 'USD',
                    notation: 'compact',
                    compactDisplay: 'short',
                    maximumFractionDigits: 1
                  }).format(sentiment.sale_value)}
                </Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography variant="body2" color="text.secondary">Net Value</Typography>
                <Typography 
                  variant="body2" 
                  fontWeight="bold"
                  color={sentiment.net_value >= 0 ? 'success.main' : 'error.main'}
                >
                  {new Intl.NumberFormat('en-US', {
                    style: 'currency',
                    currency: 'USD',
                    notation: 'compact',
                    compactDisplay: 'short',
                    maximumFractionDigits: 1,
                    signDisplay: 'always'
                  }).format(sentiment.net_value)}
                </Typography>
              </Box>
            </Box>

            <Box>
              <Typography variant="body2" gutterBottom>Top Bullish Sectors</Typography>
              {sentiment.top_bullish_sectors.map((sectorData, index) => (
                <Box key={index} display="flex" justifyContent="space-between" mb={0.5}>
                  <Typography variant="body2" color="text.secondary">{sectorData.sector}</Typography>
                  <Typography variant="body2" fontWeight="bold" color="success.main">
                    +{sectorData.score}%
                  </Typography>
                </Box>
              ))}
            </Box>
          </>
        )}
      </CardContent>
    </Card>
  );
};

export default MarketSentimentWidget;
