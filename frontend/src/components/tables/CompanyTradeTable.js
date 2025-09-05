import React, { useEffect, useState } from 'react';
import {
  Box,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TableSortLabel,
  Typography,
  CircularProgress,
  Chip
} from '@mui/material';
import { visualizationService } from '../../services/visualizationService';

/**
 * Company Trade Summary Table component
 */
const CompanyTradeTable = ({ filters = {} }) => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [orderBy, setOrderBy] = useState('net_value');
  const [order, setOrder] = useState('desc');

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const result = await visualizationService.getCompanyTradeSummary(filters);
        setData(result);
        setError(null);
      } catch (err) {
        console.error('Error fetching company trade summary:', err);
        setError('Failed to load company trade data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [filters]);

  const handleRequestSort = (property) => {
    const isAsc = orderBy === property && order === 'asc';
    setOrder(isAsc ? 'desc' : 'asc');
    setOrderBy(property);
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value);
  };

  // Sort function for table data
  const sortData = (data, orderBy, order) => {
    return data.sort((a, b) => {
      // Handle numeric values
      if (typeof a[orderBy] === 'number') {
        return order === 'asc'
          ? a[orderBy] - b[orderBy]
          : b[orderBy] - a[orderBy];
      }
      
      // Handle string values
      if (order === 'asc') {
        return a[orderBy].localeCompare(b[orderBy]);
      } else {
        return b[orderBy].localeCompare(a[orderBy]);
      }
    });
  };

  const sortedData = sortData([...data], orderBy, order);

  if (loading) {
    return (
      <Box 
        display="flex" 
        justifyContent="center" 
        alignItems="center" 
        height={400}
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
        height={400}
        component={Paper}
        elevation={2}
        p={2}
      >
        <Typography color="error">{error}</Typography>
      </Box>
    );
  }

  if (!data || data.length === 0) {
    return (
      <Box 
        display="flex" 
        justifyContent="center" 
        alignItems="center" 
        height={400}
        component={Paper}
        elevation={2}
        p={2}
      >
        <Typography>No company trade data available</Typography>
      </Box>
    );
  }

  return (
    <TableContainer component={Paper} elevation={2}>
      <Table sx={{ minWidth: 650 }} aria-label="company trade summary table">
        <TableHead>
          <TableRow>
            <TableCell>
              <TableSortLabel
                active={orderBy === 'company_name'}
                direction={orderBy === 'company_name' ? order : 'asc'}
                onClick={() => handleRequestSort('company_name')}
              >
                Company
              </TableSortLabel>
            </TableCell>
            <TableCell>
              <TableSortLabel
                active={orderBy === 'ticker'}
                direction={orderBy === 'ticker' ? order : 'asc'}
                onClick={() => handleRequestSort('ticker')}
              >
                Ticker
              </TableSortLabel>
            </TableCell>
            <TableCell>
              <TableSortLabel
                active={orderBy === 'sector'}
                direction={orderBy === 'sector' ? order : 'asc'}
                onClick={() => handleRequestSort('sector')}
              >
                Sector
              </TableSortLabel>
            </TableCell>
            <TableCell align="right">
              <TableSortLabel
                active={orderBy === 'purchase_value'}
                direction={orderBy === 'purchase_value' ? order : 'asc'}
                onClick={() => handleRequestSort('purchase_value')}
              >
                Purchase Value
              </TableSortLabel>
            </TableCell>
            <TableCell align="right">
              <TableSortLabel
                active={orderBy === 'sale_value'}
                direction={orderBy === 'sale_value' ? order : 'asc'}
                onClick={() => handleRequestSort('sale_value')}
              >
                Sale Value
              </TableSortLabel>
            </TableCell>
            <TableCell align="right">
              <TableSortLabel
                active={orderBy === 'net_value'}
                direction={orderBy === 'net_value' ? order : 'asc'}
                onClick={() => handleRequestSort('net_value')}
              >
                Net Value
              </TableSortLabel>
            </TableCell>
            <TableCell align="right">
              <TableSortLabel
                active={orderBy === 'total_trades'}
                direction={orderBy === 'total_trades' ? order : 'asc'}
                onClick={() => handleRequestSort('total_trades')}
              >
                Trades
              </TableSortLabel>
            </TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {sortedData.map((row) => (
            <TableRow
              key={row.company_id}
              sx={{ '&:last-child td, &:last-child th': { border: 0 } }}
            >
              <TableCell component="th" scope="row">
                {row.company_name}
              </TableCell>
              <TableCell>{row.ticker}</TableCell>
              <TableCell>
                <Chip 
                  label={row.sector} 
                  size="small" 
                  color="primary" 
                  variant="outlined"
                />
              </TableCell>
              <TableCell align="right">{formatCurrency(row.purchase_value)}</TableCell>
              <TableCell align="right">{formatCurrency(row.sale_value)}</TableCell>
              <TableCell align="right">
                <Box
                  component="span"
                  sx={{
                    color: row.net_value > 0 ? 'success.main' : 'error.main',
                    fontWeight: 'bold'
                  }}
                >
                  {formatCurrency(row.net_value)}
                </Box>
              </TableCell>
              <TableCell align="right">
                {row.total_trades} 
                <Typography variant="caption" sx={{ ml: 1 }}>
                  ({row.purchase_count} buy, {row.sale_count} sell)
                </Typography>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
};

export default CompanyTradeTable;
