import React, { useState } from 'react';
import { 
  Box, 
  Button, 
  Typography, 
  Container, 
  FormControl, 
  InputLabel, 
  Select, 
  MenuItem, 
  Paper,
  Grid,
  Divider
} from '@mui/material';
import { deviceBreakpoints, ResponsiveInfo } from '../utils/responsiveTest';
import { useTheme } from '@mui/material/styles';
import useMediaQuery from '@mui/material/useMediaQuery';

/**
 * ResponsiveTester Component
 * 
 * A utility component for testing responsive design across different screen sizes.
 * It provides a way to preview how components render at various breakpoints.
 */
const ResponsiveTester = ({ children }) => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));
  const isTablet = useMediaQuery(theme.breakpoints.between('sm', 'md'));
  
  const [selectedDevice, setSelectedDevice] = useState('current');
  const [previewRef, setPreviewRef] = useState(null);

  // Apply selected device dimensions to preview container
  const handleDeviceChange = (event) => {
    const deviceKey = event.target.value;
    setSelectedDevice(deviceKey);
    
    if (deviceKey === 'current') {
      // Reset to natural size
      if (previewRef) {
        previewRef.style.width = '100%';
        previewRef.style.height = 'auto';
        previewRef.style.border = 'none';
        
        // Remove any device label
        const label = previewRef.querySelector('.device-label');
        if (label) {
          previewRef.removeChild(label);
        }
      }
    } else {
      const device = deviceBreakpoints[deviceKey];
      if (previewRef && device) {
        // Set container to device dimensions
        previewRef.style.width = `${device.width}px`;
        previewRef.style.height = `${device.height}px`;
        previewRef.style.overflow = 'auto';
        previewRef.style.resize = 'both';
        previewRef.style.border = '2px dashed #ccc';
        previewRef.style.margin = '0 auto';
        
        // Add or update device label
        let label = previewRef.querySelector('.device-label');
        if (!label) {
          label = document.createElement('div');
          label.className = 'device-label';
          label.style.position = 'absolute';
          label.style.top = '0';
          label.style.left = '0';
          label.style.background = 'rgba(0,0,0,0.7)';
          label.style.color = 'white';
          label.style.padding = '5px';
          label.style.fontSize = '12px';
          label.style.zIndex = '9999';
          previewRef.appendChild(label);
        }
        
        label.textContent = `${device.name} (${device.width}x${device.height})`;
      }
    }
  };

  // Get current device type
  const getCurrentDeviceType = () => {
    if (isMobile) return 'Mobile';
    if (isTablet) return 'Tablet';
    return 'Desktop';
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3, mb: 4 }}>
        <Typography variant="h4" gutterBottom>
          Responsive Design Tester
        </Typography>
        
        <Typography variant="body1" paragraph>
          Current device type: <strong>{getCurrentDeviceType()}</strong> (Width: {window.innerWidth}px)
        </Typography>
        
        <Grid container spacing={2} alignItems="center" sx={{ mb: 3 }}>
          <Grid item xs={12} sm={6} md={4}>
            <FormControl fullWidth>
              <InputLabel id="device-select-label">Preview Device</InputLabel>
              <Select
                labelId="device-select-label"
                value={selectedDevice}
                label="Preview Device"
                onChange={handleDeviceChange}
              >
                <MenuItem value="current">Current Size (Natural)</MenuItem>
                <Divider />
                <MenuItem disabled>
                  <Typography variant="caption">Mobile Devices</Typography>
                </MenuItem>
                <MenuItem value="mobileSmall">{deviceBreakpoints.mobileSmall.name}</MenuItem>
                <MenuItem value="mobileMedium">{deviceBreakpoints.mobileMedium.name}</MenuItem>
                <MenuItem value="mobileLarge">{deviceBreakpoints.mobileLarge.name}</MenuItem>
                <Divider />
                <MenuItem disabled>
                  <Typography variant="caption">Tablets</Typography>
                </MenuItem>
                <MenuItem value="tabletSmall">{deviceBreakpoints.tabletSmall.name}</MenuItem>
                <MenuItem value="tabletLarge">{deviceBreakpoints.tabletLarge.name}</MenuItem>
                <Divider />
                <MenuItem disabled>
                  <Typography variant="caption">Desktops</Typography>
                </MenuItem>
                <MenuItem value="laptopSmall">{deviceBreakpoints.laptopSmall.name}</MenuItem>
                <MenuItem value="laptopLarge">{deviceBreakpoints.laptopLarge.name}</MenuItem>
                <MenuItem value="desktop">{deviceBreakpoints.desktop.name}</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          
          <Grid item xs={12} sm={6} md={8}>
            <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
              <Button 
                variant="outlined" 
                onClick={() => handleDeviceChange({ target: { value: 'mobileSmall' } })}
              >
                Mobile Small
              </Button>
              <Button 
                variant="outlined" 
                onClick={() => handleDeviceChange({ target: { value: 'mobileMedium' } })}
              >
                Mobile Medium
              </Button>
              <Button 
                variant="outlined" 
                onClick={() => handleDeviceChange({ target: { value: 'tabletSmall' } })}
              >
                Tablet
              </Button>
              <Button 
                variant="outlined" 
                onClick={() => handleDeviceChange({ target: { value: 'laptopSmall' } })}
              >
                Desktop
              </Button>
              <Button 
                variant="outlined" 
                onClick={() => handleDeviceChange({ target: { value: 'current' } })}
              >
                Reset
              </Button>
            </Box>
          </Grid>
        </Grid>
        
        <Typography variant="body2" color="text.secondary" paragraph>
          The preview container below will simulate the selected device dimensions. 
          You can also resize it manually by dragging the bottom-right corner.
        </Typography>
      </Paper>
      
      {/* Preview container */}
      <Box 
        ref={setPreviewRef} 
        sx={{ 
          position: 'relative',
          width: '100%',
          minHeight: '500px',
          border: selectedDevice === 'current' ? 'none' : '2px dashed #ccc',
          overflow: 'auto',
          resize: selectedDevice === 'current' ? 'none' : 'both',
          transition: 'width 0.3s, height 0.3s',
          mb: 4
        }}
      >
        {children}
      </Box>
      
      <ResponsiveInfo />
    </Container>
  );
};

export default ResponsiveTester;
