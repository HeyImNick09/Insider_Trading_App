import React, { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Typography,
  Grid,
  Button,
  Card,
  CardContent,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  CircularProgress,
  Tabs,
  Tab,
  Divider,
  Alert,
} from '@mui/material';
import { Add as AddIcon } from '@mui/icons-material';
import WatchlistWidget from '../components/widgets/WatchlistWidget';
import * as watchlistService from '../utils/watchlistService';

const Watchlists = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [formData, setFormData] = useState({ name: '', description: '' });
  const [tabValue, setTabValue] = useState(0);
  
  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const handleCreateWatchlist = () => {
    setFormData({ name: '', description: '' });
    setDialogOpen(true);
  };

  const handleDialogClose = () => {
    setDialogOpen(false);
  };

  const handleFormChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleWatchlistSubmit = async () => {
    try {
      setLoading(true);
      // In production, use actual API call
      // await watchlistService.createWatchlist(formData);
      
      // Mock implementation
      console.log('Creating watchlist:', formData);
      
      setDialogOpen(false);
      // Refresh watchlists would happen here
      
    } catch (err) {
      console.error('Error creating watchlist:', err);
      setError('Failed to create watchlist. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 2, mb: 4 }}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          Watchlists
        </Typography>
        <Button
          variant="contained"
          color="primary"
          startIcon={<AddIcon />}
          onClick={handleCreateWatchlist}
        >
          Create Watchlist
        </Button>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs
          value={tabValue}
          onChange={handleTabChange}
          aria-label="watchlist tabs"
        >
          <Tab label="My Watchlists" id="tab-0" />
          <Tab label="Recent Activity" id="tab-1" />
          <Tab label="Analytics" id="tab-2" />
        </Tabs>
      </Box>

      {tabValue === 0 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <WatchlistWidget limit={10} />
          </Grid>
        </Grid>
      )}

      {tabValue === 1 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Recent Activity from Watched Companies & Insiders
                </Typography>
                <Divider sx={{ mb: 2 }} />
                <Typography color="text.secondary">
                  This tab will show recent trades and filings from your watched companies and insiders.
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {tabValue === 2 && (
        <Grid container spacing={3}>
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Watchlist Analytics
                </Typography>
                <Divider sx={{ mb: 2 }} />
                <Typography color="text.secondary">
                  This tab will show analytics and insights about your watchlists.
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Dialog for creating watchlist */}
      <Dialog open={dialogOpen} onClose={handleDialogClose}>
        <DialogTitle>Create New Watchlist</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            name="name"
            label="Watchlist Name"
            type="text"
            fullWidth
            variant="outlined"
            value={formData.name}
            onChange={handleFormChange}
            sx={{ mb: 2, mt: 2 }}
          />
          <TextField
            margin="dense"
            name="description"
            label="Description (optional)"
            type="text"
            fullWidth
            variant="outlined"
            value={formData.description}
            onChange={handleFormChange}
            multiline
            rows={2}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={handleDialogClose}>Cancel</Button>
          <Button
            onClick={handleWatchlistSubmit}
            color="primary"
            variant="contained"
            disabled={loading || !formData.name.trim()}
          >
            {loading ? <CircularProgress size={24} /> : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default Watchlists;
