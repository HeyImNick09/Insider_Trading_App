import React, { useState, useEffect } from 'react';
import { 
  Box, 
  Typography, 
  Paper, 
  Accordion, 
  AccordionSummary, 
  AccordionDetails,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  IconButton,
  Tooltip
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import RefreshIcon from '@mui/icons-material/Refresh';
import MemoryIcon from '@mui/icons-material/Memory';
import SpeedIcon from '@mui/icons-material/Speed';
import CodeIcon from '@mui/icons-material/Code';
import ApiIcon from '@mui/icons-material/Api';
import { runPerformanceAudit } from '../utils/performanceAudit';

/**
 * Performance Monitor Component
 * 
 * A development tool that displays real-time performance metrics
 * and provides insights for optimization.
 */
const PerformanceMonitor = () => {
  const [expanded, setExpanded] = useState(false);
  const [metrics, setMetrics] = useState({});
  const [components, setComponents] = useState({});
  const [apiCalls, setApiCalls] = useState({});
  const [recommendations, setRecommendations] = useState([]);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  // Only show in development mode
  if (process.env.NODE_ENV !== 'development') {
    return null;
  }

  // Run initial performance audit
  useEffect(() => {
    runAudit();
  }, []);

  // Run performance audit
  const runAudit = async () => {
    setIsLoading(true);
    try {
      const results = await runPerformanceAudit();
      
      setMetrics(results.metrics || {});
      setComponents(results.components || {});
      setApiCalls(results.apiEndpoints || {});
      setRecommendations(results.recommendations || []);
      setLastUpdated(new Date());
    } catch (error) {
      console.error('Error running performance audit:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Format milliseconds to readable format
  const formatTime = (ms) => {
    if (!ms) return 'N/A';
    return `${Math.round(ms)}ms`;
  };

  // Get status color based on value
  const getStatusColor = (metric, value) => {
    if (!value) return 'default';
    
    switch (metric) {
      case 'FCP':
        return value < 1000 ? 'success' : value < 2000 ? 'warning' : 'error';
      case 'LCP':
        return value < 2500 ? 'success' : value < 4000 ? 'warning' : 'error';
      case 'FID':
        return value < 100 ? 'success' : value < 300 ? 'warning' : 'error';
      case 'CLS':
        return value < 0.1 ? 'success' : value < 0.25 ? 'warning' : 'error';
      case 'TTI':
        return value < 3500 ? 'success' : value < 7500 ? 'warning' : 'error';
      default:
        return 'default';
    }
  };

  // Get metric name
  const getMetricName = (metric) => {
    const metricNames = {
      FCP: 'First Contentful Paint',
      LCP: 'Largest Contentful Paint',
      FID: 'First Input Delay',
      CLS: 'Cumulative Layout Shift',
      TTI: 'Time to Interactive',
      domComplete: 'DOM Complete',
      domInteractive: 'DOM Interactive',
      loadEventEnd: 'Load Complete',
      domContentLoadedEventEnd: 'DOM Content Loaded'
    };
    
    return metricNames[metric] || metric;
  };

  return (
    <Box
      sx={{
        position: 'fixed',
        bottom: 0,
        right: 0,
        zIndex: 9999,
        width: expanded ? '400px' : 'auto',
        maxHeight: expanded ? '80vh' : 'auto',
        transition: 'width 0.3s ease',
        opacity: 0.95
      }}
    >
      {!expanded ? (
        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', p: 1 }}>
          <Tooltip title="Open Performance Monitor">
            <IconButton 
              color="primary" 
              onClick={() => setExpanded(true)}
              sx={{ 
                bgcolor: 'background.paper', 
                boxShadow: 2,
                mb: 1
              }}
            >
              <SpeedIcon />
            </IconButton>
          </Tooltip>
        </Box>
      ) : (
        <Paper 
          elevation={3} 
          sx={{ 
            p: 2, 
            overflow: 'auto',
            maxHeight: '80vh'
          }}
        >
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="h6" component="h2" sx={{ display: 'flex', alignItems: 'center' }}>
              <SpeedIcon sx={{ mr: 1 }} />
              Performance Monitor
            </Typography>
            <Box>
              <Tooltip title="Refresh Metrics">
                <IconButton 
                  size="small" 
                  onClick={runAudit}
                  disabled={isLoading}
                >
                  <RefreshIcon />
                </IconButton>
              </Tooltip>
              <Tooltip title="Close">
                <IconButton 
                  size="small" 
                  onClick={() => setExpanded(false)}
                >
                  <ExpandMoreIcon />
                </IconButton>
              </Tooltip>
            </Box>
          </Box>
          
          <Typography variant="caption" color="text.secondary" display="block" gutterBottom>
            Last updated: {lastUpdated ? lastUpdated.toLocaleTimeString() : 'Never'}
          </Typography>
          
          {/* Core Web Vitals */}
          <Accordion defaultExpanded>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography sx={{ display: 'flex', alignItems: 'center' }}>
                <SpeedIcon sx={{ mr: 1, fontSize: '1.2rem' }} />
                Core Web Vitals
              </Typography>
            </AccordionSummary>
            <AccordionDetails>
              <TableContainer component={Paper} variant="outlined">
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Metric</TableCell>
                      <TableCell align="right">Value</TableCell>
                      <TableCell align="right">Status</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {Object.entries(metrics).map(([metric, value]) => (
                      <TableRow key={metric}>
                        <TableCell component="th" scope="row">
                          <Tooltip title={getMetricName(metric)}>
                            <Typography variant="body2">{metric}</Typography>
                          </Tooltip>
                        </TableCell>
                        <TableCell align="right">{formatTime(value)}</TableCell>
                        <TableCell align="right">
                          <Chip 
                            label={getStatusColor(metric, value) === 'success' ? 'Good' : 
                                  getStatusColor(metric, value) === 'warning' ? 'Needs Improvement' : 'Poor'}
                            color={getStatusColor(metric, value)}
                            size="small"
                          />
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </AccordionDetails>
          </Accordion>
          
          {/* Component Performance */}
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography sx={{ display: 'flex', alignItems: 'center' }}>
                <CodeIcon sx={{ mr: 1, fontSize: '1.2rem' }} />
                Component Performance
              </Typography>
            </AccordionSummary>
            <AccordionDetails>
              <TableContainer component={Paper} variant="outlined">
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Component</TableCell>
                      <TableCell align="right">Render Time</TableCell>
                      <TableCell align="right">Re-renders</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {Object.entries(components).map(([component, data]) => (
                      <TableRow key={component}>
                        <TableCell component="th" scope="row">
                          <Typography variant="body2">{component}</Typography>
                        </TableCell>
                        <TableCell align="right">
                          {formatTime(data.renderTime)}
                        </TableCell>
                        <TableCell align="right">
                          <Chip 
                            label={data.reRenderCount}
                            color={data.reRenderCount > 3 ? 'warning' : 'default'}
                            size="small"
                          />
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </AccordionDetails>
          </Accordion>
          
          {/* API Performance */}
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography sx={{ display: 'flex', alignItems: 'center' }}>
                <ApiIcon sx={{ mr: 1, fontSize: '1.2rem' }} />
                API Performance
              </Typography>
            </AccordionSummary>
            <AccordionDetails>
              <TableContainer component={Paper} variant="outlined">
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Endpoint</TableCell>
                      <TableCell align="right">Response Time</TableCell>
                      <TableCell align="right">Size</TableCell>
                      <TableCell align="right">Cached</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {Object.entries(apiCalls).map(([endpoint, data]) => (
                      <TableRow key={endpoint}>
                        <TableCell component="th" scope="row">
                          <Typography variant="body2" sx={{ fontSize: '0.75rem' }}>
                            {endpoint}
                          </Typography>
                        </TableCell>
                        <TableCell align="right">
                          <Chip 
                            label={formatTime(data.responseTime)}
                            color={data.responseTime > 300 ? 'warning' : 'default'}
                            size="small"
                          />
                        </TableCell>
                        <TableCell align="right">
                          {data.size}KB
                        </TableCell>
                        <TableCell align="right">
                          {data.cached ? 'Yes' : 'No'}
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </AccordionDetails>
          </Accordion>
          
          {/* Recommendations */}
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography sx={{ display: 'flex', alignItems: 'center' }}>
                <MemoryIcon sx={{ mr: 1, fontSize: '1.2rem' }} />
                Optimization Recommendations
              </Typography>
            </AccordionSummary>
            <AccordionDetails>
              {recommendations.length > 0 ? (
                recommendations.map((rec, index) => (
                  <Paper 
                    key={index} 
                    variant="outlined" 
                    sx={{ p: 1, mb: 1, bgcolor: 'background.default' }}
                  >
                    <Typography variant="subtitle2" gutterBottom>
                      {rec.issue}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      {rec.recommendation}
                    </Typography>
                    {rec.component && (
                      <Chip 
                        label={`Component: ${rec.component}`}
                        size="small"
                        sx={{ mr: 0.5, mt: 0.5 }}
                      />
                    )}
                    {rec.endpoint && (
                      <Chip 
                        label={`API: ${rec.endpoint}`}
                        size="small"
                        sx={{ mr: 0.5, mt: 0.5 }}
                      />
                    )}
                    {rec.metric && (
                      <Chip 
                        label={`Metric: ${rec.metric}`}
                        size="small"
                        sx={{ mr: 0.5, mt: 0.5 }}
                      />
                    )}
                  </Paper>
                ))
              ) : (
                <Typography variant="body2" color="text.secondary">
                  No recommendations available. Run an audit to generate recommendations.
                </Typography>
              )}
            </AccordionDetails>
          </Accordion>
        </Paper>
      )}
    </Box>
  );
};

export default PerformanceMonitor;
