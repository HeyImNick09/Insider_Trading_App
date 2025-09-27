/**
 * AlertNotification.js
 * 
 * Component for handling the display of anomaly notifications.
 * Manages notification priority and stacking, and provides
 * interaction options (dismiss, snooze, take action).
 */

import React, { useState, useEffect, useRef } from 'react';
import { Toast, ToastContainer, Button, Badge } from 'react-bootstrap';
import { BellFill, ExclamationTriangleFill, InfoCircleFill } from 'react-bootstrap-icons';
import './AlertNotification.css';

// Severity level configurations
const SEVERITY_CONFIG = {
  CRITICAL: {
    icon: <ExclamationTriangleFill className="text-danger" />,
    autoDismiss: false,
    sound: 'critical-alert.mp3',
    badgeVariant: 'danger',
  },
  HIGH: {
    icon: <ExclamationTriangleFill className="text-warning" />,
    autoDismiss: false,
    sound: 'high-alert.mp3',
    badgeVariant: 'warning',
  },
  MEDIUM: {
    icon: <BellFill className="text-primary" />,
    autoDismiss: true,
    autoDismissDelay: 10000, // 10 seconds
    sound: 'medium-alert.mp3',
    badgeVariant: 'primary',
  },
  LOW: {
    icon: <InfoCircleFill className="text-info" />,
    autoDismiss: true,
    autoDismissDelay: 5000, // 5 seconds
    sound: null, // No sound for low severity
    badgeVariant: 'info',
  },
};

// Snooze options in minutes
const SNOOZE_OPTIONS = [5, 15, 30, 60, 'Today'];

