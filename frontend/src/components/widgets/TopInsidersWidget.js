import React, { useState, useEffect } from 'react';
import { 
  Card, 
  CardHeader, 
  CardContent, 
  List, 
  ListItem, 
  ListItemText, 
  ListItemAvatar, 
  Avatar, 
  Typography, 
  Chip,
  Box,
  CircularProgress,
  IconButton,
  Menu,
  MenuItem,
  Divider,
  Tooltip
} from '@mui/material';
import PersonIcon from '@mui/icons-material/Person';
import MoreVertIcon from '@mui/icons-material/MoreVert';
import FilterListIcon from '@mui/icons-material/FilterList';
import axios from 'axios';
import { API_BASE_URL } from '../../config';

/**
 * Widget displaying top insider traders with interactive features
 */
const TopInsidersWidget = ({ limit = 5 }) => {
  const [insiders, setInsiders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [anchorEl, setAnchorEl] = useState(null);
  const [filterAnchorEl, setFilterAnchorEl] = useState(null);
  const [selectedInsider, setSelectedInsider] = useState(null);
  const [filterType, setFilterType] = useState('all'); // 'all', 'purchase', 'sale'
  const [timeRange, setTimeRange] = useState('30'); // days

  useEffect(() => {
    fetchTopInsiders();
  }, [filterType, timeRange]);

  const fetchTopInsiders = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/api/v1/insiders/top`, {
        params: {
          limit,
          transaction_type: filterType !== 'all' ? filterType.toUpperCase() : undefined,
          days: timeRange
        }
      });
      setInsiders(response.data);
      setError(null);
    } catch (err) {
      console.error('Error fetching top insiders:', err);
      setError('Failed to load top insiders data');
    } finally {
      setLoading(false);
    }
  };

  const handleMenuOpen = (event, insider) => {
    setAnchorEl(event.currentTarget);
    setSelectedInsider(insider);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
    setSelectedInsider(null);
  };

  const handleFilterMenuOpen = (event) => {
    setFilterAnchorEl(event.currentTarget);
  };

  const handleFilterMenuClose = () => {
    setFilterAnchorEl(null);
  };

  const handleFilterChange = (type) => {
    setFilterType(type);
    handleFilterMenuClose();
  };

  const handleTimeRangeChange = (days) => {
    setTimeRange(days);
    handleFilterMenuClose();
  };

  const handleViewProfile = () => {
    // Navigate to insider profile page
    window.location.href = `/insiders/${selectedInsider.id}`;
    handleMenuClose();
  };

  const handleAddToWatchlist = () => {
    // Add insider to watchlist logic
    // This would call an API endpoint to add the insider to the user's watchlist
    handleMenuClose();
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value);
  };

  const getTransactionTypeColor = (type) => {
    return type === 'PURCHASE' ? 'success' : 'error';
  };

  const getTransactionTypeLabel = (type) => {
    return type === 'PURCHASE' ? 'Buy' : 'Sell';
  };

  const getInitials = (name) => {
    return name
      .split(' ')
      .map(part => part[0])
      .join('')
      .toUpperCase()
      .substring(0, 2);
  };

  if (loading) {
    return (
      <Card sx={{ height: '100%', minHeight: 300 }}>
        <CardHeader 
          title="Top Insiders" 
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
        <CardHeader title="Top Insiders" />
        <CardContent sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80%' }}>
          <Typography color="error">{error}</Typography>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card sx={{ height: '100%' }}>
      <CardHeader 
        title="Top Insiders" 
        action={
          <Box>
            <Tooltip title="Filter insiders">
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
                <Typography variant="subtitle2">Transaction Type</Typography>
              </MenuItem>
              <MenuItem 
                onClick={() => handleFilterChange('all')}
                selected={filterType === 'all'}
              >
                All Transactions
              </MenuItem>
              <MenuItem 
                onClick={() => handleFilterChange('purchase')}
                selected={filterType === 'purchase'}
              >
                Purchases Only
              </MenuItem>
              <MenuItem 
                onClick={() => handleFilterChange('sale')}
                selected={filterType === 'sale'}
              >
                Sales Only
              </MenuItem>
              <Divider />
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
            </Menu>
          </Box>
        }
      />
      <CardContent sx={{ p: 0, '&:last-child': { pb: 0 } }}>
        <List sx={{ width: '100%', p: 0 }}>
          {insiders.length > 0 ? (
            insiders.map((insider, index) => (
              <React.Fragment key={insider.id}>
                <ListItem 
                  alignItems="flex-start"
                  secondaryAction={
                    <IconButton edge="end" onClick={(e) => handleMenuOpen(e, insider)}>
                      <MoreVertIcon />
                    </IconButton>
                  }
                  sx={{ 
                    px: 2, 
                    py: 1.5,
                    '&:hover': { 
                      backgroundColor: 'action.hover' 
                    }
                  }}
                >
                  <ListItemAvatar>
                    <Avatar sx={{ bgcolor: `primary.${index % 3 === 0 ? 'light' : index % 3 === 1 ? 'main' : 'dark'}` }}>
                      {getInitials(insider.name)}
                    </Avatar>
                  </ListItemAvatar>
                  <ListItemText
                    primary={
                      <Typography variant="subtitle1" component="span">
                        {insider.name}
                      </Typography>
                    }
                    secondary={
                      <React.Fragment>
                        <Typography
                          component="span"
                          variant="body2"
                          color="text.primary"
                        >
                          {insider.title} at {insider.company_name} ({insider.company_ticker})
                        </Typography>
                        <Box sx={{ mt: 0.5, display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: 1 }}>
                          <Chip 
                            label={`${insider.transaction_count} trades`} 
                            size="small" 
                            variant="outlined"
                          />
                          <Chip 
                            label={getTransactionTypeLabel(insider.latest_transaction_type)} 
                            size="small" 
                            color={getTransactionTypeColor(insider.latest_transaction_type)}
                            variant="outlined"
                          />
                          <Typography variant="body2" fontWeight="bold">
                            {formatCurrency(insider.total_value)}
                          </Typography>
                        </Box>
                      </React.Fragment>
                    }
                  />
                </ListItem>
                {index < insiders.length - 1 && <Divider variant="inset" component="li" />}
              </React.Fragment>
            ))
          ) : (
            <ListItem>
              <ListItemText
                primary="No insider data available"
                secondary="Try changing your filters"
              />
            </ListItem>
          )}
        </List>
      </CardContent>
      
      {/* Context menu for insider actions */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleMenuClose}
      >
        <MenuItem onClick={handleViewProfile}>View Profile</MenuItem>
        <MenuItem onClick={handleAddToWatchlist}>Add to Watchlist</MenuItem>
      </Menu>
    </Card>
  );
};

export default TopInsidersWidget;
