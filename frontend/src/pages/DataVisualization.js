import React, { useState } from 'react';
import { Container, Grid, Typography, Box, Paper } from '@mui/material';
import TimeSeriesChart from '../components/charts/TimeSeriesChart';
import SectorDistributionChart from '../components/charts/SectorDistributionChart';
import InsiderActivityChart from '../components/charts/InsiderActivityChart';
import TradingVolumeChart from '../components/charts/TradingVolumeChart';
import CompanyTradeTable from '../components/tables/CompanyTradeTable';
import VisualizationFilters from '../components/filters/VisualizationFilters';
import { format, subDays } from 'date-fns';

/**
 * Data Visualization Dashboard Page
 */
const DataVisualization = () => {
  // Default filters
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

  // Handle filter changes from the filter component
  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" gutterBottom>
        Insider Trading Analytics Dashboard
      </Typography>
      
      {/* Filters */}
      <VisualizationFilters onFilterChange={handleFilterChange} />
      
      {/* Charts */}
      <Grid container spacing={3}>
        {/* Time Series Chart */}
        <Grid item xs={12} md={8}>
          <Paper
            sx={{
              p: 2,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <Typography variant="h6" gutterBottom component="div">
              Insider Trading Over Time
            </Typography>
            <TimeSeriesChart filters={filters} height={350} />
          </Paper>
        </Grid>
        
        {/* Sector Distribution Chart */}
        <Grid item xs={12} md={4}>
          <Paper
            sx={{
              p: 2,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <Typography variant="h6" gutterBottom component="div">
              Trading by Sector
            </Typography>
            <SectorDistributionChart filters={filters} height={350} />
          </Paper>
        </Grid>
        
        {/* Trading Volume Chart */}
        <Grid item xs={12} md={6}>
          <Paper
            sx={{
              p: 2,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <Typography variant="h6" gutterBottom component="div">
              Trading Volume and Value
            </Typography>
            <TradingVolumeChart filters={filters} height={300} />
          </Paper>
        </Grid>
        
        {/* Insider Activity Chart */}
        <Grid item xs={12} md={6}>
          <Paper
            sx={{
              p: 2,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <Typography variant="h6" gutterBottom component="div">
              Top Insider Activity
            </Typography>
            <InsiderActivityChart filters={filters} height={300} />
          </Paper>
        </Grid>
        
        {/* Company Trade Table */}
        <Grid item xs={12}>
          <Paper
            sx={{
              p: 2,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <Typography variant="h6" gutterBottom component="div">
              Company Trading Summary
            </Typography>
            <CompanyTradeTable filters={filters} />
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
};

export default DataVisualization;
