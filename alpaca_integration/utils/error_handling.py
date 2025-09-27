"""
Error handling and recovery mechanisms for the Alpaca paper trading integration.
"""
import os
import sys
import time
import logging
import traceback
import threading
from functools import wraps
from typing import Dict, List, Any, Optional, Callable, Type, Union, Tuple
from datetime import datetime, timedelta

import requests
from alpaca_trade_api.rest import APIError

from ..config import settings
from ..utils.monitoring import MonitoringSystem

logger = logging.getLogger(__name__)

class RetryConfig:
    """Configuration for retry mechanism."""
    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        backoff_factor: float = 2.0,
        retry_exceptions: List[Type[Exception]] = None
    ):
        """
        Initialize retry configuration
        
        Args:
            max_retries: Maximum number of retry attempts
            base_delay: Initial delay between retries in seconds
            max_delay: Maximum delay between retries in seconds
            backoff_factor: Factor to multiply delay by after each retry
            retry_exceptions: List of exception types to retry on
        """
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.backoff_factor = backoff_factor
        self.retry_exceptions = retry_exceptions or [
            requests.exceptions.RequestException,
            APIError,
            ConnectionError,
            TimeoutError
        ]


class CircuitBreaker:
    """Circuit breaker pattern implementation."""
    
    # Circuit breaker states
    CLOSED = 'closed'      # Normal operation
    OPEN = 'open'          # Failing, not allowing requests
    HALF_OPEN = 'half_open'  # Testing if service is back
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 60.0,
        timeout_factor: float = 2.0,
        max_timeout: float = 300.0
    ):
        """
        Initialize circuit breaker
        
        Args:
            failure_threshold: Number of failures before opening circuit
            recovery_timeout: Time in seconds to wait before trying again
            timeout_factor: Factor to multiply timeout by after each failure
            max_timeout: Maximum timeout in seconds
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.timeout_factor = timeout_factor
        self.max_timeout = max_timeout
        
        self.state = self.CLOSED
        self.failure_count = 0
        self.last_failure_time = None
        self.current_timeout = recovery_timeout
    
    def record_success(self):
        """Record a successful operation."""
        if self.state == self.HALF_OPEN:
            # Service is back, reset circuit breaker
            self.state = self.CLOSED
            self.failure_count = 0
            self.current_timeout = self.recovery_timeout
            logger.info("Circuit breaker reset after successful operation")
    
    def record_failure(self):
        """Record a failed operation."""
        self.last_failure_time = datetime.now()
        
        if self.state == self.CLOSED:
            self.failure_count += 1
            
            if self.failure_count >= self.failure_threshold:
                # Too many failures, open circuit
                self.state = self.OPEN
                logger.warning(f"Circuit breaker opened after {self.failure_count} failures")
        
        elif self.state == self.HALF_OPEN:
            # Failed again, back to open state with increased timeout
            self.state = self.OPEN
            self.current_timeout = min(self.current_timeout * self.timeout_factor, self.max_timeout)
            logger.warning(f"Circuit breaker reopened after test failure, timeout increased to {self.current_timeout}s")
    
    def allow_request(self) -> bool:
        """
        Check if request is allowed
        
        Returns:
            True if request is allowed, False otherwise
        """
        if self.state == self.CLOSED:
            return True
        
        if self.state == self.OPEN:
            # Check if recovery timeout has elapsed
            if self.last_failure_time and (datetime.now() - self.last_failure_time).total_seconds() > self.current_timeout:
                # Try one request
                self.state = self.HALF_OPEN
                logger.info("Circuit breaker half-open, testing service")
                return True
            return False
        
        # Half-open state allows one request
        return True
    
    def reset(self):
        """Reset circuit breaker to closed state."""
        self.state = self.CLOSED
        self.failure_count = 0
        self.current_timeout = self.recovery_timeout
        logger.info("Circuit breaker manually reset")


class ErrorHandler:
    """
    Error handling and recovery mechanisms.
    Implements retry logic, circuit breakers, and fallback strategies.
    """
    
    def __init__(self, monitoring_system: Optional[MonitoringSystem] = None):
        """
        Initialize error handler
        
        Args:
            monitoring_system: Monitoring system for logging errors
        """
        self.monitoring = monitoring_system
        
        # Circuit breakers for different services
        self.circuit_breakers = {
            'alpaca_api': CircuitBreaker(failure_threshold=5, recovery_timeout=60.0),
            'market_data': CircuitBreaker(failure_threshold=3, recovery_timeout=30.0),
            'database': CircuitBreaker(failure_threshold=3, recovery_timeout=30.0)
        }
        
        # Default retry configuration
        self.default_retry_config = RetryConfig()
        
        logger.info("Error handler initialized")
    
    def retry(
        self,
        service_name: str = None,
        retry_config: RetryConfig = None,
        fallback_func: Callable = None
    ):
        """
        Decorator for retry logic with circuit breaker
        
        Args:
            service_name: Name of service for circuit breaker
            retry_config: Retry configuration
            fallback_func: Fallback function to call if all retries fail
            
        Returns:
            Decorated function
        """
        config = retry_config or self.default_retry_config
        
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Check circuit breaker if service name provided
                if service_name and service_name in self.circuit_breakers:
                    circuit_breaker = self.circuit_breakers[service_name]
                    if not circuit_breaker.allow_request():
                        logger.warning(f"Circuit breaker for {service_name} is open, request blocked")
                        if fallback_func:
                            return fallback_func(*args, **kwargs)
                        raise ServiceUnavailableError(f"Service {service_name} is unavailable")
                
                # Initialize variables
                retries = 0
                delay = config.base_delay
                
                # Retry loop
                while True:
                    try:
                        result = func(*args, **kwargs)
                        
                        # Record success if using circuit breaker
                        if service_name and service_name in self.circuit_breakers:
                            self.circuit_breakers[service_name].record_success()
                        
                        return result
                    
                    except tuple(config.retry_exceptions) as e:
                        retries += 1
                        
                        # Record failure if using circuit breaker
                        if service_name and service_name in self.circuit_breakers:
                            self.circuit_breakers[service_name].record_failure()
                        
                        # Log error
                        logger.warning(
                            f"Retry {retries}/{config.max_retries} for {func.__name__}: {str(e)}"
                        )
                        
                        # Log to monitoring system if available
                        if self.monitoring:
                            self.monitoring.log_error(
                                f"Retry {retries}/{config.max_retries} for {func.__name__}: {str(e)}"
                            )
                        
                        # Check if max retries reached
                        if retries >= config.max_retries:
                            logger.error(
                                f"Max retries ({config.max_retries}) reached for {func.__name__}"
                            )
                            
                            # Try fallback if provided
                            if fallback_func:
                                logger.info(f"Using fallback for {func.__name__}")
                                return fallback_func(*args, **kwargs)
                            
                            # Re-raise the exception
                            raise
                        
                        # Wait before next retry with exponential backoff
                        time.sleep(min(delay, config.max_delay))
                        delay *= config.backoff_factor
                    
                    except Exception as e:
                        # Non-retryable exception
                        logger.error(f"Non-retryable error in {func.__name__}: {str(e)}")
                        
                        # Log to monitoring system if available
                        if self.monitoring:
                            self.monitoring.log_error(
                                f"Error in {func.__name__}: {str(e)}",
                                exc_info=True
                            )
                        
                        # Try fallback if provided
                        if fallback_func:
                            logger.info(f"Using fallback for {func.__name__}")
                            return fallback_func(*args, **kwargs)
                        
                        # Re-raise the exception
                        raise
            
            return wrapper
        
        return decorator
    
    def handle_api_error(self, error: APIError) -> Tuple[int, str]:
        """
        Handle Alpaca API error
        
        Args:
            error: Alpaca API error
            
        Returns:
            Tuple of (status_code, error_message)
        """
        status_code = error.status_code
        error_message = str(error)
        
        # Log error
        logger.error(f"Alpaca API error ({status_code}): {error_message}")
        
        # Log to monitoring system if available
        if self.monitoring:
            self.monitoring.log_error(f"Alpaca API error ({status_code}): {error_message}")
        
        # Handle specific error codes
        if status_code == 401:
            return status_code, "Authentication failed. Check your API keys."
        elif status_code == 403:
            return status_code, "Permission denied. Your API key may not have the required permissions."
        elif status_code == 404:
            return status_code, "Resource not found."
        elif status_code == 422:
            return status_code, "Validation error. Check your request parameters."
        elif status_code == 429:
            return status_code, "Rate limit exceeded. Please try again later."
        elif status_code >= 500:
            return status_code, "Alpaca server error. Please try again later."
        else:
            return status_code, error_message
    
    def handle_connection_error(self, error: Exception) -> str:
        """
        Handle connection error
        
        Args:
            error: Connection error
            
        Returns:
            Error message
        """
        error_message = str(error)
        
        # Log error
        logger.error(f"Connection error: {error_message}")
        
        # Log to monitoring system if available
        if self.monitoring:
            self.monitoring.log_error(f"Connection error: {error_message}")
        
        return "Connection error. Please check your internet connection and try again."
    
    def handle_timeout_error(self, error: Exception) -> str:
        """
        Handle timeout error
        
        Args:
            error: Timeout error
            
        Returns:
            Error message
        """
        error_message = str(error)
        
        # Log error
        logger.error(f"Timeout error: {error_message}")
        
        # Log to monitoring system if available
        if self.monitoring:
            self.monitoring.log_error(f"Timeout error: {error_message}")
        
        return "Request timed out. Please try again later."
    
    def handle_validation_error(self, error: Exception) -> Dict[str, Any]:
        """
        Handle validation error
        
        Args:
            error: Validation error
            
        Returns:
            Error details
        """
        error_message = str(error)
        
        # Log error
        logger.error(f"Validation error: {error_message}")
        
        # Log to monitoring system if available
        if self.monitoring:
            self.monitoring.log_error(f"Validation error: {error_message}")
        
        # Extract field errors if available
        field_errors = {}
        if hasattr(error, 'errors'):
            for err in error.errors():
                loc = '.'.join(err['loc'])
                field_errors[loc] = err['msg']
        
        return {
            "message": "Validation error",
            "detail": error_message,
            "field_errors": field_errors
        }
    
    def handle_database_error(self, error: Exception) -> str:
        """
        Handle database error
        
        Args:
            error: Database error
            
        Returns:
            Error message
        """
        error_message = str(error)
        
        # Log error
        logger.error(f"Database error: {error_message}")
        
        # Log to monitoring system if available
        if self.monitoring:
            self.monitoring.log_error(f"Database error: {error_message}", exc_info=True)
        
        # Record failure in circuit breaker
        self.circuit_breakers['database'].record_failure()
        
        return "Database error. Please try again later."
    
    def handle_unknown_error(self, error: Exception) -> str:
        """
        Handle unknown error
        
        Args:
            error: Unknown error
            
        Returns:
            Error message
        """
        error_message = str(error)
        
        # Log error with traceback
        logger.error(f"Unknown error: {error_message}")
        logger.error(traceback.format_exc())
        
        # Log to monitoring system if available
        if self.monitoring:
            self.monitoring.log_error(f"Unknown error: {error_message}", exc_info=True)
        
        return "An unexpected error occurred. Please try again later."
    
    def reset_circuit_breaker(self, service_name: str) -> bool:
        """
        Reset circuit breaker for a service
        
        Args:
            service_name: Name of service
            
        Returns:
            True if reset successful, False otherwise
        """
        if service_name in self.circuit_breakers:
            self.circuit_breakers[service_name].reset()
            logger.info(f"Circuit breaker for {service_name} reset")
            return True
        else:
            logger.warning(f"Circuit breaker for {service_name} not found")
            return False
    
    def get_circuit_breaker_status(self) -> Dict[str, str]:
        """
        Get status of all circuit breakers
        
        Returns:
            Dictionary of service names and their circuit breaker states
        """
        return {
            name: breaker.state
            for name, breaker in self.circuit_breakers.items()
        }


class ServiceUnavailableError(Exception):
    """Exception raised when a service is unavailable."""
    pass


class FallbackStrategies:
    """
    Fallback strategies for different operations.
    """
    
    @staticmethod
    def get_account_fallback(*args, **kwargs) -> Dict[str, Any]:
        """
        Fallback for get_account
        
        Returns:
            Default account data
        """
        logger.warning("Using fallback for get_account")
        return {
            'id': 'fallback_account',
            'cash': 0.0,
            'portfolio_value': 0.0,
            'equity': 0.0,
            'buying_power': 0.0,
            'status': 'ACTIVE',
            'trading_blocked': False,
            'transfers_blocked': False,
            'account_blocked': False
        }
    
    @staticmethod
    def get_positions_fallback(*args, **kwargs) -> List[Dict[str, Any]]:
        """
        Fallback for get_positions
        
        Returns:
            Empty positions list
        """
        logger.warning("Using fallback for get_positions")
        return []
    
    @staticmethod
    def get_orders_fallback(*args, **kwargs) -> List[Dict[str, Any]]:
        """
        Fallback for get_orders
        
        Returns:
            Empty orders list
        """
        logger.warning("Using fallback for get_orders")
        return []
    
    @staticmethod
    def get_latest_quote_fallback(symbol: str, *args, **kwargs) -> Dict[str, Any]:
        """
        Fallback for get_latest_quote
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Default quote data
        """
        logger.warning(f"Using fallback for get_latest_quote for {symbol}")
        return {
            'symbol': symbol,
            'ask_price': 0.0,
            'ask_size': 0,
            'bid_price': 0.0,
            'bid_size': 0,
            'timestamp': datetime.now().timestamp() * 1000000000  # nanoseconds
        }
    
    @staticmethod
    def get_bars_fallback(symbol: str, *args, **kwargs) -> List[Dict[str, Any]]:
        """
        Fallback for get_bars
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Empty bars list
        """
        logger.warning(f"Using fallback for get_bars for {symbol}")
        return []
    
    @staticmethod
    def get_clock_fallback(*args, **kwargs) -> Dict[str, Any]:
        """
        Fallback for get_clock
        
        Returns:
            Default clock data
        """
        logger.warning("Using fallback for get_clock")
        now = datetime.now()
        market_open = now.replace(hour=9, minute=30, second=0, microsecond=0)
        market_close = now.replace(hour=16, minute=0, second=0, microsecond=0)
        
        # Assume market is closed outside of 9:30 AM - 4:00 PM
        is_open = (
            now.weekday() < 5 and  # Monday to Friday
            market_open <= now <= market_close
        )
        
        # Calculate next open (next weekday at 9:30 AM)
        next_open = market_open
        if now >= market_close or now.weekday() >= 5:
            # After market close or weekend
            days_to_add = 1
            if now.weekday() >= 5:
                days_to_add = 7 - now.weekday() + 1  # Next Monday
            next_open = (now + timedelta(days=days_to_add)).replace(
                hour=9, minute=30, second=0, microsecond=0
            )
        
        # Calculate next close
        next_close = market_close
        if now >= market_close or now.weekday() >= 5:
            # After market close or weekend
            days_to_add = 1
            if now.weekday() >= 5:
                days_to_add = 7 - now.weekday() + 1  # Next Monday
            next_close = (now + timedelta(days=days_to_add)).replace(
                hour=16, minute=0, second=0, microsecond=0
            )
        
        return {
            'is_open': is_open,
            'next_open': next_open.isoformat(),
            'next_close': next_close.isoformat(),
            'timestamp': now.isoformat()
        }


# Global error handler instance
error_handler = ErrorHandler()
