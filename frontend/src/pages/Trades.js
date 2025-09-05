import React, { useState, useEffect, useCallback, useMemo } from 'react';
import useDebounceSearch from '../hooks/useDebounceSearch';
import { useTheme } from '@mui/material/styles';
import useMediaQuery from '@mui/material/useMediaQuery';
import TradesSkeleton from '../components/skeletons/TradesSkeleton';
import {
  Box,
  Typography,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TablePagination,
  TableSortLabel,
  Chip,
  CircularProgress,
  Alert,
  TextField,
  InputAdornment,
  Grid,
  Card,
  CardContent,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Button,
  Container,
  Stack,
  IconButton,
  Tooltip,
  Collapse,
} from '@mui/material';
import {
  Search as SearchIcon,
  FilterList as FilterListIcon,
  AttachMoney as AttachMoneyIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  ExpandMore as ExpandMoreIcon,
  ExpandLess as ExpandLessIcon,
} from '@mui/icons-material';
import DataExportButton from '../components/common/DataExportButton';
import { useSnackbar } from 'notistack';
import { format } from 'date-fns';
import axios from 'axios';

const Trades = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));
  const isTablet = useMediaQuery(theme.breakpoints.down('md'));
  
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(isMobile ? 5 : 10);
  const [orderBy, setOrderBy] = useState('transaction_date');
  const [order, setOrder] = useState('desc');
  const [filtersExpanded, setFiltersExpanded] = useState(!isMobile);
  const [filters, setFilters] = useState({
    transactionType: '',
    minValue: '',
    sector: '',
    startDate: '',
    endDate: '',
  });
  const [sectors, setSectors] = useState([]);
  const { enqueueSnackbar } = useSnackbar();

  // Use debounced search hook for trades data
  const { 
    data: tradesData, 
    loading, 
    error, 
    searchQuery,
    setSearchQuery,
    updateParams,
    clearParams,
    refetch: refetchTrades 
  } = useDebounceSearch('/api/v1/trades', {
    initialParams: {
      page,
      limit: rowsPerPage,
      sort: orderBy,
      order: order,
      ...filters
    },
    debounceTime: 400, // 400ms debounce for search input
    // Short cache duration since this data changes frequently
    cacheDuration: 30 * 1000, // 30 seconds
    transformResponse: (data) => ({
      trades: data?.trades || [],
      totalCount: data?.totalCount || 0
    })
  });
  
  // Extract trades and totalCount from the API response
  const trades = tradesData?.trades || [];
  const totalCount = tradesData?.totalCount || 0;
  
  // Update params when pagination, sorting or filters change
  useEffect(() => {
    updateParams({
      page,
      limit: rowsPerPage,
      sort: orderBy,
      order: order,
      ...filters
    });
  }, [page, rowsPerPage, orderBy, order, filters, updateParams]);

  useEffect(() => {
    const fetchSectors = async () => {
      try {
        const response = await axios.get('/api/v1/analytics/sectors');
        setSectors(response.data.sectors || []);
      } catch (err) {
        console.error('Error fetching sectors:', err);
      }
    };

    fetchSectors();
  }, []);

  const handleChangePage = useCallback((event, newPage) => {
    setPage(newPage);
  }, []);

  const handleChangeRowsPerPage = useCallback((event) => {
    setRowsPerPage(parseInt(event.target.value, 10));
    setPage(0);
  }, []);

  const handleRequestSort = useCallback((property) => {
    setOrder((prevOrder) => {
      const isAsc = orderBy === property && prevOrder === 'asc';
      return isAsc ? 'desc' : 'asc';
    });
    setOrderBy(property);
  }, [orderBy]);

  const handleFilterChange = useCallback((event) => {
    const { name, value } = event.target;
    setFilters(prevFilters => ({
      ...prevFilters,
      [name]: value,
    }));
    setPage(0); // Reset to first page when filters change
  }, []);

  const handleSearchChange = useCallback((event) => {
    setSearchQuery(event.target.value);
    setPage(0);
  }, [setSearchQuery]);

  const handleClearFilters = useCallback(() => {
    setFilters({
      transactionType: '',
      minValue: '',
      sector: '',
      startDate: '',
      endDate: '',
    });
    setSearchQuery('');
    clearParams(['page', 'limit', 'sort', 'order']);
    setPage(0);
  }, [setSearchQuery, clearParams]);

  const formatCurrency = useCallback((value) => {
    if (!value) return '$0';
    if (value >= 1000000) {
      return `$${(value / 1000000).toFixed(2)}M`;
    } else if (value >= 1000) {
      return `$${(value / 1000).toFixed(2)}K`;
    }
    return `$${value.toFixed(2)}`;
  }, []);

  const exportData = useMemo(() => {
    return trades.map(trade => ({
      Date: trade.transaction_date,
      Insider: trade.insider_name,
      Title: trade.insider_title,
      Company: trade.company_name,
      Ticker: trade.ticker,
      Type: trade.transaction_type,
      Shares: trade.shares_traded,
      Price: trade.share_price,
      Value: trade.total_value,
      FilingDate: trade.filing_date,
      Sector: trade.sector
    }));
  }, [trades]);

  const handleExportComplete = useCallback((format) => {
    enqueueSnackbar(`Successfully exported trades as ${format.toUpperCase()}`, { variant: 'success' });
    // Refresh data after export to ensure we have the latest
    refetchTrades();
  }, [enqueueSnackbar, refetchTrades]);

  const handleExportError = useCallback((error) => {
    enqueueSnackbar(`Export failed: ${error}`, { variant: 'error' });
  }, [enqueueSnackbar]);

  return (
    <Container maxWidth="xl" sx={{ mt: 2, mb: 4, px: isMobile ? 1 : 3 }}>
      <Box 
        sx={{
          display: 'flex', 
          flexDirection: isMobile ? 'column' : 'row',
          justifyContent: 'space-between', 
          alignItems: isMobile ? 'flex-start' : 'center',
          mb: 2,
          gap: 2
        }}
      >
        <Typography variant="h4" component="h1" sx={{ fontSize: isMobile ? '1.5rem' : '2.125rem' }}>
          Insider Trades
        </Typography>
        
        <DataExportButton
          data={exportData}
          filename="insider-trades"
          title="Insider Trading Data"
          options={{
            dateFields: ['Date', 'FilingDate'],
            currencyFields: ['Price', 'Value']
          }}
          onExportComplete={handleExportComplete}
          onExportError={handleExportError}
          size={isMobile ? 'small' : 'medium'}
        />
      </Box>
      
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}
      
      {/* Filters */}
      <Card sx={{ mb: 3 }}>
        <CardContent sx={{ p: isMobile ? 1.5 : 2 }}>
          <Box 
            sx={{ 
              display: 'flex', 
              justifyContent: 'space-between', 
              alignItems: 'center', 
              mb: 2,
              cursor: 'pointer'
            }}
            onClick={() => setFiltersExpanded(!filtersExpanded)}
          >
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <FilterListIcon sx={{ mr: 1 }} />
              <Typography variant="h6" sx={{ fontSize: isMobile ? '1rem' : '1.25rem' }}>
                Filters
              </Typography>
            </Box>
            <IconButton size="small">
              {filtersExpanded ? <ExpandLessIcon /> : <ExpandMoreIcon />}
            </IconButton>
          </Box>
          
          <Collapse in={filtersExpanded}>
          <Grid container spacing={isMobile ? 1.5 : 2}>
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                label="Search"
                name="search"
                value={filters.search}
                onChange={handleSearchChange}
                placeholder={isMobile ? "Search..." : "Search by insider name, company, ticker..."}
                size={isMobile ? "small" : "medium"}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <SearchIcon fontSize={isMobile ? "small" : "medium"} />
                    </InputAdornment>
                  ),
                }}
              />
            </Grid>
            
            <Grid item xs={6} sm={6} md={2}>
              <FormControl fullWidth size={isMobile ? "small" : "medium"}>
                <InputLabel>Transaction Type</InputLabel>
                <Select
                  name="transactionType"
                  value={filters.transactionType}
                  label="Transaction Type"
                  onChange={handleFilterChange}
                >
                  <MenuItem value="">All</MenuItem>
                  <MenuItem value="BUY">Buy</MenuItem>
                  <MenuItem value="SELL">Sell</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            
            <Grid item xs={6} sm={6} md={2}>
              <TextField
                fullWidth
                label="Min Value ($)"
                name="minValue"
                type="number"
                value={filters.minValue}
                onChange={handleFilterChange}
                placeholder={isMobile ? "Min $" : "e.g. 1000000"}
                size={isMobile ? "small" : "medium"}
              />
            </Grid>
            
            <Grid item xs={6} sm={6} md={2}>
              <FormControl fullWidth size={isMobile ? "small" : "medium"}>
                <InputLabel>Sector</InputLabel>
                <Select
                  name="sector"
                  value={filters.sector}
                  label="Sector"
                  onChange={handleFilterChange}
                >
                  <MenuItem value="">All Sectors</MenuItem>
                  {sectors.map((sector) => (
                    <MenuItem key={sector} value={sector}>
                      {sector}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            
            <Grid item xs={6} sm={6} md={2}>
              <Button
                fullWidth
                variant="outlined"
                onClick={handleClearFilters}
                startIcon={<FilterListIcon />}
                size={isMobile ? "small" : "medium"}
              >
                Clear Filters
              </Button>
            </Grid>
            
            <Grid item xs={12} sm={6} md={6}>
              <TextField
                fullWidth
                label="Start Date"
                name="startDate"
                type="date"
                value={filters.startDate}
                onChange={handleFilterChange}
                InputLabelProps={{ shrink: true }}
                size={isMobile ? "small" : "medium"}
              />
            </Grid>
            
            <Grid item xs={12} sm={6} md={6}>
              <TextField
                fullWidth
                label="End Date"
                name="endDate"
                type="date"
                value={filters.endDate}
                onChange={handleFilterChange}
                InputLabelProps={{ shrink: true }}
                size={isMobile ? "small" : "medium"}
              />
            </Grid>
          </Grid>
          </Collapse>
        </CardContent>
      </Card>
      
      {/* Trades Table */}
      <TableContainer component={Paper}>
        {loading ? (
          <TradesSkeleton />
        ) : trades.length === 0 ? (
          <Box sx={{ p: isMobile ? 2 : 3, textAlign: 'center' }}>
            <Typography color="text.secondary" variant={isMobile ? "body2" : "body1"}>No trades found matching your criteria</Typography>
          </Box>
        ) : (
          <Table 
            sx={{ 
              minWidth: isMobile ? 300 : 650,
              '& .MuiTableCell-root': {
                px: isMobile ? 1 : 2,
                py: isMobile ? 1 : 1.5,
                fontSize: isMobile ? '0.75rem' : '0.875rem'
              }
            }} 
            aria-label="insider trades table"
            size={isMobile ? "small" : "medium"}
          >
            <TableHead>
              <TableRow>
                <TableCell>
                  <TableSortLabel
                    active={orderBy === 'transaction_date'}
                    direction={orderBy === 'transaction_date' ? order : 'asc'}
                    onClick={() => handleRequestSort('transaction_date')}
                  >
                    Date
                  </TableSortLabel>
                </TableCell>
                {!isMobile && <TableCell>Insider</TableCell>}
                <TableCell>Company</TableCell>
                <TableCell>
                  <TableSortLabel
                    active={orderBy === 'transaction_type'}
                    direction={orderBy === 'transaction_type' ? order : 'asc'}
                    onClick={() => handleRequestSort('transaction_type')}
                  >
                    Type
                  </TableSortLabel>
                </TableCell>
                {!isMobile && (
                  <TableCell align="right">
                    <TableSortLabel
                      active={orderBy === 'shares_traded'}
                      direction={orderBy === 'shares_traded' ? order : 'asc'}
                      onClick={() => handleRequestSort('shares_traded')}
                    >
                      Shares
                    </TableSortLabel>
                  </TableCell>
                )}
                {!isMobile && <TableCell align="right">Price</TableCell>}
                <TableCell align="right">
                  <TableSortLabel
                    active={orderBy === 'total_value'}
                    direction={orderBy === 'total_value' ? order : 'asc'}
                    onClick={() => handleRequestSort('total_value')}
                  >
                    Value
                  </TableSortLabel>
                </TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {trades.map((trade) => (
                <TableRow
                  key={trade.id}
                  sx={{ 
                    '&:last-child td, &:last-child th': { border: 0 },
                    '&:hover': { backgroundColor: 'action.hover' }
                  }}
                  onClick={isMobile ? () => {
                    // On mobile, clicking a row could show a detail view
                    // For now, we'll just show a tooltip with more info
                  } : undefined}
                >
                  <TableCell component="th" scope="row">
                    {format(new Date(trade.transaction_date), isMobile ? 'MM/dd/yy' : 'MMM d, yyyy')}
                  </TableCell>
                  {!isMobile && <TableCell>{trade.insider_name}</TableCell>}
                  <TableCell>
                    <Box>
                      {isMobile ? trade.ticker : trade.company_name}
                      {!isMobile && (
                        <Typography variant="body2" color="text.secondary">
                          {trade.ticker}
                        </Typography>
                      )}
                      {isMobile && (
                        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', fontSize: '0.7rem' }}>
                          {trade.company_name.length > 20 ? `${trade.company_name.substring(0, 20)}...` : trade.company_name}
                        </Typography>
                      )}
                    </Box>
                  </TableCell>
                  <TableCell>
                    <Chip
                      icon={isMobile ? undefined : (trade.transaction_type === 'BUY' ? <TrendingUpIcon /> : <TrendingDownIcon />)}
                      label={trade.transaction_type}
                      color={trade.transaction_type === 'BUY' ? 'success' : 'error'}
                      size="small"
                      sx={isMobile ? { 
                        height: 20, 
                        '& .MuiChip-label': { 
                          px: 0.75, 
                          fontSize: '0.625rem' 
                        } 
                      } : undefined}
                    />
                  </TableCell>
                  {!isMobile && <TableCell align="right">{trade.shares_traded.toLocaleString()}</TableCell>}
                  {!isMobile && <TableCell align="right">{formatCurrency(trade.share_price)}</TableCell>}
                  <TableCell align="right">
                    <Box sx={{ fontWeight: 'bold', fontSize: isMobile ? '0.75rem' : 'inherit' }}>
                      {formatCurrency(trade.total_value)}
                    </Box>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
        <TablePagination
          rowsPerPageOptions={isMobile ? [5, 10] : [5, 10, 25, 50]}
          component="div"
          count={totalCount} // Use the total count from API
          rowsPerPage={rowsPerPage}
          page={page}
          onPageChange={handleChangePage}
          onRowsPerPageChange={handleChangeRowsPerPage}
          labelRowsPerPage={isMobile ? "Rows:" : "Rows per page:"}
          labelDisplayedRows={({ from, to, count }) => isMobile ? `${from}-${to} of ${count}` : `${from}-${to} of ${count}`}
          sx={{
            '.MuiTablePagination-selectLabel': {
              fontSize: isMobile ? '0.75rem' : 'inherit',
            },
            '.MuiTablePagination-displayedRows': {
              fontSize: isMobile ? '0.75rem' : 'inherit',
            },
            '.MuiTablePagination-select': {
              fontSize: isMobile ? '0.75rem' : 'inherit',
            }
          }}
        />
      </TableContainer>
    </Container>
  );
};

export default Trades;
