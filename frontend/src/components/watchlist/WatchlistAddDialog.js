import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Typography,
  Box,
  Tabs,
  Tab,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  ListItemSecondaryAction,
  IconButton,
  Divider,
  CircularProgress,
  InputAdornment,
  Chip,
  Alert,
} from '@mui/material';
import {
  Search as SearchIcon,
  Business as BusinessIcon,
  Person as PersonIcon,
  Add as AddIcon,
  Check as CheckIcon,
} from '@mui/icons-material';
import * as watchlistService from '../../utils/watchlistService';

// Mock data for development
const mockCompanySearchResults = [
  { id: 'c-1', ticker: 'AAPL', name: 'Apple Inc.', sector: 'Technology' },
  { id: 'c-2', ticker: 'MSFT', name: 'Microsoft Corporation', sector: 'Technology' },
  { id: 'c-3', ticker: 'GOOGL', name: 'Alphabet Inc.', sector: 'Technology' },
  { id: 'c-4', ticker: 'AMZN', name: 'Amazon.com, Inc.', sector: 'Consumer Cyclical' },
  { id: 'c-5', ticker: 'META', name: 'Meta Platforms, Inc.', sector: 'Communication Services' },
];

const mockInsiderSearchResults = [
  { id: 'i-1', name: 'Tim Cook', title: 'CEO', company: 'Apple Inc.', ticker: 'AAPL' },
  { id: 'i-2', name: 'Satya Nadella', title: 'CEO', company: 'Microsoft Corporation', ticker: 'MSFT' },
  { id: 'i-3', name: 'Sundar Pichai', title: 'CEO', company: 'Alphabet Inc.', ticker: 'GOOGL' },
  { id: 'i-4', name: 'Andy Jassy', title: 'CEO', company: 'Amazon.com, Inc.', ticker: 'AMZN' },
  { id: 'i-5', name: 'Mark Zuckerberg', title: 'CEO', company: 'Meta Platforms, Inc.', ticker: 'META' },
];

