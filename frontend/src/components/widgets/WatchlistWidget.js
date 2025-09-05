import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  CardHeader,
  Divider,
  Typography,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Button,
  Chip,
  CircularProgress,
  Tabs,
  Tab,
  Menu,
  MenuItem,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogContentText,
  DialogActions,
  TextField,
  Alert,
  Tooltip,
  Badge,
  Snackbar,
} from '@mui/material';
import {
  Business as BusinessIcon,
  Person as PersonIcon,
  Add as AddIcon,
  Delete as DeleteIcon,
  Edit as EditIcon,
  MoreVert as MoreVertIcon,
  Notifications as NotificationsIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  Star as StarIcon,
  StarBorder as StarBorderIcon,
  Visibility as VisibilityIcon,
  VisibilityOff as VisibilityOffIcon,
} from '@mui/icons-material';
import { format } from 'date-fns';
import * as watchlistService from '../../utils/watchlistService';
import WatchlistAddDialog from '../watchlist/WatchlistAddDialog';

// Mock data for development - will be replaced with API calls
const mockWatchlists = [
  {
    id: 'wl-1',
    name: 'Tech Companies',
    description: 'Major technology companies',
    created_at: '2023-05-01T00:00:00Z',
    updated_at: '2023-05-15T00:00:00Z',
    companies: [
      { id: 'c-1', ticker: 'AAPL', name: 'Apple Inc.', sector: 'Technology' },
      { id: 'c-2', ticker: 'MSFT', name: 'Microsoft Corporation', sector: 'Technology' },
      { id: 'c-3', ticker: 'GOOGL', name: 'Alphabet Inc.', sector: 'Technology' },
    ],
    insiders: [],
  },
  {
    id: 'wl-2',
    name: 'Top Executives',
    description: 'CEOs and CFOs of major companies',
    created_at: '2023-05-05T00:00:00Z',
    updated_at: '2023-05-10T00:00:00Z',
    companies: [],
    insiders: [
      { id: 'i-1', name: 'Tim Cook', title: 'CEO', company: 'Apple Inc.', ticker: 'AAPL' },
      { id: 'i-2', name: 'Satya Nadella', title: 'CEO', company: 'Microsoft Corporation', ticker: 'MSFT' },
      { id: 'i-3', name: 'Sundar Pichai', title: 'CEO', company: 'Alphabet Inc.', ticker: 'GOOGL' },
    ],
  },
];

const mockRecentTrades = [
  {
    id: 't-1',
    ticker: 'AAPL',
    company_name: 'Apple Inc.',
    insider_id: 'i-1',
    insider_name: 'Tim Cook',
    insider_title: 'CEO',
    transaction_type: 'SELL',
    shares_traded: 50000,
    share_price: 175.25,
    total_value: 8762500,
    transaction_date: '2023-05-15T00:00:00Z',
  },
  {
    id: 't-2',
    ticker: 'MSFT',
    company_name: 'Microsoft Corporation',
    insider_id: 'i-2',
    insider_name: 'Satya Nadella',
    insider_title: 'CEO',
    transaction_type: 'BUY',
    shares_traded: 15000,
    share_price: 310.75,
    total_value: 4661250,
    transaction_date: '2023-05-10T00:00:00Z',
  },
];

