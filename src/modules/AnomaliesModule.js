/**
 * AnomaliesModule.js
 * 
 * Integrates all anomalies components and provides a unified interface
 * for the main application. This module handles the coordination between
 * the UI components and the API service.
 */

import React, { useState, useEffect, useCallback } from 'react';
import { Container, Row, Col, Tab, Nav, Alert } from 'react-bootstrap';
import AnomaliesAlertSystem from '../components/anomalies/AnomaliesAlertSystem';
import AlertNotification from '../components/anomalies/AlertNotification';
import anomaliesApiService from '../services/AnomaliesApiService';
import mockAnomalies, { generateNewAnomaly } from '../mocks/anomaliesData';
import { validateAnomalies, sanitizeAnomalies, validateAnomalyConfig, sanitizeAnomalyConfig } from '../utils/anomalyValidation';

// Development flag to use mock data instead of API
const USE_MOCK_DATA = process.env.REACT_APP_USE_MOCK_DATA === 'true' || true;

const AnomaliesModule = () => {
  // State for anomalies data
  const [anomalies, setAnomalies] = useState([]);
  const [activeAnomalies, setActiveAnomalies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [validationError, setValidationError] = useState(null);
  
  // State for notifications
  const [notifications, setNotifications] = useState([]);
  
  // Load anomalies data
  const loadAnomalies = useCallback(async () => {
    try {
      setLoading(true);
      
      let data;
      if (USE_MOCK_DATA) {
        // Use mock data in development
        data = mockAnomalies;
      } else {
        // Use real API in production
        data = await anomaliesApiService.getAnomalies();
      }
      
      // Validate anomalies data
      if (!validateAnomalies(data)) {
        console.warn('Received invalid anomalies data, attempting to sanitize');
        data = sanitizeAnomalies(data);
        setValidationError('Some anomalies data was invalid and has been sanitized.');
      } else {
        setValidationError(null);
      }
      
      setAnomalies(data);
      
      // Filter active (non-dismissed) anomalies
      const active = data.filter(anomaly => !anomaly.dismissed);
      setActiveAnomalies(active);
      
      setError(null);
    } catch (err) {
      console.error('Error loading anomalies:', err);
      setError('Failed to load market anomalies. Please try again later.');
    } finally {
      setLoading(false);
    }
  }, []);
  
  // Initialize module
  useEffect(() => {
    // Load initial data
    loadAnomalies();
    
    // Setup WebSocket or polling for real-time updates
    let intervalId;
    
    if (USE_MOCK_DATA) {
      // Simulate real-time updates with mock data
      intervalId = setInterval(() => {
        // 20% chance of new anomaly every 30 seconds
        if (Math.random() < 0.2) {
          const newAnomaly = generateNewAnomaly();
          
          // Validate new anomaly
          if (validateAnomalies([newAnomaly])) {
            setAnomalies(prev => [newAnomaly, ...prev]);
            setActiveAnomalies(prev => [newAnomaly, ...prev]);
            
            // Add to notifications
            handleNewAnomalyNotification(newAnomaly);
          } else {
            console.error('Generated invalid mock anomaly, skipping');
          }
        }
      }, 30000);
    } else {
      // Setup real WebSocket connection
      anomaliesApiService.initializeWebSocket().then(success => {
        if (success) {
          anomaliesApiService.subscribeToAnomalyEvents('anomaly', (newAnomaly) => {
            // Validate new anomaly from WebSocket
            if (validateAnomalies([newAnomaly])) {
              setAnomalies(prev => [newAnomaly, ...prev]);
              setActiveAnomalies(prev => [newAnomaly, ...prev]);
              
              // Add to notifications
              handleNewAnomalyNotification(newAnomaly);
            } else {
              console.error('Received invalid anomaly from WebSocket, attempting to sanitize');
              const sanitizedAnomaly = sanitizeAnomalies([newAnomaly])[0];
              setAnomalies(prev => [sanitizedAnomaly, ...prev]);
              setActiveAnomalies(prev => [sanitizedAnomaly, ...prev]);
              
              // Add sanitized anomaly to notifications
              handleNewAnomalyNotification(sanitizedAnomaly);
              
              setValidationError('Received invalid anomaly data from server. Data has been sanitized.');
            }
          });
        }
      });
    }
    
    // Cleanup on unmount
    return () => {
      if (intervalId) {
        clearInterval(intervalId);
      }
      
      if (!USE_MOCK_DATA) {
        anomaliesApiService.disconnectWebSocket();
      }
    };
  }, [loadAnomalies]);
  
  // Handle new anomaly notification
  const handleNewAnomalyNotification = (anomaly) => {
    setNotifications(prev => [anomaly, ...prev].slice(0, 10)); // Keep only the latest 10 notifications
  };
  
  // Handle dismiss anomaly
  const handleDismissAnomaly = async (id) => {
    try {
      if (!USE_MOCK_DATA) {
        await anomaliesApiService.dismissAnomaly(id);
      }
      
      // Update local state
      setAnomalies(prev => 
        prev.map(anomaly => 
          anomaly.id === id ? { ...anomaly, dismissed: true } : anomaly
        )
      );
      
      setActiveAnomalies(prev => prev.filter(anomaly => anomaly.id !== id));
      
      // Remove from notifications
      setNotifications(prev => prev.filter(notification => notification.id !== id));
      
    } catch (err) {
      console.error(`Error dismissing anomaly ${id}:`, err);
    }
  };
  
  // Handle snooze anomaly
  const handleSnoozeAnomaly = async (id, duration) => {
    try {
      if (!USE_MOCK_DATA) {
        await anomaliesApiService.snoozeAnomaly(id, duration);
      }
      
      // Remove from notifications
      setNotifications(prev => prev.filter(notification => notification.id !== id));
      
    } catch (err) {
      console.error(`Error snoozing anomaly ${id}:`, err);
    }
  };
  
  // Handle take action on anomaly
  const handleTakeAction = (anomaly) => {
    // In a real app, this would navigate to the appropriate page or open a modal
    console.log('Taking action on anomaly:', anomaly);
    
    // Remove from notifications
    setNotifications(prev => prev.filter(notification => notification.id !== anomaly.id));
  };
  
  // Handle configuration changes
  const handleConfigChange = async (config) => {
    try {
      // Validate configuration
      if (!validateAnomalyConfig(config)) {
        console.warn('Invalid anomaly configuration, attempting to sanitize');
        config = sanitizeAnomalyConfig(config);
        setValidationError('Some configuration settings were invalid and have been reset to defaults.');
      } else {
        setValidationError(null);
      }
      
      if (!USE_MOCK_DATA) {
        await anomaliesApiService.updateAnomalyPreferences(config);
      }
      
      // In a real app, you might want to update local state or reload data
      console.log('Anomaly preferences updated:', config);
      
    } catch (err) {
      console.error('Error updating anomaly preferences:', err);
      setError('Failed to update anomaly preferences. Please try again.');
    }
  };

  return (
    <Container fluid className="anomalies-module">
      {/* Notifications component (fixed position) */}
      <AlertNotification 
        notifications={notifications}
        onDismiss={handleDismissAnomaly}
        onSnooze={handleSnoozeAnomaly}
        onAction={handleTakeAction}
        position="top-end"
        maxNotifications={5}
        playSounds={true}
      />
      
      {/* Validation error alert */}
      {validationError && (
        <Alert 
          variant="warning" 
          className="mb-3" 
          dismissible 
          onClose={() => setValidationError(null)}
        >
          <Alert.Heading>Data Validation Warning</Alert.Heading>
          <p>{validationError}</p>
          <p className="mb-0">The application will continue to function, but some data may not be displayed correctly.</p>
        </Alert>
      )}
      
      {/* Main content */}
      <Tab.Container defaultActiveKey="active">
        <Row className="mb-3">
          <Col>
            <Nav variant="tabs">
              <Nav.Item>
                <Nav.Link eventKey="active">
                  Active Anomalies
                  {activeAnomalies.length > 0 && (
                    <span className="badge bg-danger ms-2">{activeAnomalies.length}</span>
                  )}
                </Nav.Link>
              </Nav.Item>
              <Nav.Item>
                <Nav.Link eventKey="all">All Anomalies</Nav.Link>
              </Nav.Item>
            </Nav>
          </Col>
        </Row>
        
        <Row>
          <Col>
            <Tab.Content>
              <Tab.Pane eventKey="active">
                <AnomaliesAlertSystem 
                  anomalies={activeAnomalies}
                  loading={loading}
                  error={error}
                  onRefresh={loadAnomalies}
                  onConfigChange={handleConfigChange}
                />
              </Tab.Pane>
              <Tab.Pane eventKey="all">
                <AnomaliesAlertSystem 
                  anomalies={anomalies}
                  loading={loading}
                  error={error}
                  onRefresh={loadAnomalies}
                  onConfigChange={handleConfigChange}
                />
              </Tab.Pane>
            </Tab.Content>
          </Col>
        </Row>
      </Tab.Container>
    </Container>
  );
};

export default AnomaliesModule;
