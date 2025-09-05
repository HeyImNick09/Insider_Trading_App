import React, { useState } from 'react';
import { 
  Grid, FormControl, InputLabel, Select, MenuItem, 
  TextField, Slider, Typography, Box, Chip, OutlinedInput,
  FormHelperText, Button, Stack, Divider
} from '@mui/material';
import { DatePicker } from '@mui/x-date-pickers/DatePicker';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { formatCurrency } from '../../utils/formatters';

// Severity options
const severityOptions = [
  { value: 'critical', label: 'Critical' },
  { value: 'high', label: 'High' },
  { value: 'medium', label: 'Medium' },
  { value: 'low', label: 'Low' }
];

// Anomaly type options
const anomalyTypeOptions = [
  { value: 'volume', label: 'Volume' },
  { value: 'timing', label: 'Timing' },
  { value: 'cluster', label: 'Cluster' }
];

const AnomalyFilters = ({ filters, onFilterChange }) => {
  const [localFilters, setLocalFilters] = useState(filters);
  
  // Handle severity change
  const handleSeverityChange = (event) => {
    const newFilters = { ...localFilters, minSeverity: event.target.value };
    setLocalFilters(newFilters);
    onFilterChange(newFilters);
  };
  
  // Handle anomaly types change
  const handleAnomalyTypesChange = (event) => {
    const newFilters = { ...localFilters, anomalyTypes: event.target.value };
    setLocalFilters(newFilters);
    onFilterChange(newFilters);
  };
  
  // Handle date range change
  const handleDateChange = (field, value) => {
    const newDateRange = { ...localFilters.dateRange, [field]: value };
    const newFilters = { ...localFilters, dateRange: newDateRange };
    setLocalFilters(newFilters);
    onFilterChange(newFilters);
  };
  
  // Handle min value change
  const handleMinValueChange = (event, newValue) => {
    const newFilters = { ...localFilters, minValue: newValue };
    setLocalFilters(newFilters);
  };
  
  // Apply min value filter when slider is released
  const handleMinValueChangeCommitted = (event, newValue) => {
    const newFilters = { ...localFilters, minValue: newValue };
    onFilterChange(newFilters);
  };
  
  // Reset filters
  const handleResetFilters = () => {
    const resetFilters = {
      minSeverity: 'medium',
      anomalyTypes: ['volume', 'timing', 'cluster'],
      dateRange: {
        startDate: null,
        endDate: null
      },
      minValue: 0
    };
    setLocalFilters(resetFilters);
    onFilterChange(resetFilters);
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Filter Anomalies
      </Typography>
      <Divider sx={{ mb: 2 }} />
      
      <Grid container spacing={3}>
        {/* Severity Filter */}
        <Grid item xs={12} md={6} lg={3}>
          <FormControl fullWidth>
            <InputLabel id="severity-filter-label">Minimum Severity</InputLabel>
            <Select
              labelId="severity-filter-label"
              id="severity-filter"
              value={localFilters.minSeverity}
              onChange={handleSeverityChange}
              label="Minimum Severity"
            >
              {severityOptions.map((option) => (
                <MenuItem key={option.value} value={option.value}>
                  {option.label}
                </MenuItem>
              ))}
            </Select>
            <FormHelperText>
              Show anomalies with at least this severity
            </FormHelperText>
          </FormControl>
        </Grid>
        
        {/* Anomaly Types Filter */}
        <Grid item xs={12} md={6} lg={3}>
          <FormControl fullWidth>
            <InputLabel id="anomaly-types-filter-label">Anomaly Types</InputLabel>
            <Select
              labelId="anomaly-types-filter-label"
              id="anomaly-types-filter"
              multiple
              value={localFilters.anomalyTypes}
              onChange={handleAnomalyTypesChange}
              input={<OutlinedInput label="Anomaly Types" />}
              renderValue={(selected) => (
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                  {selected.map((value) => (
                    <Chip 
                      key={value} 
                      label={value.charAt(0).toUpperCase() + value.slice(1)} 
                      size="small" 
                    />
                  ))}
                </Box>
              )}
            >
              {anomalyTypeOptions.map((option) => (
                <MenuItem key={option.value} value={option.value}>
                  {option.label}
                </MenuItem>
              ))}
            </Select>
            <FormHelperText>
              Select anomaly types to include
            </FormHelperText>
          </FormControl>
        </Grid>
        
        {/* Date Range Filter */}
        <Grid item xs={12} md={6} lg={3}>
          <LocalizationProvider dateAdapter={AdapterDateFns}>
            <Stack spacing={2}>
              <DatePicker
                label="Start Date"
                value={localFilters.dateRange.startDate}
                onChange={(newValue) => handleDateChange('startDate', newValue)}
                renderInput={(params) => <TextField {...params} size="small" />}
                maxDate={localFilters.dateRange.endDate || undefined}
              />
              <DatePicker
                label="End Date"
                value={localFilters.dateRange.endDate}
                onChange={(newValue) => handleDateChange('endDate', newValue)}
                renderInput={(params) => <TextField {...params} size="small" />}
                minDate={localFilters.dateRange.startDate || undefined}
              />
            </Stack>
          </LocalizationProvider>
        </Grid>
        
        {/* Min Value Filter */}
        <Grid item xs={12} md={6} lg={3}>
          <Typography id="min-value-slider-label" gutterBottom>
            Minimum Trade Value
          </Typography>
          <Slider
            value={localFilters.minValue}
            onChange={handleMinValueChange}
            onChangeCommitted={handleMinValueChangeCommitted}
            aria-labelledby="min-value-slider-label"
            valueLabelDisplay="auto"
            valueLabelFormat={(value) => formatCurrency(value)}
            min={0}
            max={10000000}
            step={100000}
          />
          <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
            <Typography variant="body2" color="text.secondary">
              $0
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {formatCurrency(localFilters.minValue)}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              $10M+
            </Typography>
          </Box>
        </Grid>
      </Grid>
      
      <Box sx={{ mt: 2, display: 'flex', justifyContent: 'flex-end' }}>
        <Button 
          variant="outlined" 
          color="secondary" 
          onClick={handleResetFilters}
          sx={{ mr: 1 }}
        >
          Reset Filters
        </Button>
      </Box>
    </Box>
  );
};

export default AnomalyFilters;
