/**
 * AlertConfiguration.js
 * 
 * Component for configuring anomaly alert settings.
 * Allows users to set alert thresholds, notification preferences,
 * and select which types of anomalies to monitor.
 */

import React, { useState, useEffect } from 'react';
import { 
  Modal, 
  Button, 
  Form, 
  Row, 
  Col, 
  Card, 
  Badge,
  OverlayTrigger,
  Tooltip
} from 'react-bootstrap';
import { InfoCircle } from 'react-bootstrap-icons';
import './AlertConfiguration.css';

const AlertConfiguration = ({ 
  show, 
  onHide, 
  config, 
  onSave,
  anomalyTypes,
  severityLevels
}) => {
  // Local state for form values
  const [formValues, setFormValues] = useState({
    enabledTypes: [],
    minSeverity: 'LOW',
    notificationMethod: 'both',
    autoRefresh: true,
    emailFrequency: 'immediate',
    soundEnabled: true,
    desktopNotifications: true,
    customSymbols: [],
    customSymbolInput: '',
  });
  
  // Initialize form values from config prop
  useEffect(() => {
    if (config) {
      setFormValues({
        ...formValues,
        ...config,
      });
    }
  }, [config]);
  
  // Handle form input changes
  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    
    setFormValues(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };
  
  // Handle anomaly type toggle
  const handleTypeToggle = (type) => {
    setFormValues(prev => {
      const enabledTypes = [...prev.enabledTypes];
      
      if (enabledTypes.includes(type)) {
        return {
          ...prev,
          enabledTypes: enabledTypes.filter(t => t !== type)
        };
      } else {
        return {
          ...prev,
          enabledTypes: [...enabledTypes, type]
        };
      }
    });
  };
  
  // Handle select/deselect all types
  const handleSelectAllTypes = (select) => {
    setFormValues(prev => ({
      ...prev,
      enabledTypes: select ? Object.keys(anomalyTypes) : []
    }));
  };
  
  // Handle adding custom symbol
  const handleAddSymbol = () => {
    const symbol = formValues.customSymbolInput.trim().toUpperCase();
    
    if (symbol && !formValues.customSymbols.includes(symbol)) {
      setFormValues(prev => ({
        ...prev,
        customSymbols: [...prev.customSymbols, symbol],
        customSymbolInput: ''
      }));
    }
  };
  
  // Handle removing custom symbol
  const handleRemoveSymbol = (symbol) => {
    setFormValues(prev => ({
      ...prev,
      customSymbols: prev.customSymbols.filter(s => s !== symbol)
    }));
  };
  
  // Handle form submission
  const handleSubmit = (e) => {
    e.preventDefault();
    
    // Create updated config object
    const updatedConfig = {
      enabledTypes: formValues.enabledTypes,
      minSeverity: formValues.minSeverity,
      notificationMethod: formValues.notificationMethod,
      autoRefresh: formValues.autoRefresh,
      emailFrequency: formValues.emailFrequency,
      soundEnabled: formValues.soundEnabled,
      desktopNotifications: formValues.desktopNotifications,
      customSymbols: formValues.customSymbols,
    };
    
    // Call onSave with updated config
    onSave(updatedConfig);
  };
  
  // Render info tooltip
  const renderInfoTooltip = (content) => (
    <OverlayTrigger
      placement="top"
      overlay={<Tooltip>{content}</Tooltip>}
    >
      <InfoCircle className="ms-2 text-muted" />
    </OverlayTrigger>
  );

  return (
    <Modal 
      show={show} 
      onHide={onHide}
      size="lg"
      backdrop="static"
      className="alert-configuration-modal"
    >
      <Modal.Header closeButton>
        <Modal.Title>Configure Anomaly Alerts</Modal.Title>
      </Modal.Header>
      
      <Form onSubmit={handleSubmit}>
        <Modal.Body>
          <Row className="mb-4">
            <Col md={6}>
              <h5>Alert Thresholds</h5>
              
              <Form.Group className="mb-3">
                <Form.Label>
                  Minimum Severity
                  {renderInfoTooltip('Only show alerts with this severity level or higher')}
                </Form.Label>
                <Form.Select
                  name="minSeverity"
                  value={formValues.minSeverity}
                  onChange={handleInputChange}
                >
                  {Object.entries(severityLevels).map(([key, value]) => (
                    <option key={key} value={key}>
                      {value.label} ({key})
                    </option>
                  ))}
                </Form.Select>
              </Form.Group>
              
              <Form.Group className="mb-3">
                <Form.Label>
                  Auto-Refresh Interval
                  {renderInfoTooltip('How often to check for new anomalies')}
                </Form.Label>
                <Row>
                  <Col xs={8}>
                    <Form.Check
                      type="switch"
                      id="auto-refresh-switch"
                      label="Enable auto-refresh"
                      name="autoRefresh"
                      checked={formValues.autoRefresh}
                      onChange={handleInputChange}
                    />
                  </Col>
                  <Col xs={4}>
                    <Form.Select
                      disabled={!formValues.autoRefresh}
                      defaultValue="30"
                    >
                      <option value="15">15s</option>
                      <option value="30">30s</option>
                      <option value="60">1m</option>
                      <option value="300">5m</option>
                    </Form.Select>
                  </Col>
                </Row>
              </Form.Group>
            </Col>
            
            <Col md={6}>
              <h5>Notification Settings</h5>
              
              <Form.Group className="mb-3">
                <Form.Label>Notification Method</Form.Label>
                <Form.Select
                  name="notificationMethod"
                  value={formValues.notificationMethod}
                  onChange={handleInputChange}
                >
                  <option value="popup">In-app only</option>
                  <option value="email">Email only</option>
                  <option value="both">Both in-app and email</option>
                </Form.Select>
              </Form.Group>
              
              {(formValues.notificationMethod === 'email' || formValues.notificationMethod === 'both') && (
                <Form.Group className="mb-3">
                  <Form.Label>Email Frequency</Form.Label>
                  <Form.Select
                    name="emailFrequency"
                    value={formValues.emailFrequency}
                    onChange={handleInputChange}
                  >
                    <option value="immediate">Immediate</option>
                    <option value="digest">Hourly digest</option>
                    <option value="daily">Daily summary</option>
                  </Form.Select>
                </Form.Group>
              )}
              
              <Form.Group className="mb-3">
                <Form.Check
                  type="switch"
                  id="sound-switch"
                  label="Play sound for alerts"
                  name="soundEnabled"
                  checked={formValues.soundEnabled}
                  onChange={handleInputChange}
                />
              </Form.Group>
              
              <Form.Group className="mb-3">
                <Form.Check
                  type="switch"
                  id="desktop-notifications-switch"
                  label="Show desktop notifications"
                  name="desktopNotifications"
                  checked={formValues.desktopNotifications}
                  onChange={handleInputChange}
                />
              </Form.Group>
            </Col>
          </Row>
          
          <Row className="mb-4">
            <Col xs={12}>
              <h5>
                Anomaly Types
                <Button 
                  variant="link" 
                  size="sm"
                  className="ms-2"
                  onClick={() => handleSelectAllTypes(true)}
                >
                  Select All
                </Button>
                <Button 
                  variant="link" 
                  size="sm"
                  onClick={() => handleSelectAllTypes(false)}
                >
                  Deselect All
                </Button>
              </h5>
              
              <Card className="anomaly-types-card">
                <Card.Body>
                  <Row>
                    {Object.entries(anomalyTypes).map(([key, description]) => (
                      <Col md={6} key={key} className="mb-2">
                        <Form.Check
                          type="switch"
                          id={`type-switch-${key}`}
                          label={description}
                          checked={formValues.enabledTypes.includes(key)}
                          onChange={() => handleTypeToggle(key)}
                        />
                      </Col>
                    ))}
                  </Row>
                </Card.Body>
              </Card>
            </Col>
          </Row>
          
          <Row>
            <Col xs={12}>
              <h5>Custom Symbol Alerts</h5>
              <p className="text-muted small">
                Add specific symbols you want to monitor closely. These symbols will generate alerts even for lower severity anomalies.
              </p>
              
              <Row className="mb-3">
                <Col sm={9}>
                  <Form.Control
                    type="text"
                    placeholder="Enter symbol (e.g., AAPL)"
                    name="customSymbolInput"
                    value={formValues.customSymbolInput}
                    onChange={handleInputChange}
                  />
                </Col>
                <Col sm={3}>
                  <Button 
                    variant="outline-primary" 
                    onClick={handleAddSymbol}
                    className="w-100"
                  >
                    Add Symbol
                  </Button>
                </Col>
              </Row>
              
              <div className="custom-symbols-container">
                {formValues.customSymbols.length === 0 ? (
                  <p className="text-muted">No custom symbols added</p>
                ) : (
                  formValues.customSymbols.map(symbol => (
                    <Badge 
                      key={symbol} 
                      bg="primary" 
                      className="custom-symbol-badge me-2 mb-2"
                    >
                      {symbol}
                      <span 
                        className="remove-symbol"
                        onClick={() => handleRemoveSymbol(symbol)}
                      >
                        ×
                      </span>
                    </Badge>
                  ))
                )}
              </div>
            </Col>
          </Row>
        </Modal.Body>
        
        <Modal.Footer>
          <Button variant="secondary" onClick={onHide}>
            Cancel
          </Button>
          <Button variant="primary" type="submit">
            Save Configuration
          </Button>
        </Modal.Footer>
      </Form>
    </Modal>
  );
};

export default AlertConfiguration;