const WatchlistAddDialog = ({ open, onClose, watchlistId, watchlistName, onItemAdded }) => {
  const [tabValue, setTabValue] = useState(0);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [searchResults, setSearchResults] = useState([]);
  const [selectedItems, setSelectedItems] = useState([]);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  
  useEffect(() => {
    if (open && searchQuery.length > 0) {
      handleSearch();
    }
  }, [open, tabValue]); // Re-search when tab changes or dialog opens
  
  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
    setSearchResults([]);
    setSelectedItems([]);
  };
  
  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setSearchResults([]);
      return;
    }
    
    setLoading(true);
    setError(null);
    
    try {
      // In production, use actual API calls
      // const response = tabValue === 0 
      //   ? await watchlistService.searchCompanies(searchQuery)
      //   : await watchlistService.searchInsiders(searchQuery);
      // setSearchResults(response.data);
      
      // Mock implementation
      setTimeout(() => {
        setSearchResults(
          tabValue === 0 
            ? mockCompanySearchResults.filter(c => 
                c.ticker.toLowerCase().includes(searchQuery.toLowerCase()) || 
                c.name.toLowerCase().includes(searchQuery.toLowerCase())
              )
            : mockInsiderSearchResults.filter(i => 
                i.name.toLowerCase().includes(searchQuery.toLowerCase()) || 
                i.company.toLowerCase().includes(searchQuery.toLowerCase()) ||
                i.ticker.toLowerCase().includes(searchQuery.toLowerCase())
              )
        );
        setLoading(false);
      }, 500);
    } catch (err) {
      console.error('Error searching:', err);
      setError(`Failed to search for ${tabValue === 0 ? 'companies' : 'insiders'}.`);
      setLoading(false);
    }
  };
  
  const handleAddItem = (item) => {
    if (!selectedItems.some(i => i.id === item.id)) {
      setSelectedItems(prev => [...prev, item]);
    } else {
      setSelectedItems(prev => prev.filter(i => i.id !== item.id));
    }
  };
  
  const isItemSelected = (itemId) => {
    return selectedItems.some(item => item.id === itemId);
  };
  
  const handleAddToWatchlist = async () => {
    if (selectedItems.length === 0) {
      setError('Please select at least one item to add to your watchlist.');
      return;
    }
    
    setLoading(true);
    setError(null);
    
    try {
      // In production, use actual API calls
      // if (tabValue === 0) {
      //   await watchlistService.addCompaniesToWatchlist(
      //     watchlistId, 
      //     selectedItems.map(item => item.id)
      //   );
      // } else {
      //   await watchlistService.addInsidersToWatchlist(
      //     watchlistId, 
      //     selectedItems.map(item => item.id)
      //   );
      // }
      
      // Mock implementation
      console.log('Adding to watchlist:', {
        watchlistId,
        itemType: tabValue === 0 ? 'companies' : 'insiders',
        items: selectedItems
      });
      
      setSuccess(`Successfully added ${selectedItems.length} ${tabValue === 0 ? 'companies' : 'insiders'} to your watchlist.`);
      
      // Notify parent component
      if (onItemAdded) {
        onItemAdded(selectedItems, tabValue === 0 ? 'company' : 'insider');
      }
      
      // Reset state
      setTimeout(() => {
        setSelectedItems([]);
        setSuccess(null);
        onClose();
      }, 1500);
      
    } catch (err) {
      console.error('Error adding to watchlist:', err);
      setError(`Failed to add ${tabValue === 0 ? 'companies' : 'insiders'} to watchlist.`);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <Dialog 
      open={open} 
      onClose={onClose}
      fullWidth
      maxWidth="sm"
    >
      <DialogTitle>
        Add to Watchlist: {watchlistName}
      </DialogTitle>
      <DialogContent>
        <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 2 }}>
          <Tabs 
            value={tabValue} 
            onChange={handleTabChange}
            aria-label="add to watchlist tabs"
          >
            <Tab label="Companies" id="tab-0" />
            <Tab label="Insiders" id="tab-1" />
          </Tabs>
        </Box>
        
        <TextField
          fullWidth
          variant="outlined"
          placeholder={`Search for ${tabValue === 0 ? 'companies by name or ticker' : 'insiders by name or company'}`}
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          InputProps={{
            startAdornment: (
              <InputAdornment position="start">
                <SearchIcon />
              </InputAdornment>
            ),
            endAdornment: (
              <InputAdornment position="end">
                <Button 
                  onClick={handleSearch}
                  disabled={loading || !searchQuery.trim()}
                >
                  Search
                </Button>
              </InputAdornment>
            )
          }}
          sx={{ mb: 2 }}
        />
        
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}
        
        {success && (
          <Alert severity="success" sx={{ mb: 2 }}>
            {success}
          </Alert>
        )}
        
        {selectedItems.length > 0 && (
          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" gutterBottom>
              Selected {tabValue === 0 ? 'Companies' : 'Insiders'} ({selectedItems.length})
            </Typography>
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
              {selectedItems.map(item => (
                <Chip
                  key={item.id}
                  label={tabValue === 0 ? `${item.ticker} - ${item.name}` : `${item.name} (${item.ticker})`}
                  onDelete={() => handleAddItem(item)}
                  color="primary"
                  variant="outlined"
                />
              ))}
            </Box>
          </Box>
        )}
        
        <Box sx={{ height: 300, overflow: 'auto' }}>
          {loading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
              <CircularProgress />
            </Box>
          ) : searchResults.length > 0 ? (
            <List>
              {searchResults.map((item, index) => (
                <React.Fragment key={item.id}>
                  <ListItem 
                    button
                    onClick={() => handleAddItem(item)}
                    selected={isItemSelected(item.id)}
                  >
                    <ListItemIcon>
                      {tabValue === 0 ? <BusinessIcon /> : <PersonIcon />}
                    </ListItemIcon>
                    <ListItemText 
                      primary={
                        <Box display="flex" alignItems="center">
                          {tabValue === 0 ? (
                            <>
                              <Typography variant="body1" component="span">
                                {item.ticker}
                              </Typography>
                              <Typography variant="body2" component="span" sx={{ ml: 1, color: 'text.secondary' }}>
                                {item.name}
                              </Typography>
                            </>
                          ) : (
                            <>
                              <Typography variant="body1" component="span">
                                {item.name}
                              </Typography>
                              <Typography variant="body2" component="span" sx={{ ml: 1, color: 'text.secondary' }}>
                                {item.title}
                              </Typography>
                            </>
                          )}
                        </Box>
                      }
                      secondary={
                        tabValue === 0 ? (
                          <Typography variant="body2" color="text.secondary">
                            {item.sector}
                          </Typography>
                        ) : (
                          <Typography variant="body2" color="text.secondary">
                            {item.company} ({item.ticker})
                          </Typography>
                        )
                      }
                    />
                    <ListItemSecondaryAction>
                      <IconButton 
                        edge="end" 
                        onClick={() => handleAddItem(item)}
                      >
                        {isItemSelected(item.id) ? (
                          <CheckIcon color="primary" />
                        ) : (
                          <AddIcon />
                        )}
                      </IconButton>
                    </ListItemSecondaryAction>
                  </ListItem>
                  {index < searchResults.length - 1 && <Divider />}
                </React.Fragment>
              ))}
            </List>
          ) : searchQuery ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
              <Typography color="text.secondary">
                No {tabValue === 0 ? 'companies' : 'insiders'} found matching "{searchQuery}"
              </Typography>
            </Box>
          ) : (
            <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
              <Typography color="text.secondary">
                Search for {tabValue === 0 ? 'companies' : 'insiders'} to add to your watchlist
              </Typography>
            </Box>
          )}
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button 
          onClick={handleAddToWatchlist} 
          variant="contained" 
          color="primary"
          disabled={selectedItems.length === 0 || loading}
          startIcon={loading ? <CircularProgress size={20} /> : null}
        >
          Add to Watchlist
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default WatchlistAddDialog;
