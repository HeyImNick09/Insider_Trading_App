"""
Monitoring and logging utilities for the Alpaca paper trading integration.
"""
import os
import logging
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
import threading

from ..models.database import get_engine, get_session, CircuitBreakerEvent
from ..config import settings

# Configure logger
logger = logging.getLogger(__name__)

class MonitoringSystem:
    """
    Comprehensive monitoring system for tracking application health,
    performance metrics, and trading activity.
    """
    
    def __init__(
        self,
        log_dir: str = "logs",
        metrics_interval_seconds: int = 60,
        alert_handlers: List[Callable[[str, str, Dict[str, Any]], None]] = None
    ):
        """
        Initialize monitoring system
        
        Args:
            log_dir: Directory for log files
            metrics_interval_seconds: Interval for collecting metrics
            alert_handlers: List of functions to handle alerts
        """
        self.log_dir = log_dir
        self.metrics_interval_seconds = metrics_interval_seconds
        self.alert_handlers = alert_handlers or []
        
        # Ensure log directory exists
        os.makedirs(log_dir, exist_ok=True)
        
        # Set up file handlers for different log types
        self._setup_loggers()
        
        # Runtime state
        self.running = False
        self.metrics_thread = None
        self.last_metrics = {}
        self.start_time = datetime.now()
        
        # Database connection
        self.engine = get_engine()
        
        logger.info("Monitoring system initialized")
    
    def _setup_loggers(self):
        """Set up loggers for different components"""
        # Trading activity logger
        self.trade_logger = logging.getLogger("trading")
        trade_handler = logging.FileHandler(os.path.join(self.log_dir, "trades.log"))
        trade_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        ))
        self.trade_logger.addHandler(trade_handler)
        self.trade_logger.setLevel(logging.INFO)
        
        # Performance logger
        self.perf_logger = logging.getLogger("performance")
        perf_handler = logging.FileHandler(os.path.join(self.log_dir, "performance.log"))
        perf_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        ))
        self.perf_logger.addHandler(perf_handler)
        self.perf_logger.setLevel(logging.INFO)
        
        # Error logger
        self.error_logger = logging.getLogger("errors")
        error_handler = logging.FileHandler(os.path.join(self.log_dir, "errors.log"))
        error_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s\n%(pathname)s:%(lineno)d\n%(exc_info)s\n'
        ))
        self.error_logger.addHandler(error_handler)
        self.error_logger.setLevel(logging.ERROR)
        
        # API logger
        self.api_logger = logging.getLogger("api")
        api_handler = logging.FileHandler(os.path.join(self.log_dir, "api.log"))
        api_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        ))
        self.api_logger.addHandler(api_handler)
        self.api_logger.setLevel(logging.INFO)
    
    def start(self):
        """Start the monitoring system"""
        if self.running:
            logger.warning("Monitoring system already running")
            return
        
        self.running = True
        self.start_time = datetime.now()
        
        # Start metrics collection thread
        self.metrics_thread = threading.Thread(target=self._collect_metrics_loop)
        self.metrics_thread.daemon = True
        self.metrics_thread.start()
        
        logger.info("Monitoring system started")
    
    def stop(self):
        """Stop the monitoring system"""
        self.running = False
        
        if self.metrics_thread:
            self.metrics_thread.join(timeout=5.0)
        
        logger.info("Monitoring system stopped")
    
    def _collect_metrics_loop(self):
        """Collect metrics at regular intervals"""
        while self.running:
            try:
                # Collect system metrics
                metrics = self._collect_system_metrics()
                
                # Store metrics
                self.last_metrics = metrics
                
                # Log metrics
                self.perf_logger.info(f"System metrics: {json.dumps(metrics)}")
                
                # Check for alerts
                self._check_alerts(metrics)
                
                # Wait for next collection
                time.sleep(self.metrics_interval_seconds)
            except Exception as e:
                self.error_logger.error(f"Error collecting metrics: {e}", exc_info=True)
                time.sleep(self.metrics_interval_seconds)
    
    def _collect_system_metrics(self) -> Dict[str, Any]:
        """
        Collect system metrics
        
        Returns:
            Dictionary of system metrics
        """
        # Calculate uptime
        uptime = datetime.now() - self.start_time
        uptime_seconds = uptime.total_seconds()
        
        # Get memory usage
        import psutil
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "uptime_seconds": uptime_seconds,
            "memory_rss_mb": memory_info.rss / (1024 * 1024),
            "memory_vms_mb": memory_info.vms / (1024 * 1024),
            "cpu_percent": process.cpu_percent(),
            "thread_count": threading.active_count()
        }
    
    def _check_alerts(self, metrics: Dict[str, Any]):
        """
        Check for alert conditions
        
        Args:
            metrics: Current system metrics
        """
        # Check memory usage
        if metrics["memory_rss_mb"] > 500:  # Alert if using more than 500MB
            self._trigger_alert(
                "high_memory_usage",
                f"High memory usage: {metrics['memory_rss_mb']:.2f} MB",
                metrics
            )
        
        # Check CPU usage
        if metrics["cpu_percent"] > 80:  # Alert if CPU usage > 80%
            self._trigger_alert(
                "high_cpu_usage",
                f"High CPU usage: {metrics['cpu_percent']:.2f}%",
                metrics
            )
    
    def _trigger_alert(self, alert_type: str, message: str, data: Dict[str, Any]):
        """
        Trigger an alert
        
        Args:
            alert_type: Type of alert
            message: Alert message
            data: Alert data
        """
        # Log alert
        logger.warning(f"ALERT: {alert_type} - {message}")
        
        # Call alert handlers
        for handler in self.alert_handlers:
            try:
                handler(alert_type, message, data)
            except Exception as e:
                self.error_logger.error(f"Error in alert handler: {e}", exc_info=True)
    
    def log_trade(self, trade_data: Dict[str, Any]):
        """
        Log a trade
        
        Args:
            trade_data: Trade data to log
        """
        self.trade_logger.info(json.dumps(trade_data))
    
    def log_performance(self, performance_data: Dict[str, Any]):
        """
        Log performance metrics
        
        Args:
            performance_data: Performance data to log
        """
        self.perf_logger.info(json.dumps(performance_data))
    
    def log_error(self, message: str, exc_info=True):
        """
        Log an error
        
        Args:
            message: Error message
            exc_info: Whether to include exception info
        """
        self.error_logger.error(message, exc_info=exc_info)
    
    def log_api_request(self, method: str, path: str, status_code: int, duration_ms: float):
        """
        Log an API request
        
        Args:
            method: HTTP method
            path: Request path
            status_code: Response status code
            duration_ms: Request duration in milliseconds
        """
        self.api_logger.info(f"{method} {path} {status_code} {duration_ms:.2f}ms")
    
    def record_circuit_breaker_event(self, reason: str, portfolio_value: float, 
                                    daily_loss: Optional[float] = None, 
                                    drawdown: Optional[float] = None):
        """
        Record a circuit breaker event in the database
        
        Args:
            reason: Reason for circuit breaker
            portfolio_value: Current portfolio value
            daily_loss: Daily loss amount
            drawdown: Drawdown amount
        """
        try:
            session = get_session(self.engine)
            
            # Create circuit breaker event
            event = CircuitBreakerEvent(
                timestamp=datetime.now(),
                reason=reason,
                portfolio_value=portfolio_value,
                daily_loss=daily_loss,
                daily_loss_percent=daily_loss / portfolio_value * 100 if daily_loss else None,
                drawdown=drawdown,
                drawdown_percent=drawdown / portfolio_value * 100 if drawdown else None
            )
            
            # Add to database
            session.add(event)
            session.commit()
            
            # Log event
            logger.warning(f"Circuit breaker triggered: {reason}")
            
            # Trigger alert
            self._trigger_alert(
                "circuit_breaker",
                f"Circuit breaker triggered: {reason}",
                {
                    "reason": reason,
                    "portfolio_value": portfolio_value,
                    "daily_loss": daily_loss,
                    "daily_loss_percent": daily_loss / portfolio_value * 100 if daily_loss else None,
                    "drawdown": drawdown,
                    "drawdown_percent": drawdown / portfolio_value * 100 if drawdown else None
                }
            )
        except Exception as e:
            self.error_logger.error(f"Error recording circuit breaker event: {e}", exc_info=True)
        finally:
            session.close()
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get current system metrics
        
        Returns:
            Dictionary of system metrics
        """
        return self.last_metrics
    
    def get_log_summary(self, log_type: str, hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get summary of log entries
        
        Args:
            log_type: Type of log ('trades', 'performance', 'errors', 'api')
            hours: Number of hours to include
            
        Returns:
            List of log entries
        """
        log_file = os.path.join(self.log_dir, f"{log_type}.log")
        
        if not os.path.exists(log_file):
            return []
        
        # Calculate cutoff time
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        # Read log file
        entries = []
        with open(log_file, 'r') as f:
            for line in f:
                try:
                    # Parse timestamp from log entry
                    timestamp_str = line.split(' - ')[0]
                    timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S,%f')
                    
                    # Skip entries before cutoff time
                    if timestamp < cutoff_time:
                        continue
                    
                    # Parse log entry
                    parts = line.split(' - ', 2)
                    if len(parts) >= 3:
                        entry = {
                            'timestamp': timestamp.isoformat(),
                            'level': parts[1],
                            'message': parts[2].strip()
                        }
                        entries.append(entry)
                except Exception:
                    # Skip malformed entries
                    continue
        
        return entries


class APIRequestMiddleware:
    """Middleware for logging API requests"""
    
    def __init__(self, app, monitoring: MonitoringSystem):
        """
        Initialize middleware
        
        Args:
            app: FastAPI app
            monitoring: Monitoring system
        """
        self.app = app
        self.monitoring = monitoring
    
    async def __call__(self, scope, receive, send):
        """Process request"""
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        
        # Get request details
        method = scope["method"]
        path = scope["path"]
        
        # Record start time
        start_time = time.time()
        
        # Create a wrapper for the send function to capture the status code
        status_code = [200]  # Default status code
        
        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                status_code[0] = message["status"]
            await send(message)
        
        # Process request
        try:
            await self.app(scope, receive, send_wrapper)
        except Exception as e:
            # Log error
            self.monitoring.log_error(f"Error processing request {method} {path}: {e}")
            raise
        finally:
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000
            
            # Log request
            self.monitoring.log_api_request(method, path, status_code[0], duration_ms)
