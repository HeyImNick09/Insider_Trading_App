/**
 * AlertConfiguration.test.js
 * 
 * Automated tests for the AlertConfiguration component
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import AlertConfiguration from '../components/anomalies/AlertConfiguration';

describe('AlertConfiguration Component', () => {
  // Mock data for testing
  const mockAnomalyTypes = {
    PRICE_SPIKE: 'Unusual price movement',
    VOLUME_SURGE: 'Abnormal trading volume',
    VOLATILITY_CHANGE: 'Significant volatility shift',
    CORRELATION_BREAK: 'Correlation pattern break'
  };
  
  const mockSeverityLevels = {
    CRITICAL: { label: 'Critical', color: '#dc3545', badge: 'danger' },
    HIGH: { label: 'High', color: '#fd7e14', badge: 'warning' },
    MEDIUM: { label: 'Medium', color: '#ffc107', badge: 'warning' },
    LOW: { label: 'Low', color: '#0dcaf0', badge: 'info' }
  };
  
  const mockConfig = {
    enabledTypes: ['PRICE_SPIKE', 'VOLUME_SURGE'],
    minSeverity: 'MEDIUM',
    notificationMethod: 'both',
    autoRefresh: true,
    emailFrequency: 'immediate',
    soundEnabled: true,
    desktopNotifications: true,
    customSymbols: ['AAPL', 'MSFT']
  };
  
  const mockOnSave = jest.fn();
  const mockOnHide = jest.fn();
  
  beforeEach(() => {
    jest.clearAllMocks();
  });
  
  test('renders without crashing when show is true', () => {
    render(
      <AlertConfiguration 
        show={true}
        onHide={mockOnHide}
        config={mockConfig}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    expect(screen.getByText('Configure Anomaly Alerts')).toBeInTheDocument();
  });
  
  test('does not render when show is false', () => {
    render(
      <AlertConfiguration 
        show={false}
        onHide={mockOnHide}
        config={mockConfig}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    expect(screen.queryByText('Configure Anomaly Alerts')).not.toBeInTheDocument();
  });
  
  test('displays configuration options from provided config', () => {
    render(
      <AlertConfiguration 
        show={true}
        onHide={mockOnHide}
        config={mockConfig}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    // Check that minimum severity is set correctly
    const severitySelect = screen.getByLabelText(/Minimum Severity/i);
    expect(severitySelect.value).toBe('MEDIUM');
    
    // Check that notification method is set correctly
    const notificationMethodSelect = screen.getByLabelText(/Notification Method/i);
    expect(notificationMethodSelect.value).toBe('both');
    
    // Check that auto-refresh is enabled
    const autoRefreshSwitch = screen.getByLabelText(/Enable auto-refresh/i);
    expect(autoRefreshSwitch).toBeChecked();
    
    // Check that sound is enabled
    const soundSwitch = screen.getByLabelText(/Play sound for alerts/i);
    expect(soundSwitch).toBeChecked();
    
    // Check that desktop notifications are enabled
    const desktopNotificationsSwitch = screen.getByLabelText(/Show desktop notifications/i);
    expect(desktopNotificationsSwitch).toBeChecked();
    
    // Check that custom symbols are displayed
    expect(screen.getByText('AAPL')).toBeInTheDocument();
    expect(screen.getByText('MSFT')).toBeInTheDocument();
  });
  
  test('calls onHide when Cancel button is clicked', () => {
    render(
      <AlertConfiguration 
        show={true}
        onHide={mockOnHide}
        config={mockConfig}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    const cancelButton = screen.getByText('Cancel');
    fireEvent.click(cancelButton);
    
    expect(mockOnHide).toHaveBeenCalledTimes(1);
  });
  
  test('calls onSave with updated config when Save Configuration button is clicked', () => {
    render(
      <AlertConfiguration 
        show={true}
        onHide={mockOnHide}
        config={mockConfig}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    // Change minimum severity
    const severitySelect = screen.getByLabelText(/Minimum Severity/i);
    fireEvent.change(severitySelect, { target: { value: 'HIGH' } });
    
    // Change notification method
    const notificationMethodSelect = screen.getByLabelText(/Notification Method/i);
    fireEvent.change(notificationMethodSelect, { target: { value: 'popup' } });
    
    // Toggle auto-refresh off
    const autoRefreshSwitch = screen.getByLabelText(/Enable auto-refresh/i);
    fireEvent.click(autoRefreshSwitch);
    
    // Click Save Configuration button
    const saveButton = screen.getByText('Save Configuration');
    fireEvent.click(saveButton);
    
    // Check that onSave was called with the updated config
    expect(mockOnSave).toHaveBeenCalledTimes(1);
    expect(mockOnSave).toHaveBeenCalledWith(expect.objectContaining({
      minSeverity: 'HIGH',
      notificationMethod: 'popup',
      autoRefresh: false
    }));
  });
  
  test('allows adding custom symbols', () => {
    render(
      <AlertConfiguration 
        show={true}
        onHide={mockOnHide}
        config={mockConfig}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    // Enter a new symbol
    const symbolInput = screen.getByPlaceholderText(/Enter symbol/i);
    fireEvent.change(symbolInput, { target: { value: 'GOOGL' } });
    
    // Click Add Symbol button
    const addButton = screen.getByText('Add Symbol');
    fireEvent.click(addButton);
    
    // The new symbol should be displayed
    expect(screen.getByText('GOOGL')).toBeInTheDocument();
    
    // Save the configuration
    const saveButton = screen.getByText('Save Configuration');
    fireEvent.click(saveButton);
    
    // Check that onSave was called with the updated custom symbols
    expect(mockOnSave).toHaveBeenCalledWith(expect.objectContaining({
      customSymbols: expect.arrayContaining(['AAPL', 'MSFT', 'GOOGL'])
    }));
  });
  
  test('allows removing custom symbols', () => {
    render(
      <AlertConfiguration 
        show={true}
        onHide={mockOnHide}
        config={mockConfig}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    // Find and click the remove button (×) for AAPL
    const aaplBadge = screen.getByText('AAPL');
    const removeButton = aaplBadge.nextSibling;
    fireEvent.click(removeButton);
    
    // AAPL should no longer be displayed
    expect(screen.queryByText('AAPL')).not.toBeInTheDocument();
    
    // Save the configuration
    const saveButton = screen.getByText('Save Configuration');
    fireEvent.click(saveButton);
    
    // Check that onSave was called with the updated custom symbols
    expect(mockOnSave).toHaveBeenCalledWith(expect.objectContaining({
      customSymbols: ['MSFT']
    }));
  });
  
  test('allows selecting and deselecting anomaly types', () => {
    render(
      <AlertConfiguration 
        show={true}
        onHide={mockOnHide}
        config={mockConfig}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    // Find and click the switch for CORRELATION_BREAK
    const correlationBreakSwitch = screen.getByLabelText('Correlation pattern break');
    fireEvent.click(correlationBreakSwitch);
    
    // Find and click the switch for PRICE_SPIKE to deselect it
    const priceSpikeSwitch = screen.getByLabelText('Unusual price movement');
    fireEvent.click(priceSpikeSwitch);
    
    // Save the configuration
    const saveButton = screen.getByText('Save Configuration');
    fireEvent.click(saveButton);
    
    // Check that onSave was called with the updated enabled types
    expect(mockOnSave).toHaveBeenCalledWith(expect.objectContaining({
      enabledTypes: ['VOLUME_SURGE', 'CORRELATION_BREAK']
    }));
  });
  
  test('Select All button enables all anomaly types', () => {
    render(
      <AlertConfiguration 
        show={true}
        onHide={mockOnHide}
        config={{ ...mockConfig, enabledTypes: [] }}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    // Click Select All button
    const selectAllButton = screen.getByText('Select All');
    fireEvent.click(selectAllButton);
    
    // Save the configuration
    const saveButton = screen.getByText('Save Configuration');
    fireEvent.click(saveButton);
    
    // Check that onSave was called with all types enabled
    expect(mockOnSave).toHaveBeenCalledWith(expect.objectContaining({
      enabledTypes: Object.keys(mockAnomalyTypes)
    }));
  });
  
  test('Deselect All button disables all anomaly types', () => {
    render(
      <AlertConfiguration 
        show={true}
        onHide={mockOnHide}
        config={{ ...mockConfig, enabledTypes: Object.keys(mockAnomalyTypes) }}
        onSave={mockOnSave}
        anomalyTypes={mockAnomalyTypes}
        severityLevels={mockSeverityLevels}
      />
    );
    
    // Click Deselect All button
    const deselectAllButton = screen.getByText('Deselect All');
    fireEvent.click(deselectAllButton);
    
    // Save the configuration
    const saveButton = screen.getByText('Save Configuration');
    fireEvent.click(saveButton);
    
    // Check that onSave was called with no types enabled
    expect(mockOnSave).toHaveBeenCalledWith(expect.objectContaining({
      enabledTypes: []
    }));
  });
});
