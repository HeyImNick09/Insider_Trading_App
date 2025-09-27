/**
 * AlertNotification.test.js
 * 
 * Automated tests for the AlertNotification component
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import AlertNotification from '../components/anomalies/AlertNotification';
import mockAnomalies from '../mocks/anomaliesData';

// Mock the formatRelativeTime function (internal to the component)
jest.mock('date-fns', () => ({
  format: jest.fn(() => 'mocked time'),
}));

describe('AlertNotification Component', () => {
  const mockOnDismiss = jest.fn();
  const mockOnSnooze = jest.fn();
  const mockOnAction = jest.fn();
  
  // Sample notifications for testing
  const notifications = [
    {
      id: 'notification-1',
      severity: 'CRITICAL',
      symbol: 'AAPL',
      title: 'Critical Alert for AAPL',
      description: 'Unusual price movement detected',
      timestamp: new Date().toISOString(),
      potentialImpact: 'May lead to short-term volatility',
      actionUrl: '/analysis/AAPL'
    },
    {
      id: 'notification-2',
      severity: 'HIGH',
      symbol: 'MSFT',
      title: 'High Alert for MSFT',
      description: 'Volume surge detected',
      timestamp: new Date().toISOString(),
      potentialImpact: 'Potential for gap in next trading session',
      actionUrl: null
    }
  ];
  
  beforeEach(() => {
    jest.clearAllMocks();
  });
  
  test('renders without crashing', () => {
    render(
      <AlertNotification 
        notifications={[]} 
        onDismiss={mockOnDismiss}
        onSnooze={mockOnSnooze}
        onAction={mockOnAction}
      />
    );
    
    // Component should render without errors
    expect(document.querySelector('.anomaly-notification-container')).toBeInTheDocument();
  });
  
  test('displays notifications when provided', () => {
    render(
      <AlertNotification 
        notifications={notifications} 
        onDismiss={mockOnDismiss}
        onSnooze={mockOnSnooze}
        onAction={mockOnAction}
      />
    );
    
    // Check that each notification is displayed
    expect(screen.getByText('Critical Alert for AAPL')).toBeInTheDocument();
    expect(screen.getByText('High Alert for MSFT')).toBeInTheDocument();
    expect(screen.getByText('Unusual price movement detected')).toBeInTheDocument();
    expect(screen.getByText('Volume surge detected')).toBeInTheDocument();
  });
  
  test('calls onDismiss when close button is clicked', () => {
    render(
      <AlertNotification 
        notifications={notifications} 
        onDismiss={mockOnDismiss}
        onSnooze={mockOnSnooze}
        onAction={mockOnAction}
      />
    );
    
    // Find and click the close button of the first notification
    const closeButtons = document.querySelectorAll('.btn-close');
    fireEvent.click(closeButtons[0]);
    
    // onDismiss should be called with the notification ID
    expect(mockOnDismiss).toHaveBeenCalledWith('notification-1');
  });
  
  test('shows snooze options when Snooze button is clicked', () => {
    render(
      <AlertNotification 
        notifications={notifications} 
        onDismiss={mockOnDismiss}
        onSnooze={mockOnSnooze}
        onAction={mockOnAction}
      />
    );
    
    // Find and click the Snooze button of the first notification
    const snoozeButton = screen.getAllByText('Snooze')[0];
    fireEvent.click(snoozeButton);
    
    // Snooze options should be displayed
    expect(screen.getByText('5m')).toBeInTheDocument();
    expect(screen.getByText('15m')).toBeInTheDocument();
    expect(screen.getByText('30m')).toBeInTheDocument();
    expect(screen.getByText('60m')).toBeInTheDocument();
    expect(screen.getByText('Today')).toBeInTheDocument();
  });
  
  test('calls onSnooze when a snooze option is clicked', () => {
    render(
      <AlertNotification 
        notifications={notifications} 
        onDismiss={mockOnDismiss}
        onSnooze={mockOnSnooze}
        onAction={mockOnAction}
      />
    );
    
    // Find and click the Snooze button of the first notification
    const snoozeButton = screen.getAllByText('Snooze')[0];
    fireEvent.click(snoozeButton);
    
    // Find and click a snooze option
    const snoozeOption = screen.getByText('15m');
    fireEvent.click(snoozeOption);
    
    // onSnooze should be called with the notification ID and duration
    expect(mockOnSnooze).toHaveBeenCalledWith('notification-1', 15);
  });
  
  test('calls onAction when Take Action button is clicked', () => {
    render(
      <AlertNotification 
        notifications={notifications} 
        onDismiss={mockOnDismiss}
        onSnooze={mockOnSnooze}
        onAction={mockOnAction}
      />
    );
    
    // Find and click the Take Action button of the first notification
    const actionButton = screen.getByText('Take Action');
    fireEvent.click(actionButton);
    
    // onAction should be called with the notification
    expect(mockOnAction).toHaveBeenCalledWith(notifications[0]);
  });
  
  test('limits the number of notifications to maxNotifications', () => {
    // Create more notifications than the max
    const manyNotifications = Array.from({ length: 10 }, (_, i) => ({
      ...mockAnomalies[i % mockAnomalies.length],
      id: `notification-${i + 1}`,
      title: `Notification ${i + 1}`
    }));
    
    render(
      <AlertNotification 
        notifications={manyNotifications} 
        onDismiss={mockOnDismiss}
        onSnooze={mockOnSnooze}
        onAction={mockOnAction}
        maxNotifications={3}
      />
    );
    
    // Only the first 3 notifications should be displayed
    expect(screen.getByText('Notification 1')).toBeInTheDocument();
    expect(screen.getByText('Notification 2')).toBeInTheDocument();
    expect(screen.getByText('Notification 3')).toBeInTheDocument();
    expect(screen.queryByText('Notification 4')).not.toBeInTheDocument();
  });
  
  test('displays different badge colors based on severity', () => {
    render(
      <AlertNotification 
        notifications={notifications} 
        onDismiss={mockOnDismiss}
        onSnooze={mockOnSnooze}
        onAction={mockOnAction}
      />
    );
    
    // Check that severity badges have the correct classes
    const criticalBadge = screen.getByText('CRITICAL');
    const highBadge = screen.getByText('HIGH');
    
    expect(criticalBadge).toHaveClass('bg-danger');
    expect(highBadge).toHaveClass('bg-warning');
  });
});
