import React, { useState, useEffect, useMemo } from 'react';
import { 
  Card, 
  CardHeader, 
  CardContent, 
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography, 
  Box,
  CircularProgress,
  IconButton,
  Chip,
  Tooltip,
  Menu,
  MenuItem,
  Divider,
  Button
} from '@mui/material';
import FilterListIcon from '@mui/icons-material/FilterList';
import MoreHorizIcon from '@mui/icons-material/MoreHoriz';
import ArrowUpwardIcon from '@mui/icons-material/ArrowUpward';
import ArrowDownwardIcon from '@mui/icons-material/ArrowDownward';
import { format } from 'date-fns';
import axios from 'axios';
import { API_BASE_URL } from '../../config';
import DataExportButton from '../common/DataExportButton';
import { useSnackbar } from 'notistack';

/**
 * Widget displaying recent insider trades with interactive features
 */
const RecentTradesWidget = ({ limit = 5 }) => {
  const [trades, setTrades] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filterAnchorEl, setFilterAnchorEl] = useState(null);
  const [timeRange, setTimeRange] = useState('30'); // days
  const [transactionType, setTransactionType] = useState('all');
  const [sortField, setSortField] = useState('transaction_date');
  const [sortDirection, setSortDirection] = useState('desc');
  const { enqueueSnackbar } = useSnackbar();

  useEffect(() => {
    fetchRecentTrades();
  }, [timeRange, transactionType, sortField, sortDirection]);

  const fetchRecentTrades = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/api/v1/trades/recent`, {
        params: {
          limit,
          days: timeRange,
          transaction_type: transactionType !== 'all' ? transactionType.toUpperCase() : undefined,
          sort_by: sortField,
          sort_direction: sortDirection
        }
      });
      setTrades(response.data);
      setError(null);
    } catch (err) {
      console.error('Error fetching recent trades:', err);
      setError('Failed to load recent trades data');
    } finally {
      setLoading(false);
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

  const handleTransactionTypeChange = (type) => {
    setTransactionType(type);
    handleFilterMenuClose();
  };

  const handleSortChange = (field) => {
    if (sortField === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDirection('desc');
    }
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
  
  // Format trades data for export
  const exportData = useMemo(() => {
    return trades.map(trade => ({
      Date: trade.transaction_date,
      Company: trade.company_name,
      Ticker: trade.company_ticker,
      Insider: trade.insider_name,
      Title: trade.insider_title,
      Type: getTransactionTypeLabel(trade.transaction_type),
      Shares: trade.shares,
      Price: trade.price_per_share,
      Value: trade.total_value
    }));
  }, [trades]);
  
  const handleExportComplete = (format) => {
    enqueueSnackbar(`Successfully exported ${trades.length} trades as ${format.toUpperCase()}`, { variant: 'success' });
  };
  
  const handleExportError = (error) => {
    enqueueSnackbar(`Export failed: ${error}`, { variant: 'error' });
  };

  const getSortIcon = (field) => {
    if (sortField !== field) return null;
    return sortDirection === 'asc' ? <ArrowUpwardIcon fontSize="small" /> : <ArrowDownwardIcon fontSize="small" />;
  };

  if (loading) {
    return (
      <Card sx={{ height: '100%', minHeight: 300 }}>
        <CardHeader 
          title="Recent Insider Trades" 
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
        <CardHeader title="Recent Insider Trades" />
        <CardContent sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '80%' }}>
          <Typography color="error">{error}</Typography>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card sx={{ height: '100%' }}>
      <CardHeader 
        title="Recent Insider Trades" 
        action={
          <Box display="flex" alignItems="center">
            <DataExportButton
              data={exportData}
              filename="recent-insider-trades"
              title="Recent Insider Trades"
              options={{
                dateFields: ['Date'],
                currencyFields: ['Price', 'Value']
              }}
              onExportComplete={handleExportComplete}
              onExportError={handleExportError}
              iconOnly={true}
              disabled={trades.length === 0}
              sx={{ mr: 1 }}
            />
            <Tooltip title="Filter trades">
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
                onClick={() => handleTransactionTypeChange('all')}
                selected={transactionType === 'all'}
              >
                All Transactions
              </MenuItem>
              <MenuItem 
                onClick={() => handleTransactionTypeChange('purchase')}
                selected={transactionType === 'purchase'}
              >
                Purchases Only
              </MenuItem>
              <MenuItem 
                onClick={() => handleTransactionTypeChange('sale')}
                selected={transactionType === 'sale'}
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
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell 
                  onClick={() => handleSortChange('transaction_date')}
                  sx={{ cursor: 'pointer', whiteSpace: 'nowrap' }}
                >
                  <Box display="flex" alignItems="center">
                    Date {getSortIcon('transaction_date')}
                  </Box>
                </TableCell>
                <TableCell 
                  onClick={() => handleSortChange('company_name')}
                  sx={{ cursor: 'pointer' }}
                >
                  <Box display="flex" alignItems="center">
                    Company {getSortIcon('company_name')}
                  </Box>
                </TableCell>
                <TableCell 
                  onClick={() => handleSortChange('insider_name')}
                  sx={{ cursor: 'pointer' }}
                >
                  <Box display="flex" alignItems="center">
                    Insider {getSortIcon('insider_name')}
                  </Box>
                </TableCell>
                <TableCell 
                  onClick={() => handleSortChange('transaction_type')}
                  sx={{ cursor: 'pointer' }}
                >
                  <Box display="flex" alignItems="center">
                    Type {getSortIcon('transaction_type')}
                  </Box>
                </TableCell>
                <TableCell 
                  onClick={() => handleSortChange('shares')}
                  sx={{ cursor: 'pointer', textAlign: 'right' }}
                >
                  <Box display="flex" alignItems="center" justifyContent="flex-end">
                    Shares {getSortIcon('shares')}
                  </Box>
                </TableCell>
                <TableCell 
                  onClick={() => handleSortChange('price_per_share')}
                  sx={{ cursor: 'pointer', textAlign: 'right' }}
                >
                  <Box display="flex" alignItems="center" justifyContent="flex-end">
                    Price {getSortIcon('price_per_share')}
                  </Box>
                </TableCell>
                <TableCell 
                  onClick={() => handleSortChange('total_value')}
                  sx={{ cursor: 'pointer', textAlign: 'right' }}
                >
                  <Box display="flex" alignItems="center" justifyContent="flex-end">
                    Value {getSortIcon('total_value')}
                  </Box>
                </TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {trades.length > 0 ? (
                trades.map((trade) => (
                  <TableRow 
                    key={trade.id}
                    hover
                    onClick={() => window.location.href = `/trades/${trade.id}`}
                    sx={{ 
                      cursor: 'pointer',
                      '&:last-child td, &:last-child th': { border: 0 }
                    }}
                  >
                    <TableCell sx={{ whiteSpace: 'nowrap' }}>
                      {format(new Date(trade.transaction_date), 'MMM d, yyyy')}
                    </TableCell>
                    <TableCell>
                      <Tooltip title={trade.company_name}>
                        <Typography variant="body2" noWrap sx={{ maxWidth: 120 }}>
                          {trade.company_ticker}
                        </Typography>
                      </Tooltip>
                    </TableCell>
                    <TableCell>
                      <Tooltip title={`${trade.insider_name} (${trade.insider_title})`}>
                        <Typography variant="body2" noWrap sx={{ maxWidth: 120 }}>
                          {trade.insider_name}
                        </Typography>
                      </Tooltip>
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={getTransactionTypeLabel(trade.transaction_type)} 
                        size="small" 
                        color={getTransactionTypeColor(trade.transaction_type)}
                        variant="outlined"
                      />
                    </TableCell>
                    <TableCell align="right">
                      {new Intl.NumberFormat().format(trade.shares)}
                    </TableCell>
                    <TableCell align="right">
                      {new Intl.NumberFormat('en-US', {
                        style: 'currency',
                        currency: 'USD',
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                      }).format(trade.price_per_share)}
                    </TableCell>
                    <TableCell align="right">
                      {formatCurrency(trade.total_value)}
                    </TableCell>
                  </TableRow>
                ))
              ) : (
                <TableRow>
                  <TableCell colSpan={7} align="center">
                    <Typography variant="body2">No trades found</Typography>
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
        {trades.length > 0 && (
          <Box sx={{ p: 2, textAlign: 'center' }}>
            <Button 
              variant="text" 
              endIcon={<MoreHorizIcon />}
              onClick={() => window.location.href = '/trades'}
            >
              View All Trades
            </Button>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

export default RecentTradesWidget;
