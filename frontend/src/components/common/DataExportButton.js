import React from 'react';
import { Button, Typography, Box } from '@mui/material';
import { Download as DownloadIcon } from '@mui/icons-material';
import ExportMenu from './ExportMenu';

/**
 * DataExportButton - A reusable button component for exporting data
 * 
 * @param {Object} props
 * @param {Array} props.data - Data to export
 * @param {string} props.filename - Base filename for exports
 * @param {string} props.title - Title for exports
 * @param {Object} props.options - Export options
 * @param {string} props.label - Button label
 * @param {boolean} props.showCount - Whether to show data count
 * @param {boolean} props.disabled - Whether button is disabled
 * @param {string} props.variant - Button variant
 * @param {string} props.color - Button color
 * @param {boolean} props.iconOnly - Show only icon without text
 * @param {Object} props.sx - Additional MUI styling
 */
const DataExportButton = ({
  data = [],
  filename = 'export',
  title = 'Data Export',
  options = {},
  label = 'Export Data',
  showCount = true,
  disabled = false,
  variant = 'contained',
  color = 'primary',
  iconOnly = false,
  sx = {}
}) => {
  // Default options for formatting data
  const defaultOptions = {
    dateFields: ['date', 'filingDate', 'transactionDate', 'createdAt', 'updatedAt'],
    currencyFields: ['value', 'price', 'amount', 'total'],
    excludeFields: ['id', '_id', 'userId', 'createdBy', 'updatedBy'],
  };
  
  const mergedOptions = { ...defaultOptions, ...options };
  
  return (
    <Box sx={{ display: 'flex', alignItems: 'center', ...sx }}>
      {showCount && data.length > 0 && (
        <Typography 
          variant="body2" 
          color="text.secondary" 
          sx={{ mr: 1 }}
        >
          {data.length} {data.length === 1 ? 'record' : 'records'}
        </Typography>
      )}
      
      <ExportMenu
        data={data}
        filename={filename}
        title={title}
        options={mergedOptions}
        buttonLabel={iconOnly ? '' : label}
        buttonVariant={variant}
        buttonColor={color}
        iconButton={iconOnly}
        disabled={disabled || data.length === 0}
      />
    </Box>
  );
};

export default DataExportButton;
