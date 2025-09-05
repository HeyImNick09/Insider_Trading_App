"""
Completely isolated test for metrics middleware
"""
import asyncio
import unittest
from unittest.mock import patch, MagicMock, AsyncMock

# Import the middleware directly
from app.middleware.metrics_middleware import PrometheusMiddleware


class TestPrometheusMiddlewareIsolated(unittest.TestCase):
    """Isolated test cases for PrometheusMiddleware"""

    def setUp(self):
        """Setup test app and middleware"""
        self.app = MagicMock()
        self.middleware = PrometheusMiddleware(self.app)

    def test_skip_metrics_endpoint(self):
        """Test that middleware skips the metrics endpoint"""
        # Create mock request for metrics endpoint
        request = MagicMock()
        request.method = "GET"
        request.url = MagicMock()
        request.url.path = "/api/v1/metrics"
        
        # Create mock response
        mock_response = MagicMock()
        
        # Create mock call_next function
        async def mock_call_next(req):
            return mock_response
        
        # Mock the record functions
        with patch('app.api.v1.endpoints.metrics.record_request_start') as mock_start, \
             patch('app.api.v1.endpoints.metrics.record_request_end') as mock_end:
            
            # Call the middleware
            response = asyncio.run(self.middleware.dispatch(request, mock_call_next))
            
            # Verify metrics functions were not called
            mock_start.assert_not_called()
            mock_end.assert_not_called()
            
            # Verify response was returned
            self.assertEqual(response, mock_response)

    def test_successful_request(self):
        """Test middleware with successful request"""
        # Create mock request
        request = MagicMock()
        request.method = "GET"
        request.url = MagicMock()
        request.url.path = "/api/v1/test"
        
        # Create mock response with status code
        mock_response = MagicMock()
        mock_response.status_code = 200
        
        # Create mock call_next function
        async def mock_call_next(req):
            return mock_response
        
        # Mock the record functions and time
        with patch('app.api.v1.endpoints.metrics.record_request_start') as mock_start, \
             patch('app.api.v1.endpoints.metrics.record_request_end') as mock_end, \
             patch('time.time', side_effect=[100.0, 100.5]):  # Mock start and end times
            
            # Call the middleware
            response = asyncio.run(self.middleware.dispatch(request, mock_call_next))
            
            # Verify metrics functions were called
            mock_start.assert_called_once_with(method="GET", endpoint="/api/v1/test")
            mock_end.assert_called_once_with(
                method="GET", 
                endpoint="/api/v1/test", 
                status_code=200, 
                duration=0.5  # 100.5 - 100.0
            )
            
            # Verify response was returned
            self.assertEqual(response, mock_response)

    def test_exception_handling(self):
        """Test middleware when an exception occurs"""
        # Create mock request
        request = MagicMock()
        request.method = "GET"
        request.url = MagicMock()
        request.url.path = "/api/v1/error"
        
        # Create mock call_next function that raises an exception
        async def mock_call_next(req):
            raise ValueError("Test error")
        
        # Mock the record functions and time
        with patch('app.api.v1.endpoints.metrics.record_request_start') as mock_start, \
             patch('app.api.v1.endpoints.metrics.record_request_end') as mock_end, \
             patch('time.time', side_effect=[100.0, 100.5]):  # Mock start and end times
            
            # Call the middleware and expect exception
            with self.assertRaises(ValueError):
                asyncio.run(self.middleware.dispatch(request, mock_call_next))
            
            # Verify metrics functions were called
            mock_start.assert_called_once_with(method="GET", endpoint="/api/v1/error")
            mock_end.assert_called_once_with(
                method="GET", 
                endpoint="/api/v1/error", 
                status_code=500,  # Error status code
                duration=0.5  # 100.5 - 100.0
            )


if __name__ == "__main__":
    unittest.main()
