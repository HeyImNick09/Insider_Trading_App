import React, { useState } from 'react';
import { 
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow, 
  TablePagination, TableSortLabel, Paper, Chip, Typography, Box,
  CircularProgress, Link, IconButton, Tooltip
} from '@mui/material';
import { visuallyHidden } from '@mui/utils';
import { useTheme } from '@mui/material/styles';
import VisibilityIcon from '@mui/icons-material/Visibility';
import NotificationsIcon from '@mui/icons-material/Notifications';
import { Link as RouterLink } from 'react-router-dom';

// Helpers for formatting
import { formatCurrency, formatDate } from '../../utils/formatters';

// Severity color mapping
const severityColors = {
  critical: 'error',
  high: 'warning',
  medium: 'info',
  low: 'success'
};

// Anomaly type icon mapping
const anomalyTypeIcons = {
  volume: '📊',
  timing: '⏱️',
  cluster: '🔗',
  pattern: '📈'
};

// Table head cells configuration
const headCells = [
  { id: 'company_name', numeric: false, label: 'Company' },
  { id: 'insider_name', numeric: false, label: 'Insider' },
  { id: 'transaction_date', numeric: false, label: 'Date' },
  { id: 'transaction_type', numeric: false, label: 'Type' },
  { id: 'shares_traded', numeric: true, label: 'Shares' },
  { id: 'total_value', numeric: true, label: 'Value' },
  { id: 'anomaly_type', numeric: false, label: 'Anomaly Type' },
  { id: 'anomaly_score.score', numeric: true, label: 'Score' },
  { id: 'anomaly_score.severity', numeric: false, label: 'Severity' },
  { id: 'actions', numeric: false, label: 'Actions' }
];

// Helper function to get nested property value
const getNestedProperty = (obj, path) => {
  return path.split('.').reduce((prev, curr) => 
    prev && prev[curr] !== undefined ? prev[curr] : null
  , obj);
};

