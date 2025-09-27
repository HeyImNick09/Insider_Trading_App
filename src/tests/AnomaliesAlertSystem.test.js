/**
 * AnomaliesAlertSystem.test.js
 * 
 * Automated tests for the AnomaliesAlertSystem component
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import AnomaliesAlertSystem from '../components/anomalies/AnomaliesAlertSystem';
import mockAnomalies from '../mocks/anomaliesData';

// Mock the formatDistanceToNow function
jest.mock('date-fns', () => ({
  formatDistanceToNow: jest.fn(() => '5 minutes ago'),
}));

describe('AnomaliesAlertSystem Component', () => {
  const mockOnRefresh = jest.fn();
  const mockOnConfigChange = jest.fn();
  
  beforeEach(() => {
    jest.clearAllMocks();
  });
  
  test('renders without crashing', () => {
    render(
      <AnomaliesAlertSystem 
        anomalies={[]} 
        loading={false} 
        error={null}
        onRefresh={mockOnRefresh}
        onConfigChange={mockOnConfigChange}
      />
    );
    
    expect(screen.getByText('Market Anomalies')).toBeInTheDocument();
  });
  
  test('displays loading spinner when loading is true', () => {
    render(
      <AnomaliesAlertSystem 
        anomalies={[]} 
        loading={true} 
        error={null}
        onRefresh={mockOnRefresh}
        onConfigChange={mockOnConfigChange}
      />
    );
    
    expect(screen.getByText('Loading...')).toBeInTheDocument();
  });
  
  test('displays error message when error is provided', () => {
    const errorMessage = 'Failed to load anomalies';
    
    render(
      <AnomaliesAlertSystem 
        anomalies={[]} 
        loading={false} 
        error={errorMessage}
        onRefresh={mockOnRefresh}
        onConfigChange={mockOnConfigChange}
      />
    );
    
    expect(screen.getByText(errorMessage)).toBeInTheDocument();
  });
  
  test('displays "No anomalies found" message when no anomalies are provided', () => {
    render(
      <AnomaliesAlertSystem 
        anomalies={[]} 
        loading={false} 
        error={null}
        onRefresh={mockOnRefresh}
        onConfigChange={mockOnConfigChange}
      />
    );
    
    expect(screen.getByText('No anomalies found matching your criteria.')).toBeInTheDocument();
  });
  
  test('displays anomalies when provided', () => {
    const testAnomalies = mockAnomalies.slice(0, 3);
    
    render(
      <AnomaliesAlertSystem 
        anomalies={testAnomalies} 
        loading={false} 
        error={null}
        onRefresh={mockOnRefresh}
        onConfigChange={mockOnConfigChange}
      />
    );
    
    // Check that each anomaly is displayed
    testAnomalies.forEach(anomaly => {
      expect(screen.getByText(anomaly.symbol)).toBeInTheDocument();
      expect(screen.getByText(anomaly.description)).toBeInTheDocument();
    });
  });
  
  test('calls onRefresh when refresh button is clicked', () => {
    render(
      <AnomaliesAlertSystem 
        anomalies={[]} 
        loading={false} 
        error={null}
        onRefresh={mockOnRefresh}
        onConfigChange={mockOnConfigChange}
      />
    );
    
    const refreshButton = screen.getByText('Refresh');
    fireEvent.click(refreshButton);
    
    expect(mockOnRefresh).toHaveBeenCalledTimes(1);
  });
  
  test('opens configuration modal when Configure Alerts button is clicked', () => {
    render(
      <AnomaliesAlertSystem 
        anomalies={[]} 
        loading={false} 
        error={null}
        onRefresh={mockOnRefresh}
        onConfigChange={mockOnConfigChange}
      />
    );
    
    const configButton = screen.getByText('Configure Alerts');
    fireEvent.click(configButton);
    
    // The modal should be rendered with its title
    expect(screen.getByText('Configure Anomaly Alerts')).toBeInTheDocument();
  });
  
  test('filters anomalies by severity when severity filter is applied', () => {
    const testAnomalies = [
      { ...mockAnomalies[0], severity: 'CRITICAL', symbol: 'AAPL' },
      { ...mockAnomalies[1], severity: 'HIGH', symbol: 'MSFT' },
      { ...mockAnomalies[2], severity: 'MEDIUM', symbol: 'GOOGL' },
      { ...mockAnomalies[3], severity: 'LOW', symbol: 'AMZN' },
    ];
    
    const { rerender } = render(
      <AnomaliesAlertSystem 
        anomalies={testAnomalies} 
        loading={false} 
        error={null}
        onRefresh={mockOnRefresh}
        onConfigChange={mockOnConfigChange}
      />
    );
    
    // Initially all anomalies should be visible
    expect(screen.getByText('AAPL')).toBeInTheDocument();
    expect(screen.getByText('MSFT')).toBeInTheDocument();
    expect(screen.getByText('GOOGL')).toBeInTheDocument();
    expect(screen.getByText('AMZN')).toBeInTheDocument();
    
    // Find and click on the Critical severity badge of the first anomaly
    const criticalBadge = screen.getAllByText('Critical')[0];
    fireEvent.click(criticalBadge);
    
    // Now only the CRITICAL anomaly should be visible
    expect(screen.getByText('AAPL')).toBeInTheDocument();
    expect(screen.queryByText('MSFT')).not.toBeInTheDocument();
    expect(screen.queryByText('GOOGL')).not.toBeInTheDocument();
    expect(screen.queryByText('AMZN')).not.toBeInTheDocument();
  });
});