const WatchlistWidget = ({ limit = 5 }) => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [watchlists, setWatchlists] = useState([]);
  const [selectedWatchlist, setSelectedWatchlist] = useState(null);
  const [tabValue, setTabValue] = useState(0);
  const [menuAnchorEl, setMenuAnchorEl] = useState(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [dialogType, setDialogType] = useState('create'); // 'create', 'edit', 'delete'
  const [formData, setFormData] = useState({ name: '', description: '' });
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });
  const [recentTrades, setRecentTrades] = useState([]);
  const [addDialogOpen, setAddDialogOpen] = useState(false);
  
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        
        // In production, replace with actual API calls
        // const watchlistsResponse = await watchlistService.getUserWatchlists();
        // const tradesResponse = await watchlistService.getWatchlistTrades();
        
        // Using mock data for now
        setTimeout(() => {
          setWatchlists(mockWatchlists);
          setSelectedWatchlist(mockWatchlists[0]?.id || null);
          setRecentTrades(mockRecentTrades);
          setLoading(false);
        }, 1000);
      } catch (err) {
        console.error('Error fetching watchlist data:', err);
        setError('Failed to load watchlist data. Please try again later.');
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const handleMenuOpen = (event) => {
    setMenuAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setMenuAnchorEl(null);
  };

  const handleCreateWatchlist = () => {
    setDialogType('create');
    setFormData({ name: '', description: '' });
    setDialogOpen(true);
    handleMenuClose();
  };

  const handleEditWatchlist = () => {
    const watchlist = watchlists.find(w => w.id === selectedWatchlist);
    if (watchlist) {
      setDialogType('edit');
      setFormData({ name: watchlist.name, description: watchlist.description || '' });
      setDialogOpen(true);
    }
    handleMenuClose();
  };

  const handleDeleteWatchlist = () => {
    setDialogType('delete');
    setDialogOpen(true);
    handleMenuClose();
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
      if (dialogType === 'create') {
        // In production, use actual API call
        // const newWatchlist = await watchlistService.createWatchlist(formData);
        
        // Mock implementation
        const newWatchlist = {
          id: `wl-${watchlists.length + 1}`,
          name: formData.name,
          description: formData.description,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
          companies: [],
          insiders: [],
        };
        
        setWatchlists(prev => [...prev, newWatchlist]);
        setSelectedWatchlist(newWatchlist.id);
        setSnackbar({
          open: true,
          message: 'Watchlist created successfully',
          severity: 'success',
        });
      } else if (dialogType === 'edit') {
        // In production, use actual API call
        // await watchlistService.updateWatchlist(selectedWatchlist, formData);
        
        // Mock implementation
        setWatchlists(prev => prev.map(w => 
          w.id === selectedWatchlist 
            ? { ...w, name: formData.name, description: formData.description, updated_at: new Date().toISOString() } 
            : w
        ));
        setSnackbar({
          open: true,
          message: 'Watchlist updated successfully',
          severity: 'success',
        });
      } else if (dialogType === 'delete') {
        // In production, use actual API call
        // await watchlistService.deleteWatchlist(selectedWatchlist);
        
        // Mock implementation
        const filteredWatchlists = watchlists.filter(w => w.id !== selectedWatchlist);
        setWatchlists(filteredWatchlists);
        setSelectedWatchlist(filteredWatchlists[0]?.id || null);
        setSnackbar({
          open: true,
          message: 'Watchlist deleted successfully',
          severity: 'success',
        });
      }
    } catch (err) {
      console.error('Error managing watchlist:', err);
      setSnackbar({
        open: true,
        message: `Failed to ${dialogType} watchlist: ${err.message}`,
        severity: 'error',
      });
    } finally {
      setDialogOpen(false);
    }
  };

  const handleSnackbarClose = () => {
    setSnackbar(prev => ({ ...prev, open: false }));
  };

  const handleRemoveItem = (itemId, itemType) => {
    // In production, use actual API calls
    // if (itemType === 'company') {
    //   await watchlistService.removeCompanyFromWatchlist(selectedWatchlist, itemId);
    // } else {
    //   await watchlistService.removeInsiderFromWatchlist(selectedWatchlist, itemId);
    // }
    
    // Mock implementation
    setWatchlists(prev => prev.map(w => {
      if (w.id === selectedWatchlist) {
        if (itemType === 'company') {
          return { ...w, companies: w.companies.filter(c => c.id !== itemId) };
        } else {
          return { ...w, insiders: w.insiders.filter(i => i.id !== itemId) };
        }
      }
      return w;
    }));
    
    setSnackbar({
      open: true,
      message: `${itemType === 'company' ? 'Company' : 'Insider'} removed from watchlist`,
      severity: 'success',
    });
  };

  const formatCurrency = (value) => {
    if (!value) return '$0';
    if (value >= 1000000) {
      return `$${(value / 1000000).toFixed(2)}M`;
    } else if (value >= 1000) {
      return `$${(value / 1000).toFixed(2)}K`;
    }
    return `$${value.toFixed(2)}`;
  };

  const getCurrentWatchlist = () => {
    return watchlists.find(w => w.id === selectedWatchlist) || null;
  };

  const getWatchlistItems = () => {
    const watchlist = getCurrentWatchlist();
    if (!watchlist) return [];
    
    if (tabValue === 0) {
      return watchlist.companies;
    } else {
      return watchlist.insiders;
    }
  };

  const renderDialogContent = () => {
    switch (dialogType) {
      case 'create':
        return (
          <>
            <DialogTitle>Create New Watchlist</DialogTitle>
            <DialogContent>
              <DialogContentText>
                Create a new watchlist to track companies or insiders you're interested in.
              </DialogContentText>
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
          </>
        );
      case 'edit':
        return (
          <>
            <DialogTitle>Edit Watchlist</DialogTitle>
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
          </>
        );
      case 'delete':
        return (
          <>
            <DialogTitle>Delete Watchlist</DialogTitle>
            <DialogContent>
              <DialogContentText>
                Are you sure you want to delete this watchlist? This action cannot be undone.
              </DialogContentText>
            </DialogContent>
          </>
        );
      default:
        return null;
    }
  };

  if (loading) {
    return (
      <Card>
        <CardHeader title="My Watchlists" />
        <Divider />
        <CardContent sx={{ display: 'flex', justifyContent: 'center', py: 5 }}>
          <CircularProgress />
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card>
        <CardHeader title="My Watchlists" />
        <Divider />
        <CardContent>
          <Alert severity="error">{error}</Alert>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader 
        title="My Watchlists" 
        action={
          <Box>
            <IconButton 
              aria-label="watchlist options"
              onClick={handleMenuOpen}
              size="small"
            >
              <MoreVertIcon />
            </IconButton>
            <Menu
              anchorEl={menuAnchorEl}
              open={Boolean(menuAnchorEl)}
              onClose={handleMenuClose}
            >
              <MenuItem onClick={handleCreateWatchlist}>
                <ListItemIcon>
                  <AddIcon fontSize="small" />
                </ListItemIcon>
                <ListItemText>Create Watchlist</ListItemText>
              </MenuItem>
              {selectedWatchlist && (
                <>
                  <MenuItem onClick={handleEditWatchlist}>
                    <ListItemIcon>
                      <EditIcon fontSize="small" />
                    </ListItemIcon>
                    <ListItemText>Edit Watchlist</ListItemText>
                  </MenuItem>
                  <MenuItem onClick={handleDeleteWatchlist}>
                    <ListItemIcon>
                      <DeleteIcon fontSize="small" />
                    </ListItemIcon>
                    <ListItemText>Delete Watchlist</ListItemText>
                  </MenuItem>
                </>
              )}
            </Menu>
          </Box>
        }
      />
      <Divider />
      
      {watchlists.length === 0 ? (
        <CardContent sx={{ textAlign: 'center', py: 4 }}>
          <StarBorderIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
          <Typography variant="body1" gutterBottom>
            You don't have any watchlists yet
          </Typography>
          <Button 
            variant="contained" 
            startIcon={<AddIcon />}
            onClick={handleCreateWatchlist}
            sx={{ mt: 2 }}
          >
            Create Watchlist
          </Button>
        </CardContent>
      ) : (
        <>
          <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
            <Tabs 
              value={selectedWatchlist ? watchlists.findIndex(w => w.id === selectedWatchlist) : 0}
              onChange={(e, newValue) => setSelectedWatchlist(watchlists[newValue].id)}
              variant="scrollable"
              scrollButtons="auto"
              aria-label="watchlist tabs"
            >
              {watchlists.map(watchlist => (
                <Tab 
                  key={watchlist.id} 
                  label={watchlist.name} 
                  id={`watchlist-tab-${watchlist.id}`}
                  aria-controls={`watchlist-tabpanel-${watchlist.id}`}
                />
              ))}
            </Tabs>
          </Box>
          
          <Box sx={{ borderBottom: 1, borderColor: 'divider', px: 2 }}>
            <Tabs 
              value={tabValue} 
              onChange={handleTabChange}
              aria-label="watchlist content tabs"
              sx={{ minHeight: 'auto' }}
            >
              <Tab 
                label={
                  <Box sx={{ display: 'flex', alignItems: 'center' }}>
                    <BusinessIcon sx={{ mr: 0.5, fontSize: 18 }} />
                    Companies
                    <Chip 
                      label={getCurrentWatchlist()?.companies.length || 0} 
                      size="small" 
                      sx={{ ml: 1, height: 20 }} 
                    />
                  </Box>
                } 
                id="companies-tab"
                aria-controls="companies-tabpanel"
              />
              <Tab 
                label={
                  <Box sx={{ display: 'flex', alignItems: 'center' }}>
                    <PersonIcon sx={{ mr: 0.5, fontSize: 18 }} />
                    Insiders
                    <Chip 
                      label={getCurrentWatchlist()?.insiders.length || 0} 
                      size="small" 
                      sx={{ ml: 1, height: 20 }} 
                    />
                  </Box>
                } 
                id="insiders-tab"
                aria-controls="insiders-tabpanel"
              />
              <Tab 
                label={
                  <Box sx={{ display: 'flex', alignItems: 'center' }}>
                    <Badge color="error" badgeContent={recentTrades.length} max={99}>
                      <NotificationsIcon sx={{ mr: 0.5, fontSize: 18 }} />
                    </Badge>
                    <Box sx={{ ml: 0.5 }}>Recent Activity</Box>
                  </Box>
                } 
                id="activity-tab"
                aria-controls="activity-tabpanel"
              />
            </Tabs>
          </Box>
          
          <CardContent sx={{ p: 0 }}>
            <div
              role="tabpanel"
              hidden={tabValue !== 0 || tabValue !== 1}
              id={`items-tabpanel`}
              aria-labelledby={`items-tab`}
            >
              {(tabValue === 0 || tabValue === 1) && (
                <List disablePadding>
                  {getWatchlistItems().length === 0 ? (
                    <Box sx={{ p: 3, textAlign: 'center' }}>
                      <Typography color="text.secondary">
                        No {tabValue === 0 ? 'companies' : 'insiders'} in this watchlist
                      </Typography>
                      <Button 
                        variant="text" 
                        startIcon={<AddIcon />}
                        sx={{ mt: 1 }}
                        onClick={() => setAddDialogOpen(true)}
                      >
                        Add {tabValue === 0 ? 'Company' : 'Insider'}
                      </Button>
                    </Box>
                  ) : (
                    getWatchlistItems().slice(0, limit).map((item, index) => (
                      <React.Fragment key={item.id}>
                        <ListItem
                          sx={{
                            cursor: 'pointer',
                            '&:hover': { bgcolor: 'action.hover' },
                          }}
                        >
                          <ListItemIcon>
                            {tabValue === 0 ? (
                              <BusinessIcon color="primary" />
                            ) : (
                              <PersonIcon color="primary" />
                            )}
                          </ListItemIcon>
                          <ListItemText
                            primary={tabValue === 0 ? (
                              <Box display="flex" alignItems="center">
                                <Typography variant="body1" component="span">
                                  {item.ticker}
                                </Typography>
                                <Typography variant="body2" component="span" sx={{ ml: 1, color: 'text.secondary' }}>
                                  {item.name}
                                </Typography>
                              </Box>
                            ) : (
                              <Box display="flex" alignItems="center">
                                <Typography variant="body1" component="span">
                                  {item.name}
                                </Typography>
                                <Typography variant="body2" component="span" sx={{ ml: 1, color: 'text.secondary' }}>
                                  {item.title}
                                </Typography>
                              </Box>
                            )}
                            secondary={tabValue === 0 ? (
                              <Typography variant="body2" color="text.secondary">
                                {item.sector}
                              </Typography>
                            ) : (
                              <Typography variant="body2" color="text.secondary">
                                {item.company} ({item.ticker})
                              </Typography>
                            )}
                          />
                          <ListItemSecondaryAction>
                            <Tooltip title={`Remove from watchlist`}>
                              <IconButton 
                                edge="end" 
                                aria-label="remove" 
                                size="small"
                                onClick={() => handleRemoveItem(item.id, tabValue === 0 ? 'company' : 'insider')}
                              >
                                <DeleteIcon fontSize="small" />
                              </IconButton>
                            </Tooltip>
                          </ListItemSecondaryAction>
                        </ListItem>
                        {index < getWatchlistItems().length - 1 && <Divider variant="inset" component="li" />}
                      </React.Fragment>
                    ))
                  )}
                </List>
              )}
            </div>
            
            <div
              role="tabpanel"
              hidden={tabValue !== 2}
              id="activity-tabpanel"
              aria-labelledby="activity-tab"
            >
              {tabValue === 2 && (
                <List disablePadding>
                  {recentTrades.length === 0 ? (
                    <Box sx={{ p: 3, textAlign: 'center' }}>
                      <Typography color="text.secondary">
                        No recent activity for your watchlists
                      </Typography>
                    </Box>
                  ) : (
                    recentTrades.slice(0, limit).map((trade, index) => (
                      <React.Fragment key={trade.id}>
                        <ListItem
                          sx={{
                            cursor: 'pointer',
                            '&:hover': { bgcolor: 'action.hover' },
                          }}
                        >
                          <ListItemIcon>
                            {trade.transaction_type === 'BUY' ? (
                              <TrendingUpIcon color="success" />
                            ) : (
                              <TrendingDownIcon color="error" />
                            )}
                          </ListItemIcon>
                          <ListItemText
                            primary={
                              <Box display="flex" alignItems="center">
                                <Typography variant="body1" component="span">
                                  {trade.insider_name}
                                </Typography>
                                <Chip 
                                  label={trade.transaction_type} 
                                  size="small" 
                                  color={trade.transaction_type === 'BUY' ? 'success' : 'error'} 
                                  sx={{ ml: 1, height: 20 }} 
                                />
                              </Box>
                            }
                            secondary={
                              <>
                                <Typography variant="body2" component="span" color="text.secondary">
                                  {trade.company_name} ({trade.ticker}) • {format(new Date(trade.transaction_date), 'MMM d, yyyy')}
                                </Typography>
                                <Typography variant="body2" component="p" sx={{ mt: 0.5 }}>
                                  <strong>{formatCurrency(trade.total_value)}</strong> • {trade.shares_traded.toLocaleString()} shares at {formatCurrency(trade.share_price)}
                                </Typography>
                              </>
                            }
                          />
                        </ListItem>
                        {index < recentTrades.length - 1 && <Divider variant="inset" component="li" />}
                      </React.Fragment>
                    ))
                  )}
                </List>
              )}
            </div>
          </CardContent>
        </>
      )}
      
      {/* Dialog for create/edit/delete watchlist */}
      <Dialog open={dialogOpen} onClose={handleDialogClose}>
        {renderDialogContent()}
        <DialogActions>
          <Button onClick={handleDialogClose}>Cancel</Button>
          <Button 
            onClick={handleWatchlistSubmit} 
            color={dialogType === 'delete' ? 'error' : 'primary'}
            variant="contained"
          >
            {dialogType === 'create' ? 'Create' : dialogType === 'edit' ? 'Save' : 'Delete'}
          </Button>
        </DialogActions>
      </Dialog>
      
      {/* Snackbar for notifications */}
      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={handleSnackbarClose}
      >
        <Alert onClose={handleSnackbarClose} severity={snackbar.severity} sx={{ width: '100%' }}>
          {snackbar.message}
        </Alert>
      </Snackbar>
      
      {/* Dialog for adding companies/insiders to watchlist */}
      {selectedWatchlist && (
        <WatchlistAddDialog 
          open={addDialogOpen}
          onClose={() => setAddDialogOpen(false)}
          watchlistId={selectedWatchlist}
          watchlistName={watchlists.find(w => w.id === selectedWatchlist)?.name || ''}
          onItemAdded={(items, itemType) => {
            // Update the watchlist with the new items
            setWatchlists(prev => prev.map(w => {
              if (w.id === selectedWatchlist) {
                if (itemType === 'company') {
                  return { ...w, companies: [...w.companies, ...items] };
                } else {
                  return { ...w, insiders: [...w.insiders, ...items] };
                }
              }
              return w;
            }));
            
            setSnackbar({
              open: true,
              message: `Added ${items.length} ${itemType}${items.length > 1 ? 's' : ''} to watchlist`,
              severity: 'success',
            });
          }}
        />
      )}
    </Card>
  );
};

export default WatchlistWidget;
