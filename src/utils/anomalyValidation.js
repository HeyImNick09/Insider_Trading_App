/**
 * anomalyValidation.js
 * 
 * Utility functions for validating anomaly data structures
 * to ensure API responses match expected formats before rendering in the UI.
 */

// Validate a single anomaly object
export const validateAnomaly = (anomaly) => {
  // Required fields
  const requiredFields = ['id', 'type', 'severity', 'symbol', 'description', 'timestamp'];
  const missingFields = requiredFields.filter(field => !anomaly[field]);
  
  if (missingFields.length > 0) {
    console.error(`Anomaly validation failed: Missing required fields: ${missingFields.join(', ')}`, anomaly);
    return false;
  }
  
  // Validate severity level
  const validSeverityLevels = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'];
  if (!validSeverityLevels.includes(anomaly.severity)) {
    console.error(`Anomaly validation failed: Invalid severity level: ${anomaly.severity}`, anomaly);
    return false;
  }
  
  // Validate timestamp format
  try {
    const timestamp = new Date(anomaly.timestamp);
    if (isNaN(timestamp.getTime())) {
      throw new Error('Invalid date');
    }
  } catch (e) {
    console.error(`Anomaly validation failed: Invalid timestamp format: ${anomaly.timestamp}`, anomaly);
    return false;
  }
  
  // Validate symbol format (basic check)
  if (typeof anomaly.symbol !== 'string' || anomaly.symbol.trim() === '') {
    console.error(`Anomaly validation failed: Invalid symbol: ${anomaly.symbol}`, anomaly);
    return false;
  }
  
  return true;
};

// Validate an array of anomalies
export const validateAnomalies = (anomalies) => {
  if (!Array.isArray(anomalies)) {
    console.error('Anomalies validation failed: Expected an array', anomalies);
    return false;
  }
  
  // Check if all anomalies are valid
  const invalidAnomalies = anomalies.filter(anomaly => !validateAnomaly(anomaly));
  
  if (invalidAnomalies.length > 0) {
    console.error(`Anomalies validation failed: ${invalidAnomalies.length} invalid anomalies found`);
    return false;
  }
  
  return true;
};

// Sanitize anomaly data to ensure it has all required fields with proper types
export const sanitizeAnomaly = (anomaly) => {
  // Create a new object with default values for all required fields
  const sanitized = {
    id: anomaly.id || `anomaly-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
    type: anomaly.type || 'UNKNOWN',
    severity: anomaly.severity || 'MEDIUM',
    symbol: anomaly.symbol || 'UNKNOWN',
    title: anomaly.title || `${anomaly.type || 'Unknown'} anomaly detected`,
    description: anomaly.description || 'No description provided',
    timestamp: anomaly.timestamp || new Date().toISOString(),
    potentialImpact: anomaly.potentialImpact || null,
    recommendedAction: anomaly.recommendedAction || null,
    actionUrl: anomaly.actionUrl || null,
    read: Boolean(anomaly.read),
    dismissed: Boolean(anomaly.dismissed)
  };
  
  // Ensure severity is one of the valid values
  const validSeverityLevels = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'];
  if (!validSeverityLevels.includes(sanitized.severity)) {
    sanitized.severity = 'MEDIUM';
  }
  
  // Ensure timestamp is in ISO format
  try {
    const timestamp = new Date(sanitized.timestamp);
    if (isNaN(timestamp.getTime())) {
      sanitized.timestamp = new Date().toISOString();
    }
  } catch (e) {
    sanitized.timestamp = new Date().toISOString();
  }
  
  return sanitized;
};

// Sanitize an array of anomalies
export const sanitizeAnomalies = (anomalies) => {
  if (!Array.isArray(anomalies)) {
    console.error('Cannot sanitize anomalies: Expected an array', anomalies);
    return [];
  }
  
  return anomalies.map(sanitizeAnomaly);
};

// Create a schema validator function for anomaly configuration
export const validateAnomalyConfig = (config) => {
  // Required fields
  const requiredFields = ['enabledTypes', 'minSeverity', 'notificationMethod'];
  const missingFields = requiredFields.filter(field => !config[field]);
  
  if (missingFields.length > 0) {
    console.error(`Config validation failed: Missing required fields: ${missingFields.join(', ')}`, config);
    return false;
  }
  
  // Validate enabledTypes is an array
  if (!Array.isArray(config.enabledTypes)) {
    console.error('Config validation failed: enabledTypes must be an array', config);
    return false;
  }
  
  // Validate minSeverity
  const validSeverityLevels = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'];
  if (!validSeverityLevels.includes(config.minSeverity)) {
    console.error(`Config validation failed: Invalid minSeverity: ${config.minSeverity}`, config);
    return false;
  }
  
  // Validate notificationMethod
  const validNotificationMethods = ['popup', 'email', 'both'];
  if (!validNotificationMethods.includes(config.notificationMethod)) {
    console.error(`Config validation failed: Invalid notificationMethod: ${config.notificationMethod}`, config);
    return false;
  }
  
  return true;
};

// Sanitize anomaly configuration
export const sanitizeAnomalyConfig = (config) => {
  // Create a new object with default values
  return {
    enabledTypes: Array.isArray(config.enabledTypes) ? config.enabledTypes : [],
    minSeverity: ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].includes(config.minSeverity) ? config.minSeverity : 'LOW',
    notificationMethod: ['popup', 'email', 'both'].includes(config.notificationMethod) ? config.notificationMethod : 'both',
    autoRefresh: Boolean(config.autoRefresh),
    emailFrequency: ['immediate', 'digest', 'daily'].includes(config.emailFrequency) ? config.emailFrequency : 'immediate',
    soundEnabled: config.soundEnabled !== undefined ? Boolean(config.soundEnabled) : true,
    desktopNotifications: config.desktopNotifications !== undefined ? Boolean(config.desktopNotifications) : true,
    customSymbols: Array.isArray(config.customSymbols) ? config.customSymbols : []
  };
};
