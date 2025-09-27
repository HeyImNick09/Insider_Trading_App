/**
 * AnomaliesAlertSystem.js
 * 
 * Main component for detecting and displaying market anomalies.
 * Handles WebSocket connections for real-time alerts, filtering options,
 * and integration with notification systems.
 */

import React, { useState, useEffect, useCallback } from 'react';
import { Card, Badge, Button, Spinner, Alert, Row, Col } from 'react-bootstrap';
import AlertConfiguration from './AlertConfiguration';
import { formatDistanceToNow } from 'date-fns';
import './AnomaliesAlertSystem.css';

// Anomaly severity levels with corresponding colors
const SEVERITY_LEVELS = {
  CRITICAL: { label: 'Critical', color: '#dc3545', badge: 'danger' },
  HIGH: { label: 'High', color: '#fd7e14', badge: 'warning' },
  MEDIUM: { label: 'Medium', color: '#ffc107', badge: 'warning' },
  LOW: { label: 'Low', color: '#0dcaf0', badge: 'info' },
};

// Anomaly types with descriptions
const ANOMALY_TYPES = {
  PRICE_SPIKE: 'Unusual price movement',
  VOLUME_SURGE: 'Abnormal trading volume',
  VOLATILITY_CHANGE: 'Significant volatility shift',
  CORRELATION_BREAK: 'Correlation pattern break',
  INSIDER_ACTIVITY: 'Unusual insider activity',
  MARKET_SENTIMENT: 'Rapid sentiment change',
  TECHNICAL_BREAK: 'Technical indicator breakout',
  NEWS_IMPACT: 'High-impact news event',
};

