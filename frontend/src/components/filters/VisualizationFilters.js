import React, { useState, useEffect } from 'react';
import {
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  Button,
  Grid,
  Paper,
  Typography,
  Divider
} from '@mui/material';
import { DatePicker } from '@mui/x-date-pickers/DatePicker';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';
import { format, subDays } from 'date-fns';
import axios from 'axios';
import { API_BASE_URL } from '../../config';

/**
 * Visualization Filters component for filtering dashboard data
 */
const VisualizationFilters = ({ onFilterChange }) => {
  const [sectors, setSectors] = useState([]);
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(false);

  // Default filter values
  const defaultFilters = {
    start_date: format(subDays(new Date(), 90), 'yyyy-MM-dd'),
    end_date: format(new Date(), 'yyyy-MM-dd'),
    sector: '',
    transaction_type: '',
    company_id: '',
    interval: 'day',
    limit: 10
  };

  const [filters, setFilters] = useState(defaultFilters);

  // Fetch sectors and companies on component mount
  useEffect(() => {
    const fetchFilterOptions = async () => {
      setLoading(true);
      try {
        // Fetch sectors
        const sectorResponse = await axios.get(`${API_BASE_URL}/api/v1/companies/sectors`);
        setSectors(sectorResponse.data || []);
        
        // Fetch top companies
        const companiesResponse = await axios.get(`${API_BASE_URL}/api/v1/companies?limit=100`);
        setCompanies(companiesResponse.data.items || []);
      } catch (error) {
        console.error('Error fetching filter options:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchFilterOptions();
  }, []);

  // Handle filter changes
  const handleFilterChange = (field, value) => {
    const newFilters = { ...filters, [field]: value };
    
    // Format dates if they are Date objects
    if (field === 'start_date' && value instanceof Date) {
      newFilters.start_date = format(value, 'yyyy-MM-dd');
    }
    if (field === 'end_date' && value instanceof Date) {
      newFilters.end_date = format(value, 'yyyy-MM-dd');
    }
    
    setFilters(newFilters);
  };

  // Apply filters
  const handleApplyFilters = () => {
    onFilterChange(filters);
  };

  // Reset filters to default
  const handleResetFilters = () => {
    setFilters(defaultFilters);
    onFilterChange(defaultFilters);
  };

  return (
    <Paper elevation={2} sx={{ p: 2, mb: 3 }}>
      <Typography variant="h6" gutterBottom>
        Dashboard Filters
      </Typography>
      <Divider sx={{ mb: 2 }} />
      
      <LocalizationProvider dateAdapter={AdapterDateFns}>
        <Grid container spacing={2}>
          {/* Date Range */}
          <Grid item xs={12} sm={6} md={3}>
            <DatePicker
              label="Start Date"
              value={filters.start_date ? new Date(filters.start_date) : null}
              onChange={(newValue) => handleFilterChange('start_date', newValue)}
              renderInput={(params) => <TextField {...params} fullWidth size="small" />}
              inputFormat="yyyy-MM-dd"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <DatePicker
              label="End Date"
              value={filters.end_date ? new Date(filters.end_date) : null}
              onChange={(newValue) => handleFilterChange('end_date', newValue)}
              renderInput={(params) => <TextField {...params} fullWidth size="small" />}
              inputFormat="yyyy-MM-dd"
            />
          </Grid>
          
          {/* Sector Filter */}
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel id="sector-label">Sector</InputLabel>
              <Select
                labelId="sector-label"
                id="sector-select"
                value={filters.sector}
                label="Sector"
                onChange={(e) => handleFilterChange('sector', e.target.value)}
              >
                <MenuItem value="">
                  <em>All Sectors</em>
                </MenuItem>
                {sectors.map((sector) => (
                  <MenuItem key={sector} value={sector}>
                    {sector}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          
          {/* Transaction Type Filter */}
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel id="transaction-type-label">Transaction Type</InputLabel>
              <Select
                labelId="transaction-type-label"
                id="transaction-type-select"
                value={filters.transaction_type}
                label="Transaction Type"
                onChange={(e) => handleFilterChange('transaction_type', e.target.value)}
              >
                <MenuItem value="">
                  <em>All Types</em>
                </MenuItem>
                <MenuItem value="PURCHASE">Purchase</MenuItem>
                <MenuItem value="SALE">Sale</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          
          {/* Company Filter */}
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel id="company-label">Company</InputLabel>
              <Select
                labelId="company-label"
                id="company-select"
                value={filters.company_id}
                label="Company"
                onChange={(e) => handleFilterChange('company_id', e.target.value)}
              >
                <MenuItem value="">
                  <em>All Companies</em>
                </MenuItem>
                {companies.map((company) => (
                  <MenuItem key={company.id} value={company.id}>
                    {company.ticker} - {company.name}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
          
          {/* Time Interval Filter */}
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth size="small">
              <InputLabel id="interval-label">Time Interval</InputLabel>
              <Select
                labelId="interval-label"
                id="interval-select"
                value={filters.interval}
                label="Time Interval"
                onChange={(e) => handleFilterChange('interval', e.target.value)}
              >
                <MenuItem value="day">Daily</MenuItem>
                <MenuItem value="week">Weekly</MenuItem>
                <MenuItem value="month">Monthly</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          
          {/* Limit Filter */}
          <Grid item xs={12} sm={6} md={3}>
            <TextField
              fullWidth
              size="small"
              label="Result Limit"
              type="number"
              value={filters.limit}
              onChange={(e) => handleFilterChange('limit', parseInt(e.target.value) || 10)}
              InputProps={{ inputProps: { min: 1, max: 100 } }}
            />
          </Grid>
          
          {/* Action Buttons */}
          <Grid item xs={12} sm={6} md={3}>
            <Box display="flex" gap={1}>
              <Button 
                variant="contained" 
                color="primary" 
                onClick={handleApplyFilters}
                fullWidth
              >
                Apply Filters
              </Button>
              <Button 
                variant="outlined" 
                onClick={handleResetFilters}
                fullWidth
              >
                Reset
              </Button>
            </Box>
          </Grid>
        </Grid>
      </LocalizationProvider>
    </Paper>
  );
};

export default VisualizationFilters;
