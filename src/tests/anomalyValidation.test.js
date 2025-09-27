/**
 * anomalyValidation.test.js
 * 
 * Automated tests for the anomaly validation utilities
 */

import { 
  validateAnomaly, 
  validateAnomalies, 
  sanitizeAnomaly, 
  sanitizeAnomalies,
  validateAnomalyConfig,
  sanitizeAnomalyConfig
} from '../utils/anomalyValidation';

describe('Anomaly Validation Utilities', () => {
  // Valid anomaly for testing
  const validAnomaly = {
    id: 'test-id',
    type: 'PRICE_SPIKE',
    severity: 'MEDIUM',
    symbol: 'AAPL',
    description: 'Test description',
    timestamp: new Date().toISOString(),
    potentialImpact: 'Test impact',
    recommendedAction: 'Test action',
    actionUrl: '/test-url',
    read: false,
    dismissed: false
  };
  
  describe('validateAnomaly', () => {
    test('returns true for valid anomaly', () => {
      expect(validateAnomaly(validAnomaly)).toBe(true);
    });
    
    test('returns false when required fields are missing', () => {
      // Test each required field
      const requiredFields = ['id', 'type', 'severity', 'symbol', 'description', 'timestamp'];
      
      requiredFields.forEach(field => {
        const invalidAnomaly = { ...validAnomaly };
        delete invalidAnomaly[field];
        
        expect(validateAnomaly(invalidAnomaly)).toBe(false);
      });
    });
    
    test('returns false when severity is invalid', () => {
      const invalidAnomaly = { 
        ...validAnomaly,
        severity: 'INVALID_SEVERITY'
      };
      
      expect(validateAnomaly(invalidAnomaly)).toBe(false);
    });
    
    test('returns false when timestamp is invalid', () => {
      const invalidAnomaly = { 
        ...validAnomaly,
        timestamp: 'not-a-date'
      };
      
      expect(validateAnomaly(invalidAnomaly)).toBe(false);
    });
    
    test('returns false when symbol is empty', () => {
      const invalidAnomaly = { 
        ...validAnomaly,
        symbol: ''
      };
      
      expect(validateAnomaly(invalidAnomaly)).toBe(false);
    });
  });
  
  describe('validateAnomalies', () => {
    test('returns true for array of valid anomalies', () => {
      const anomalies = [
        validAnomaly,
        { ...validAnomaly, id: 'test-id-2', symbol: 'MSFT' }
      ];
      
      expect(validateAnomalies(anomalies)).toBe(true);
    });
    
    test('returns false when input is not an array', () => {
      expect(validateAnomalies(validAnomaly)).toBe(false);
      expect(validateAnomalies(null)).toBe(false);
      expect(validateAnomalies(undefined)).toBe(false);
      expect(validateAnomalies(123)).toBe(false);
      expect(validateAnomalies('string')).toBe(false);
    });
    
    test('returns false when any anomaly is invalid', () => {
      const anomalies = [
        validAnomaly,
        { ...validAnomaly, id: 'test-id-2', severity: 'INVALID_SEVERITY' }
      ];
      
      expect(validateAnomalies(anomalies)).toBe(false);
    });
  });
  
  describe('sanitizeAnomaly', () => {
    test('returns the same anomaly when valid', () => {
      const result = sanitizeAnomaly(validAnomaly);
      
      // Check that all original properties are preserved
      Object.keys(validAnomaly).forEach(key => {
        expect(result[key]).toBe(validAnomaly[key]);
      });
    });
    
    test('adds missing required fields with default values', () => {
      const incompleteAnomaly = {
        id: 'test-id',
        symbol: 'AAPL'
      };
      
      const result = sanitizeAnomaly(incompleteAnomaly);
      
      // Check that required fields were added
      expect(result.type).toBe('UNKNOWN');
      expect(result.severity).toBe('MEDIUM');
      expect(result.description).toBe('No description provided');
      expect(result.timestamp).toBeDefined();
      
      // Check that original fields were preserved
      expect(result.id).toBe('test-id');
      expect(result.symbol).toBe('AAPL');
    });
    
    test('corrects invalid severity to MEDIUM', () => {
      const invalidAnomaly = {
        ...validAnomaly,
        severity: 'INVALID_SEVERITY'
      };
      
      const result = sanitizeAnomaly(invalidAnomaly);
      
      expect(result.severity).toBe('MEDIUM');
    });
    
    test('corrects invalid timestamp to current time', () => {
      const invalidAnomaly = {
        ...validAnomaly,
        timestamp: 'not-a-date'
      };
      
      const result = sanitizeAnomaly(invalidAnomaly);
      
      // Should be a valid ISO string
      expect(() => new Date(result.timestamp)).not.toThrow();
    });
    
    test('generates an ID if missing', () => {
      const noIdAnomaly = { ...validAnomaly };
      delete noIdAnomaly.id;
      
      const result = sanitizeAnomaly(noIdAnomaly);
      
      expect(result.id).toBeDefined();
      expect(result.id).toContain('anomaly-');
    });
  });
  
  describe('sanitizeAnomalies', () => {
    test('sanitizes array of anomalies', () => {
      const anomalies = [
        validAnomaly,
        { ...validAnomaly, id: 'test-id-2', severity: 'INVALID_SEVERITY' }
      ];
      
      const result = sanitizeAnomalies(anomalies);
      
      expect(result.length).toBe(2);
      expect(result[0].severity).toBe('MEDIUM'); // Original was valid
      expect(result[1].severity).toBe('MEDIUM'); // Corrected from invalid
    });
    
    test('returns empty array when input is not an array', () => {
      expect(sanitizeAnomalies(null)).toEqual([]);
      expect(sanitizeAnomalies(undefined)).toEqual([]);
      expect(sanitizeAnomalies(123)).toEqual([]);
      expect(sanitizeAnomalies('string')).toEqual([]);
      expect(sanitizeAnomalies({})).toEqual([]);
    });
  });
  
  describe('validateAnomalyConfig', () => {
    // Valid config for testing
    const validConfig = {
      enabledTypes: ['PRICE_SPIKE', 'VOLUME_SURGE'],
      minSeverity: 'MEDIUM',
      notificationMethod: 'both',
      autoRefresh: true,
      emailFrequency: 'immediate',
      soundEnabled: true,
      desktopNotifications: true,
      customSymbols: ['AAPL', 'MSFT']
    };
    
    test('returns true for valid config', () => {
      expect(validateAnomalyConfig(validConfig)).toBe(true);
    });
    
    test('returns false when required fields are missing', () => {
      // Test each required field
      const requiredFields = ['enabledTypes', 'minSeverity', 'notificationMethod'];
      
      requiredFields.forEach(field => {
        const invalidConfig = { ...validConfig };
        delete invalidConfig[field];
        
        expect(validateAnomalyConfig(invalidConfig)).toBe(false);
      });
    });
    
    test('returns false when enabledTypes is not an array', () => {
      const invalidConfig = { 
        ...validConfig,
        enabledTypes: 'not-an-array'
      };
      
      expect(validateAnomalyConfig(invalidConfig)).toBe(false);
    });
    
    test('returns false when minSeverity is invalid', () => {
      const invalidConfig = { 
        ...validConfig,
        minSeverity: 'INVALID_SEVERITY'
      };
      
      expect(validateAnomalyConfig(invalidConfig)).toBe(false);
    });
    
    test('returns false when notificationMethod is invalid', () => {
      const invalidConfig = { 
        ...validConfig,
        notificationMethod: 'invalid-method'
      };
      
      expect(validateAnomalyConfig(invalidConfig)).toBe(false);
    });
  });
  
  describe('sanitizeAnomalyConfig', () => {
    // Valid config for testing
    const validConfig = {
      enabledTypes: ['PRICE_SPIKE', 'VOLUME_SURGE'],
      minSeverity: 'MEDIUM',
      notificationMethod: 'both',
      autoRefresh: true,
      emailFrequency: 'immediate',
      soundEnabled: true,
      desktopNotifications: true,
      customSymbols: ['AAPL', 'MSFT']
    };
    
    test('returns the same config when valid', () => {
      const result = sanitizeAnomalyConfig(validConfig);
      
      // Check that all original properties are preserved
      Object.keys(validConfig).forEach(key => {
        if (Array.isArray(validConfig[key])) {
          expect(result[key]).toEqual(validConfig[key]);
        } else {
          expect(result[key]).toBe(validConfig[key]);
        }
      });
    });
    
    test('corrects invalid enabledTypes to empty array', () => {
      const invalidConfig = {
        ...validConfig,
        enabledTypes: 'not-an-array'
      };
      
      const result = sanitizeAnomalyConfig(invalidConfig);
      
      expect(Array.isArray(result.enabledTypes)).toBe(true);
      expect(result.enabledTypes).toEqual([]);
    });
    
    test('corrects invalid minSeverity to LOW', () => {
      const invalidConfig = {
        ...validConfig,
        minSeverity: 'INVALID_SEVERITY'
      };
      
      const result = sanitizeAnomalyConfig(invalidConfig);
      
      expect(result.minSeverity).toBe('LOW');
    });
    
    test('corrects invalid notificationMethod to both', () => {
      const invalidConfig = {
        ...validConfig,
        notificationMethod: 'invalid-method'
      };
      
      const result = sanitizeAnomalyConfig(invalidConfig);
      
      expect(result.notificationMethod).toBe('both');
    });
    
    test('corrects invalid emailFrequency to immediate', () => {
      const invalidConfig = {
        ...validConfig,
        emailFrequency: 'invalid-frequency'
      };
      
      const result = sanitizeAnomalyConfig(invalidConfig);
      
      expect(result.emailFrequency).toBe('immediate');
    });
    
    test('converts non-boolean values to boolean for boolean fields', () => {
      const invalidConfig = {
        ...validConfig,
        autoRefresh: 'yes',
        soundEnabled: 1,
        desktopNotifications: 'true'
      };
      
      const result = sanitizeAnomalyConfig(invalidConfig);
      
      expect(typeof result.autoRefresh).toBe('boolean');
      expect(typeof result.soundEnabled).toBe('boolean');
      expect(typeof result.desktopNotifications).toBe('boolean');
      
      expect(result.autoRefresh).toBe(true);
      expect(result.soundEnabled).toBe(true);
      expect(result.desktopNotifications).toBe(true);
    });
    
    test('corrects invalid customSymbols to empty array', () => {
      const invalidConfig = {
        ...validConfig,
        customSymbols: 'not-an-array'
      };
      
      const result = sanitizeAnomalyConfig(invalidConfig);
      
      expect(Array.isArray(result.customSymbols)).toBe(true);
      expect(result.customSymbols).toEqual([]);
    });
  });
});