const AnomaliesAlertSystem = ({ 
  anomalies = [], 
  loading = false, 
  error = null, 
  onRefresh = () => {}, 
  onConfigChange = () => {} 
}) => {
  // State for UI
  const [filteredAnomalies, setFilteredAnomalies] = useState([]);
  const [showConfig, setShowConfig] = useState(false);
  const [activeFilters, setActiveFilters] = useState({
    severity: [],
    types: [],
    symbols: [],
  });
  const [userConfig, setUserConfig] = useState({
    enabledTypes: Object.keys(ANOMALY_TYPES),
    minSeverity: 'LOW',
    notificationMethod: 'both', // 'popup', 'email', 'both'
    autoRefresh: true,
  });
  

  // Initialize component
  useEffect(() => {
    // Load user configuration from local storage
    const savedConfig = localStorage.getItem('anomaliesConfig');
    if (savedConfig) {
      try {
        setUserConfig(JSON.parse(savedConfig));
      } catch (e) {
        console.error('Error parsing saved config:', e);
      }
    }
  }, []);
  
  // Apply filters whenever anomalies or filters change
  useEffect(() => {
    applyFilters();
  }, [anomalies, activeFilters]);
  
  // Save user configuration when it changes
  useEffect(() => {
    localStorage.setItem('anomaliesConfig', JSON.stringify(userConfig));
  }, [userConfig]);
  
  // Apply filters to anomalies
  const applyFilters = () => {
    let result = [...anomalies];
    
    // Filter by severity
    if (activeFilters.severity.length > 0) {
      result = result.filter(anomaly => 
        activeFilters.severity.includes(anomaly.severity)
      );
    }
    
    // Filter by type
    if (activeFilters.types.length > 0) {
      result = result.filter(anomaly => 
        activeFilters.types.includes(anomaly.type)
      );
    }
    
    // Filter by symbol
    if (activeFilters.symbols.length > 0) {
      result = result.filter(anomaly => 
        activeFilters.symbols.includes(anomaly.symbol)
      );
    }
    
    setFilteredAnomalies(result);
  };
  
  
  // Handle configuration changes
  const handleConfigChange = (newConfig) => {
    setUserConfig(newConfig);
    setShowConfig(false);
    onConfigChange(newConfig);
  };
  
  // Handle filter changes
  const toggleSeverityFilter = (severity) => {
    setActiveFilters(prev => {
      const severityFilters = [...prev.severity];
      if (severityFilters.includes(severity)) {
        return { ...prev, severity: severityFilters.filter(s => s !== severity) };
      } else {
        return { ...prev, severity: [...severityFilters, severity] };
      }
    });
  };
  
  const toggleTypeFilter = (type) => {
    setActiveFilters(prev => {
      const typeFilters = [...prev.types];
      if (typeFilters.includes(type)) {
        return { ...prev, types: typeFilters.filter(t => t !== type) };
      } else {
        return { ...prev, types: [...typeFilters, type] };
      }
    });
  };
  
  const addSymbolFilter = (symbol) => {
    if (!symbol) return;
    
    setActiveFilters(prev => {
      if (prev.symbols.includes(symbol.toUpperCase())) {
        return prev;
      }
      return { ...prev, symbols: [...prev.symbols, symbol.toUpperCase()] };
    });
  };
  
  const removeSymbolFilter = (symbol) => {
    setActiveFilters(prev => ({
      ...prev,
      symbols: prev.symbols.filter(s => s !== symbol)
    }));
  };
  
  const clearAllFilters = () => {
    setActiveFilters({
      severity: [],
      types: [],
      symbols: [],
    });
  };
  
  // Format timestamp to relative time
  const formatTime = (timestamp) => {
    try {
      return formatDistanceToNow(new Date(timestamp), { addSuffix: true });
    } catch (e) {
      return 'Unknown time';
    }
  };
  
  // Render severity badge
  const renderSeverityBadge = (severity) => {
    const severityInfo = SEVERITY_LEVELS[severity] || SEVERITY_LEVELS.MEDIUM;
    return (
      <Badge 
        bg={severityInfo.badge} 
        className="anomaly-severity-badge"
      >
        {severityInfo.label}
      </Badge>
    );
  };
  
  // Render anomaly card
  const renderAnomalyCard = (anomaly) => {
    return (
      <Card 
        key={anomaly.id} 
        className="anomaly-card mb-3"
        style={{ borderLeft: `4px solid ${SEVERITY_LEVELS[anomaly.severity]?.color || '#ffc107'}` }}
      >
        <Card.Header className="d-flex justify-content-between align-items-center">
          <div>
            <span className="fw-bold">{anomaly.symbol}</span>
            <span className="ms-2">{renderSeverityBadge(anomaly.severity)}</span>
          </div>
          <small className="text-muted">{formatTime(anomaly.timestamp)}</small>
        </Card.Header>
        <Card.Body>
          <Card.Title>{ANOMALY_TYPES[anomaly.type] || anomaly.type}</Card.Title>
          <Card.Text>{anomaly.description}</Card.Text>
          
          {anomaly.potentialImpact && (
            <div className="potential-impact mt-2">
              <strong>Potential Impact:</strong> {anomaly.potentialImpact}
            </div>
          )}
          
          {anomaly.recommendedAction && (
            <div className="recommended-action mt-2">
              <strong>Recommended Action:</strong> {anomaly.recommendedAction}
            </div>
          )}
          
          <div className="d-flex justify-content-end mt-3">
            <Button variant="outline-secondary" size="sm" className="me-2">
              Dismiss
            </Button>
            <Button variant="outline-primary" size="sm" className="me-2">
              Snooze
            </Button>
            {anomaly.actionUrl && (
              <Button variant="primary" size="sm" href={anomaly.actionUrl}>
                Take Action
              </Button>
            )}
          </div>
        </Card.Body>
      </Card>
    );
  };
  
  // Render filter badges
  const renderFilterBadges = () => {
    return (
      <div className="filter-badges mb-3">
        {activeFilters.severity.map(severity => (
          <Badge 
            key={severity} 
            bg={SEVERITY_LEVELS[severity]?.badge || 'secondary'} 
            className="filter-badge me-2 mb-2"
            onClick={() => toggleSeverityFilter(severity)}
            style={{ cursor: 'pointer' }}
          >
            {SEVERITY_LEVELS[severity]?.label || severity} ×
          </Badge>
        ))}
        
        {activeFilters.types.map(type => (
          <Badge 
            key={type} 
            bg="secondary" 
            className="filter-badge me-2 mb-2"
            onClick={() => toggleTypeFilter(type)}
            style={{ cursor: 'pointer' }}
          >
            {ANOMALY_TYPES[type] || type} ×
          </Badge>
        ))}
        
        {activeFilters.symbols.map(symbol => (
          <Badge 
            key={symbol} 
            bg="primary" 
            className="filter-badge me-2 mb-2"
            onClick={() => removeSymbolFilter(symbol)}
            style={{ cursor: 'pointer' }}
          >
            {symbol} ×
          </Badge>
        ))}
        
        {(activeFilters.severity.length > 0 || 
          activeFilters.types.length > 0 || 
          activeFilters.symbols.length > 0) && (
          <Button 
            variant="link" 
            size="sm" 
            className="clear-filters-btn"
            onClick={clearAllFilters}
          >
            Clear All Filters
          </Button>
        )}
      </div>
    );
  };

  return (
    <div className="anomalies-alert-system">
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2>Market Anomalies</h2>
        <div>
          <Button 
            variant="outline-primary" 
            className="me-2"
            onClick={() => setShowConfig(true)}
          >
            Configure Alerts
          </Button>
          <Button 
            variant="primary" 
            onClick={onRefresh}
            disabled={loading}
          >
            {loading ? (
              <>
                <Spinner
                  as="span"
                  animation="border"
                  size="sm"
                  role="status"
                  aria-hidden="true"
                  className="me-2"
                />
                Loading...
              </>
            ) : (
              'Refresh'
            )}
          </Button>
        </div>
      </div>
      
      {error && (
        <Alert variant="danger" className="mb-4">
          {error}
        </Alert>
      )}
      
      <Row className="mb-4">
        <Col>
          {renderFilterBadges()}
        </Col>
      </Row>
      
      <Row>
        <Col>
          {loading && anomalies.length === 0 ? (
            <div className="text-center py-5">
              <Spinner animation="border" role="status">
                <span className="visually-hidden">Loading...</span>
              </Spinner>
              <p className="mt-3">Loading anomalies...</p>
            </div>
          ) : filteredAnomalies.length === 0 ? (
            <div className="text-center py-5">
              <p className="text-muted">No anomalies found matching your criteria.</p>
            </div>
          ) : (
            filteredAnomalies.map(renderAnomalyCard)
          )}
        </Col>
      </Row>
      
      {/* Configuration Modal */}
      <AlertConfiguration 
        show={showConfig}
        onHide={() => setShowConfig(false)}
        config={userConfig}
        onSave={handleConfigChange}
        anomalyTypes={ANOMALY_TYPES}
        severityLevels={SEVERITY_LEVELS}
      />
      
      {/* Notification Component (will be rendered by the AlertNotification component) */}
    </div>
  );
};

export default AnomaliesAlertSystem;