const AnomalyTable = ({ anomalies, loading }) => {
  const theme = useTheme();
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  const [order, setOrder] = useState('desc');
  const [orderBy, setOrderBy] = useState('anomaly_score.score');

  // Handle sort request
  const handleRequestSort = (property) => {
    const isAsc = orderBy === property && order === 'asc';
    setOrder(isAsc ? 'desc' : 'asc');
    setOrderBy(property);
  };

  // Handle page change
  const handleChangePage = (event, newPage) => {
    setPage(newPage);
  };

  // Handle rows per page change
  const handleChangeRowsPerPage = (event) => {
    setRowsPerPage(parseInt(event.target.value, 10));
    setPage(0);
  };

  // Sort function
  const descendingComparator = (a, b, orderBy) => {
    const aValue = getNestedProperty(a, orderBy);
    const bValue = getNestedProperty(b, orderBy);
    
    if (bValue < aValue) {
      return -1;
    }
    if (bValue > aValue) {
      return 1;
    }
    return 0;
  };

  const getComparator = (order, orderBy) => {
    return order === 'desc'
      ? (a, b) => descendingComparator(a, b, orderBy)
      : (a, b) => -descendingComparator(a, b, orderBy);
  };

  // Stable sort
  const stableSort = (array, comparator) => {
    const stabilizedThis = array.map((el, index) => [el, index]);
    stabilizedThis.sort((a, b) => {
      const order = comparator(a[0], b[0]);
      if (order !== 0) return order;
      return a[1] - b[1];
    });
    return stabilizedThis.map((el) => el[0]);
  };

  // Empty rows
  const emptyRows = page > 0 
    ? Math.max(0, (1 + page) * rowsPerPage - (anomalies?.length || 0)) 
    : 0;

  // Render loading state
  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
        <CircularProgress />
      </Box>
    );
  }

  // Render empty state
  if (!anomalies || anomalies.length === 0) {
    return (
      <Box sx={{ p: 4, textAlign: 'center' }}>
        <Typography variant="h6" color="textSecondary">
          No anomalies found
        </Typography>
        <Typography variant="body2" color="textSecondary">
          Try adjusting your filters or check back later
        </Typography>
      </Box>
    );
  }

  return (
    <Paper sx={{ width: '100%', mb: 2 }}>
      <TableContainer>
        <Table
          sx={{ minWidth: 750 }}
          aria-labelledby="anomalyTableTitle"
          size="medium"
        >
          <TableHead>
            <TableRow>
              {headCells.map((headCell) => (
                <TableCell
                  key={headCell.id}
                  align={headCell.numeric ? 'right' : 'left'}
                  sortDirection={orderBy === headCell.id ? order : false}
                >
                  <TableSortLabel
                    active={orderBy === headCell.id}
                    direction={orderBy === headCell.id ? order : 'asc'}
                    onClick={() => handleRequestSort(headCell.id)}
                    disabled={headCell.id === 'actions'}
                  >
                    {headCell.label}
                    {orderBy === headCell.id ? (
                      <Box component="span" sx={visuallyHidden}>
                        {order === 'desc' ? 'sorted descending' : 'sorted ascending'}
                      </Box>
                    ) : null}
                  </TableSortLabel>
                </TableCell>
              ))}
            </TableRow>
          </TableHead>
          <TableBody>
            {stableSort(anomalies, getComparator(order, orderBy))
              .slice(page * rowsPerPage, page * rowsPerPage + rowsPerPage)
              .map((anomaly, index) => {
                return (
                  <TableRow
                    hover
                    tabIndex={-1}
                    key={`${anomaly.trade_id}-${index}`}
                    sx={{ '&:last-child td, &:last-child th': { border: 0 } }}
                  >
                    <TableCell component="th" scope="row">
                      <Link 
                        component={RouterLink} 
                        to={`/companies/${anomaly.company_id}`}
                        color="primary"
                      >
                        {anomaly.company_name}
                      </Link>
                    </TableCell>
                    <TableCell>
                      <Link 
                        component={RouterLink} 
                        to={`/insiders/${anomaly.insider_id}`}
                      >
                        {anomaly.insider_name}
                      </Link>
                    </TableCell>
                    <TableCell>{formatDate(anomaly.transaction_date)}</TableCell>
                    <TableCell>{anomaly.transaction_type}</TableCell>
                    <TableCell align="right">
                      {anomaly.shares_traded.toLocaleString()}
                    </TableCell>
                    <TableCell align="right">
                      {formatCurrency(anomaly.total_value)}
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={`${anomalyTypeIcons[anomaly.anomaly_type]} ${anomaly.anomaly_type}`}
                        size="small"
                        sx={{ 
                          bgcolor: theme.palette.grey[100],
                          fontWeight: 500
                        }}
                      />
                    </TableCell>
                    <TableCell align="right">
                      {anomaly.anomaly_score.score.toFixed(2)}
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={anomaly.anomaly_score.severity}
                        color={severityColors[anomaly.anomaly_score.severity]}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>
                      <Tooltip title="View trade details">
                        <IconButton 
                          size="small"
                          component={RouterLink}
                          to={`/trades/${anomaly.trade_id}`}
                        >
                          <VisibilityIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                      <Tooltip title="View notifications">
                        <IconButton 
                          size="small"
                          component={RouterLink}
                          to={`/notifications?tradeId=${anomaly.trade_id}`}
                        >
                          <NotificationsIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                    </TableCell>
                  </TableRow>
                );
              })}
            {emptyRows > 0 && (
              <TableRow style={{ height: 53 * emptyRows }}>
                <TableCell colSpan={10} />
              </TableRow>
            )}
          </TableBody>
        </Table>
      </TableContainer>
      <TablePagination
        rowsPerPageOptions={[5, 10, 25]}
        component="div"
        count={anomalies.length}
        rowsPerPage={rowsPerPage}
        page={page}
        onPageChange={handleChangePage}
        onRowsPerPageChange={handleChangeRowsPerPage}
      />
    </Paper>
  );
};

export default AnomalyTable;
