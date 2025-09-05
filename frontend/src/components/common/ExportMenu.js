import React, { useState } from 'react';
import {
  Menu,
  MenuItem,
  ListItemIcon,
  ListItemText,
  Button,
  IconButton,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  FormControl,
  FormControlLabel,
  Checkbox,
  RadioGroup,
  Radio,
  Typography,
  Box,
  CircularProgress,
} from '@mui/material';
import {
  Download as DownloadIcon,
  Description as DescriptionIcon,
  TableChart as TableChartIcon,
  PictureAsPdf as PdfIcon,
  Image as ImageIcon,
  Settings as SettingsIcon,
} from '@mui/icons-material';
import exportService from '../../utils/exportService';

/**
 * ExportMenu component for exporting data in various formats
 * 
 * @param {Object} props
 * @param {Array} props.data - Data to export
 * @param {string} props.filename - Base filename for exported files
 * @param {Object} props.chartRef - Reference to chart component (optional)
 * @param {string} props.title - Title for exports (PDF, etc.)
 * @param {Object} props.options - Additional export options
 * @param {string} props.buttonLabel - Label for the export button
 * @param {string} props.buttonVariant - MUI button variant
 * @param {string} props.buttonColor - MUI button color
 * @param {boolean} props.iconButton - Use icon button instead of regular button
 * @param {function} props.onExportStart - Callback when export starts
 * @param {function} props.onExportComplete - Callback when export completes
 * @param {function} props.onExportError - Callback when export fails
 */
const ExportMenu = ({
  data,
  filename = 'export',
  chartRef = null,
  title = 'Data Export',
  options = {},
  buttonLabel = 'Export',
  buttonVariant = 'contained',
  buttonColor = 'primary',
  iconButton = false,
  onExportStart = () => {},
  onExportComplete = () => {},
  onExportError = () => {},
}) => {
  const [anchorEl, setAnchorEl] = useState(null);
  const [showSettings, setShowSettings] = useState(false);
  const [exportSettings, setExportSettings] = useState({
    format: 'csv',
    includeHeaders: true,
    formatDates: true,
    formatCurrency: true,
  });
  const [exporting, setExporting] = useState(false);

  const handleClick = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleClose = () => {
    setAnchorEl(null);
  };

  const handleSettingsOpen = () => {
    handleClose();
    setShowSettings(true);
  };

  const handleSettingsClose = () => {
    setShowSettings(false);
  };

  const handleSettingsChange = (event) => {
    const { name, value, checked } = event.target;
    setExportSettings({
      ...exportSettings,
      [name]: value !== undefined ? value : checked,
    });
  };

  const handleExport = async (format) => {
    if (!data || data.length === 0) {
      onExportError('No data to export');
      return;
    }

    handleClose();
    setExporting(true);
    onExportStart(format);

    try {
      // Format data for export based on settings
      const formattedData = exportService.formatDataForExport(data, {
        dateFields: exportSettings.formatDates ? options.dateFields || [] : [],
        currencyFields: exportSettings.formatCurrency ? options.currencyFields || [] : [],
        excludeFields: options.excludeFields || [],
        renameFields: options.renameFields || {},
      });

      let success = false;

      switch (format) {
        case 'csv':
          success = exportService.exportToCSV(formattedData, filename);
          break;
        case 'excel':
          success = exportService.exportToExcel(formattedData, filename);
          break;
        case 'pdf':
          success = exportService.exportToPDF(formattedData, filename, title);
          break;
        case 'image':
          if (chartRef) {
            success = exportService.exportChartAsImage(chartRef, filename);
          } else {
            onExportError('No chart reference provided for image export');
          }
          break;
        default:
          onExportError(`Unsupported export format: ${format}`);
      }

      if (success) {
        onExportComplete(format, formattedData);
      }
    } catch (error) {
      console.error('Export error:', error);
      onExportError(`Failed to export as ${format}: ${error.message}`);
    } finally {
      setExporting(false);
    }
  };

  const renderButton = () => {
    if (iconButton) {
      return (
        <Tooltip title={buttonLabel || 'Export'}>
          <IconButton
            color={buttonColor}
            onClick={handleClick}
            disabled={exporting}
          >
            {exporting ? <CircularProgress size={24} /> : <DownloadIcon />}
          </IconButton>
        </Tooltip>
      );
    }

    return (
      <Button
        variant={buttonVariant}
        color={buttonColor}
        onClick={handleClick}
        startIcon={exporting ? <CircularProgress size={20} /> : <DownloadIcon />}
        disabled={exporting}
      >
        {buttonLabel}
      </Button>
    );
  };

  return (
    <>
      {renderButton()}

      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleClose}
      >
        <MenuItem onClick={() => handleExport('csv')}>
          <ListItemIcon>
            <DescriptionIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>Export as CSV</ListItemText>
        </MenuItem>
        
        <MenuItem onClick={() => handleExport('excel')}>
          <ListItemIcon>
            <TableChartIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>Export as Excel</ListItemText>
        </MenuItem>
        
        <MenuItem onClick={() => handleExport('pdf')}>
          <ListItemIcon>
            <PdfIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>Export as PDF</ListItemText>
        </MenuItem>
        
        {chartRef && (
          <MenuItem onClick={() => handleExport('image')}>
            <ListItemIcon>
              <ImageIcon fontSize="small" />
            </ListItemIcon>
            <ListItemText>Export Chart as Image</ListItemText>
          </MenuItem>
        )}
        
        <MenuItem onClick={handleSettingsOpen}>
          <ListItemIcon>
            <SettingsIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>Export Settings</ListItemText>
        </MenuItem>
      </Menu>

      <Dialog open={showSettings} onClose={handleSettingsClose}>
        <DialogTitle>Export Settings</DialogTitle>
        <DialogContent>
          <Box sx={{ minWidth: 300, pt: 1 }}>
            <Typography variant="subtitle2" gutterBottom>
              Default Format
            </Typography>
            <FormControl component="fieldset">
              <RadioGroup
                name="format"
                value={exportSettings.format}
                onChange={handleSettingsChange}
              >
                <FormControlLabel value="csv" control={<Radio />} label="CSV" />
                <FormControlLabel value="excel" control={<Radio />} label="Excel" />
                <FormControlLabel value="pdf" control={<Radio />} label="PDF" />
              </RadioGroup>
            </FormControl>

            <Typography variant="subtitle2" sx={{ mt: 2 }} gutterBottom>
              Options
            </Typography>
            <FormControlLabel
              control={
                <Checkbox
                  checked={exportSettings.includeHeaders}
                  onChange={handleSettingsChange}
                  name="includeHeaders"
                />
              }
              label="Include Headers"
            />
            <FormControlLabel
              control={
                <Checkbox
                  checked={exportSettings.formatDates}
                  onChange={handleSettingsChange}
                  name="formatDates"
                />
              }
              label="Format Dates"
            />
            <FormControlLabel
              control={
                <Checkbox
                  checked={exportSettings.formatCurrency}
                  onChange={handleSettingsChange}
                  name="formatCurrency"
                />
              }
              label="Format Currency Values"
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleSettingsClose}>Cancel</Button>
          <Button onClick={handleSettingsClose} color="primary">
            Apply
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
};

export default ExportMenu;
