import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  FormControl,
  FormControlLabel,
  FormGroup,
  Switch,
  Slider,
  InputLabel,
  Select,
  MenuItem,
  Button,
  Divider,
  TextField,
  CircularProgress,
  Alert,
  Snackbar,
  Chip,
  Paper,
} from '@mui/material';
import {
  Save as SaveIcon,
  Refresh as RefreshIcon,
  NotificationsActive as NotificationsActiveIcon,
  Email as EmailIcon,
  AttachMoney as AttachMoneyIcon,
} from '@mui/icons-material';
import axios from 'axios';

const AlertSettings = () => {
  const [settings, setSettings] = useState({
    enable_notifications: true,
    enable_email_alerts: false,
    min_trade_value: 1000000, // $1M default
    sectors_of_interest: [],
    companies_of_interest: [],
    email_frequency: 'immediate',
  });
  
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [availableSectors, setAvailableSectors] = useState([]);
  const [availableCompanies, setAvailableCompanies] = useState([]);

  // Fetch user alert settings
  useEffect(() => {
    const fetchSettings = async () => {
      try {
        setLoading(true);
        const response = await axios.get('/api/v1/notifications/alert-settings');
        if (response.data) {
          setSettings(response.data);
        }
        
        // Fetch available sectors and companies for selection
        const sectorsResponse = await axios.get('/api/v1/analytics/sectors');
        setAvailableSectors(sectorsResponse.data.sectors || []);
        
        const companiesResponse = await axios.get('/api/v1/analytics/companies');
        setAvailableCompanies(companiesResponse.data.companies || []);
        
        setError(null);
      } catch (err) {
        setError('Failed to load alert settings. Please try again later.');
        console.error('Error fetching alert settings:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchSettings();
  }, []);

  const handleChange = (event) => {
    const { name, value, checked } = event.target;
    setSettings({
      ...settings,
      [name]: event.target.type === 'checkbox' ? checked : value,
    });
  };

  const handleSliderChange = (event, newValue) => {
    setSettings({
      ...settings,
      min_trade_value: newValue,
    });
  };

  const handleSectorChange = (event) => {
    setSettings({
      ...settings,
      sectors_of_interest: event.target.value,
    });
  };

  const handleCompanyChange = (event) => {
    setSettings({
      ...settings,
      companies_of_interest: event.target.value,
    });
  };

  const handleSave = async () => {
    try {
      setSaving(true);
      await axios.put('/api/v1/notifications/alert-settings', settings);
      setSuccess(true);
      setError(null);
    } catch (err) {
      setError('Failed to save alert settings. Please try again.');
      console.error('Error saving alert settings:', err);
    } finally {
      setSaving(false);
    }
  };

  const handleSnackbarClose = () => {
    setSuccess(false);
  };

  const formatCurrency = (value) => {
    if (value >= 1000000) {
      return `$${(value / 1000000).toFixed(1)}M`;
    } else if (value >= 1000) {
      return `$${(value / 1000).toFixed(1)}K`;
    }
    return `$${value}`;
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        Alert Settings
      </Typography>
      
      <Typography variant="body1" color="text.secondary" paragraph>
        Configure your notification preferences for insider trading alerts. Choose which trades you want to be notified about and how you want to receive alerts.
      </Typography>
      
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}
      
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Notification Preferences
              </Typography>
              <Divider sx={{ mb: 2 }} />
              
              <FormGroup>
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enable_notifications}
                      onChange={handleChange}
                      name="enable_notifications"
                      color="primary"
                    />
                  }
                  label="Enable Browser Notifications"
                />
                
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enable_email_alerts}
                      onChange={handleChange}
                      name="enable_email_alerts"
                      color="primary"
                    />
                  }
                  label="Enable Email Alerts"
                />
              </FormGroup>
              
              {settings.enable_email_alerts && (
                <Box sx={{ mt: 2 }}>
                  <FormControl fullWidth sx={{ mb: 2 }}>
                    <InputLabel>Email Frequency</InputLabel>
                    <Select
                      value={settings.email_frequency}
                      label="Email Frequency"
                      name="email_frequency"
                      onChange={handleChange}
                    >
                      <MenuItem value="immediate">Immediate</MenuItem>
                      <MenuItem value="daily">Daily Digest</MenuItem>
                      <MenuItem value="weekly">Weekly Summary</MenuItem>
                    </Select>
                  </FormControl>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Trade Value Threshold
              </Typography>
              <Divider sx={{ mb: 2 }} />
              
              <Box sx={{ px: 2 }}>
                <Typography gutterBottom>
                  Minimum Trade Value: <strong>{formatCurrency(settings.min_trade_value)}</strong>
                </Typography>
                <Slider
                  value={settings.min_trade_value}
                  onChange={handleSliderChange}
                  aria-labelledby="trade-value-slider"
                  min={100000}
                  max={10000000}
                  step={100000}
                  valueLabelDisplay="auto"
                  valueLabelFormat={formatCurrency}
                  marks={[
                    { value: 100000, label: '$100K' },
                    { value: 1000000, label: '$1M' },
                    { value: 5000000, label: '$5M' },
                    { value: 10000000, label: '$10M' },
                  ]}
                />
              </Box>
              
              <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
                You will only receive notifications for insider trades above this value threshold.
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Filter Preferences
              </Typography>
              <Divider sx={{ mb: 2 }} />
              
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <FormControl fullWidth>
                    <InputLabel>Sectors of Interest</InputLabel>
                    <Select
                      multiple
                      value={settings.sectors_of_interest}
                      onChange={handleSectorChange}
                      label="Sectors of Interest"
                      renderValue={(selected) => (
                        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                          {selected.map((value) => (
                            <Chip key={value} label={value} />
                          ))}
                        </Box>
                      )}
                    >
                      {availableSectors.map((sector) => (
                        <MenuItem key={sector} value={sector}>
                          {sector}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
                
                <Grid item xs={12} md={6}>
                  <FormControl fullWidth>
                    <InputLabel>Companies of Interest</InputLabel>
                    <Select
                      multiple
                      value={settings.companies_of_interest}
                      onChange={handleCompanyChange}
                      label="Companies of Interest"
                      renderValue={(selected) => (
                        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                          {selected.map((value) => (
                            <Chip key={value} label={value} />
                          ))}
                        </Box>
                      )}
                    >
                      {availableCompanies.map((company) => (
                        <MenuItem key={company.symbol} value={company.symbol}>
                          {company.name} ({company.symbol})
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
              </Grid>
              
              <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
                Leave selections empty to receive notifications for all sectors and companies.
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
      
      <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end' }}>
        <Button
          variant="outlined"
          startIcon={<RefreshIcon />}
          sx={{ mr: 2 }}
          onClick={() => window.location.reload()}
        >
          Reset
        </Button>
        <Button
          variant="contained"
          startIcon={<SaveIcon />}
          onClick={handleSave}
          disabled={saving}
        >
          {saving ? 'Saving...' : 'Save Settings'}
        </Button>
      </Box>
      
      <Snackbar
        open={success}
        autoHideDuration={6000}
        onClose={handleSnackbarClose}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert onClose={handleSnackbarClose} severity="success" sx={{ width: '100%' }}>
          Alert settings saved successfully!
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default AlertSettings;