const AlertNotification = ({ 
  notifications = [], 
  onDismiss, 
  onSnooze, 
  onAction,
  position = 'top-end',
  maxNotifications = 5,
  playSounds = true,
}) => {
  // State for managing visible notifications
  const [visibleNotifications, setVisibleNotifications] = useState([]);
  const [snoozingNotification, setSnoozingNotification] = useState(null);
  
  // Audio references for alert sounds
  const audioRefs = useRef({});
  
  // Initialize audio elements
  useEffect(() => {
    // Create audio elements for each severity level with sound
    Object.entries(SEVERITY_CONFIG).forEach(([severity, config]) => {
      if (config.sound) {
        const audio = new Audio(`/sounds/${config.sound}`);
        audio.preload = 'auto';
        audioRefs.current[severity] = audio;
      }
    });
    
    // Cleanup on unmount
    return () => {
      Object.values(audioRefs.current).forEach(audio => {
        audio.pause();
        audio.src = '';
      });
    };
  }, []);
  
  // Update visible notifications when notifications prop changes
  useEffect(() => {
    // Sort notifications by severity and timestamp
    const sortedNotifications = [...notifications].sort((a, b) => {
      // First by severity (CRITICAL > HIGH > MEDIUM > LOW)
      const severityOrder = { CRITICAL: 0, HIGH: 1, MEDIUM: 2, LOW: 3 };
      const severityDiff = severityOrder[a.severity] - severityOrder[b.severity];
      
      if (severityDiff !== 0) return severityDiff;
      
      // Then by timestamp (newest first)
      return new Date(b.timestamp) - new Date(a.timestamp);
    });
    
    // Limit to max number of notifications
    const limitedNotifications = sortedNotifications.slice(0, maxNotifications);
    
    setVisibleNotifications(limitedNotifications);
    
    // Play sound for the highest severity notification if enabled
    if (playSounds && limitedNotifications.length > 0) {
      const highestSeverity = limitedNotifications[0].severity;
      const audio = audioRefs.current[highestSeverity];
      
      if (audio) {
        audio.play().catch(error => {
          console.warn('Failed to play notification sound:', error);
        });
      }
    }
  }, [notifications, playSounds, maxNotifications]);
  
  // Handle auto-dismiss for notifications
  useEffect(() => {
    const timers = [];
    
    visibleNotifications.forEach(notification => {
      const config = SEVERITY_CONFIG[notification.severity] || SEVERITY_CONFIG.MEDIUM;
      
      if (config.autoDismiss) {
        const timer = setTimeout(() => {
          handleDismiss(notification.id);
        }, config.autoDismissDelay);
        
        timers.push(timer);
      }
    });
    
    // Clear timers on unmount or when notifications change
    return () => {
      timers.forEach(timer => clearTimeout(timer));
    };
  }, [visibleNotifications]);
  
  // Handle dismiss action
  const handleDismiss = (id) => {
    if (onDismiss) {
      onDismiss(id);
    }
  };
  
  // Handle snooze action
  const handleSnooze = (id, duration) => {
    if (onSnooze) {
      onSnooze(id, duration);
    }
    setSnoozingNotification(null);
  };
  
  // Handle action button click
  const handleAction = (notification) => {
    if (onAction) {
      onAction(notification);
    }
  };
  
  // Toggle snooze options for a notification
  const toggleSnoozeOptions = (id) => {
    setSnoozingNotification(snoozingNotification === id ? null : id);
  };
  
  // Format relative time
  const formatRelativeTime = (timestamp) => {
    const now = new Date();
    const notificationTime = new Date(timestamp);
    const diffMs = now - notificationTime;
    const diffSec = Math.round(diffMs / 1000);
    const diffMin = Math.round(diffSec / 60);
    const diffHour = Math.round(diffMin / 60);
    
    if (diffSec < 60) {
      return 'just now';
    } else if (diffMin < 60) {
      return `${diffMin}m ago`;
    } else if (diffHour < 24) {
      return `${diffHour}h ago`;
    } else {
      return notificationTime.toLocaleDateString();
    }
  };
  
  // Render snooze options dropdown
  const renderSnoozeOptions = (notificationId) => {
    if (snoozingNotification !== notificationId) return null;
    
    return (
      <div className="snooze-options">
        {SNOOZE_OPTIONS.map((option) => (
          <Button
            key={option}
            variant="outline-secondary"
            size="sm"
            onClick={() => handleSnooze(notificationId, option)}
          >
            {typeof option === 'number' ? `${option}m` : option}
          </Button>
        ))}
      </div>
    );
  };

  return (
    <ToastContainer position={position} className="anomaly-notification-container">
      {visibleNotifications.map((notification) => {
        const config = SEVERITY_CONFIG[notification.severity] || SEVERITY_CONFIG.MEDIUM;
        
        return (
          <Toast 
            key={notification.id} 
            className={`anomaly-notification severity-${notification.severity.toLowerCase()}`}
            onClose={() => handleDismiss(notification.id)}
          >
            <Toast.Header>
              <span className="notification-icon me-2">
                {config.icon}
              </span>
              <strong className="me-auto">{notification.symbol}</strong>
              <Badge bg={config.badgeVariant} className="me-2">
                {notification.severity}
              </Badge>
              <small>{formatRelativeTime(notification.timestamp)}</small>
            </Toast.Header>
            <Toast.Body>
              <div className="notification-content">
                <p className="notification-title">{notification.title}</p>
                <p className="notification-description">{notification.description}</p>
                
                {notification.potentialImpact && (
                  <p className="notification-impact">
                    <strong>Impact:</strong> {notification.potentialImpact}
                  </p>
                )}
              </div>
              
              <div className="notification-actions">
                <Button
                  variant="outline-secondary"
                  size="sm"
                  onClick={() => toggleSnoozeOptions(notification.id)}
                >
                  Snooze
                </Button>
                
                {notification.actionUrl && (
                  <Button
                    variant="primary"
                    size="sm"
                    onClick={() => handleAction(notification)}
                  >
                    Take Action
                  </Button>
                )}
              </div>
              
              {renderSnoozeOptions(notification.id)}
            </Toast.Body>
          </Toast>
        );
      })}
    </ToastContainer>
  );
};

export default AlertNotification;
