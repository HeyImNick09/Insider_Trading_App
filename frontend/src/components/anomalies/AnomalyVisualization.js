import React, { useState, useEffect, useMemo } from 'react';
import { 
  Card, CardContent, Typography, Grid, Box, 
  Tabs, Tab, CircularProgress, Chip, Divider 
} from '@mui/material';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, 
  Legend, ResponsiveContainer, ScatterChart, Scatter,
  ZAxis, Cell, PieChart, Pie, Sector
} from 'recharts';
import { useTheme } from '@mui/material/styles';
import ErrorIcon from '@mui/icons-material/Error';
import WarningIcon from '@mui/icons-material/Warning';
import InfoIcon from '@mui/icons-material/Info';

// Dynamic import for performance optimization
import { 
  DynamicBarChart, 
  DynamicScatterChart,
  DynamicPieChart,
  preloadBarChart,
  preloadScatterChart,
  preloadPieChart
} from '../charts/DynamicCharts';

const severityColors = {
  critical: '#d32f2f', // red
  high: '#f57c00',     // orange
  medium: '#ffb74d',   // light orange
  low: '#81c784'       // green
};

const anomalyTypeColors = {
  volume: '#3f51b5',   // indigo
  timing: '#9c27b0',   // purple
  cluster: '#00acc1',  // cyan
  pattern: '#43a047'   // green
};

const AnomalyVisualization = ({ anomalyData, loading, error }) => {
  const theme = useTheme();
  const [tabValue, setTabValue] = useState(0);
  const [activeIndex, setActiveIndex] = useState(0);

  // Preload chart components when component mounts
  useEffect(() => {
    preloadBarChart();
    preloadScatterChart();
    preloadPieChart();
  }, []);

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
    
    // Preload charts when switching tabs for better UX
    if (newValue === 0) preloadBarChart();
    if (newValue === 1) preloadScatterChart();
    if (newValue === 2) preloadPieChart();
  };

  // Prepare data for severity distribution chart
  const severityData = useMemo(() => {
    if (!anomalyData?.anomalies) return [];
    
    const counts = {
      critical: 0,
      high: 0,
      medium: 0,
      low: 0
    };
    
    anomalyData.anomalies.forEach(anomaly => {
      counts[anomaly.anomaly_score.severity] += 1;
    });
    
    return Object.keys(counts).map(severity => ({
      name: severity.charAt(0).toUpperCase() + severity.slice(1),
      count: counts[severity],
      color: severityColors[severity]
    }));
  }, [anomalyData]);

  // Prepare data for anomaly type distribution chart
  const typeData = useMemo(() => {
    if (!anomalyData?.anomalies_by_type) return [];
    
    return Object.keys(anomalyData.anomalies_by_type).map(type => ({
      name: type.charAt(0).toUpperCase() + type.slice(1),
      count: anomalyData.anomalies_by_type[type].length,
      color: anomalyTypeColors[type]
    }));
  }, [anomalyData]);

  // Prepare data for scatter plot (value vs score)
  const scatterData = useMemo(() => {
    if (!anomalyData?.anomalies) return [];
    
    return anomalyData.anomalies.map(anomaly => ({
      x: anomaly.total_value,
      y: anomaly.anomaly_score.score,
      z: anomaly.shares_traded,
      name: anomaly.company_name,
      type: anomaly.anomaly_type,
      severity: anomaly.anomaly_score.severity,
      insider: anomaly.insider_name
    }));
  }, [anomalyData]);

  // Custom active shape for pie chart
  const renderActiveShape = (props) => {
    const RADIAN = Math.PI / 180;
    const { cx, cy, midAngle, innerRadius, outerRadius, startAngle, endAngle,
      fill, payload, percent, value } = props;
    const sin = Math.sin(-RADIAN * midAngle);
    const cos = Math.cos(-RADIAN * midAngle);
    const sx = cx + (outerRadius + 10) * cos;
    const sy = cy + (outerRadius + 10) * sin;
    const mx = cx + (outerRadius + 30) * cos;
    const my = cy + (outerRadius + 30) * sin;
    const ex = mx + (cos >= 0 ? 1 : -1) * 22;
    const ey = my;
    const textAnchor = cos >= 0 ? 'start' : 'end';

    return (
      <g>
        <text x={cx} y={cy} dy={8} textAnchor="middle" fill={fill}>
          {payload.name}
        </text>
        <Sector
          cx={cx}
          cy={cy}
          innerRadius={innerRadius}
          outerRadius={outerRadius}
          startAngle={startAngle}
          endAngle={endAngle}
          fill={fill}
        />
        <Sector
          cx={cx}
          cy={cy}
          startAngle={startAngle}
          endAngle={endAngle}
          innerRadius={outerRadius + 6}
          outerRadius={outerRadius + 10}
          fill={fill}
        />
        <path d={`M${sx},${sy}L${mx},${my}L${ex},${ey}`} stroke={fill} fill="none" />
        <circle cx={ex} cy={ey} r={2} fill={fill} stroke="none" />
        <text x={ex + (cos >= 0 ? 1 : -1) * 12} y={ey} textAnchor={textAnchor} fill="#333">{`${value} anomalies`}</text>
        <text x={ex + (cos >= 0 ? 1 : -1) * 12} y={ey} dy={18} textAnchor={textAnchor} fill="#999">
          {`(${(percent * 100).toFixed(2)}%)`}
        </text>
      </g>
    );
  };

  const onPieEnter = (_, index) => {
    setActiveIndex(index);
  };

  // Custom tooltip for scatter chart
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <Box sx={{ bgcolor: 'background.paper', p: 2, border: `1px solid ${theme.palette.divider}`, borderRadius: 1 }}>
          <Typography variant="subtitle2">{data.name}</Typography>
          <Typography variant="body2">Insider: {data.insider}</Typography>
          <Typography variant="body2">Value: ${data.x.toLocaleString()}</Typography>
          <Typography variant="body2">Anomaly Score: {data.y.toFixed(2)}</Typography>
          <Typography variant="body2">Shares: {data.z.toLocaleString()}</Typography>
          <Chip 
            size="small" 
            label={data.type} 
            sx={{ 
              bgcolor: anomalyTypeColors[data.type], 
              color: 'white',
              mt: 1,
              mr: 1
            }} 
          />
          <Chip 
            size="small" 
            label={data.severity} 
            sx={{ 
              bgcolor: severityColors[data.severity], 
              color: 'white',
              mt: 1
            }} 
          />
        </Box>
      );
    }
    return null;
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ p: 2, textAlign: 'center' }}>
        <ErrorIcon color="error" sx={{ fontSize: 40 }} />
        <Typography color="error" variant="h6">
          Error loading anomaly data
        </Typography>
        <Typography color="textSecondary">
          {error.message || 'Please try again later'}
        </Typography>
      </Box>
    );
  }

  if (!anomalyData || !anomalyData.anomalies || anomalyData.anomalies.length === 0) {
    return (
      <Box sx={{ p: 2, textAlign: 'center' }}>
        <InfoIcon color="info" sx={{ fontSize: 40 }} />
        <Typography variant="h6">
          No anomalies detected
        </Typography>
        <Typography color="textSecondary">
          The system hasn't detected any unusual trading patterns yet
        </Typography>
      </Box>
    );
  }

  return (
    <Card>
      <CardContent>
        <Box sx={{ mb: 2 }}>
          <Grid container alignItems="center" spacing={2}>
            <Grid item>
              <WarningIcon color="warning" />
            </Grid>
            <Grid item xs>
              <Typography variant="h6" component="div">
                Anomaly Detection Results
              </Typography>
            </Grid>
            <Grid item>
              <Chip 
                label={`${anomalyData.total_anomalies_found} anomalies found`} 
                color="warning" 
                variant="outlined" 
              />
            </Grid>
          </Grid>
        </Box>
        
        <Divider sx={{ mb: 2 }} />
        
        <Tabs
          value={tabValue}
          onChange={handleTabChange}
          indicatorColor="primary"
          textColor="primary"
          variant="fullWidth"
          aria-label="anomaly visualization tabs"
        >
          <Tab label="Severity Distribution" />
          <Tab label="Value vs. Score" />
          <Tab label="Anomaly Types" />
        </Tabs>
        
        <Box sx={{ mt: 2, height: 400 }}>
          {tabValue === 0 && (
            <ResponsiveContainer width="100%" height="100%">
              <DynamicBarChart
                data={severityData}
                margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="count" name="Number of Anomalies">
                  {severityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </DynamicBarChart>
            </ResponsiveContainer>
          )}
          
          {tabValue === 1 && (
            <ResponsiveContainer width="100%" height="100%">
              <DynamicScatterChart
                margin={{ top: 20, right: 20, bottom: 20, left: 20 }}
              >
                <CartesianGrid />
                <XAxis 
                  type="number" 
                  dataKey="x" 
                  name="Trade Value" 
                  unit="$"
                  tickFormatter={tick => `$${(tick/1000000).toFixed(1)}M`}
                  label={{ value: 'Trade Value (USD)', position: 'bottom', offset: 0 }}
                />
                <YAxis 
                  type="number" 
                  dataKey="y" 
                  name="Anomaly Score"
                  label={{ value: 'Anomaly Score', angle: -90, position: 'left' }}
                />
                <ZAxis 
                  type="number" 
                  dataKey="z" 
                  range={[50, 400]} 
                  name="Shares Traded" 
                />
                <Tooltip content={<CustomTooltip />} />
                <Legend />
                {Object.keys(anomalyTypeColors).map(type => (
                  <Scatter 
                    key={type}
                    name={type.charAt(0).toUpperCase() + type.slice(1)} 
                    data={scatterData.filter(d => d.type === type)}
                    fill={anomalyTypeColors[type]} 
                  />
                ))}
              </DynamicScatterChart>
            </ResponsiveContainer>
          )}
          
          {tabValue === 2 && (
            <ResponsiveContainer width="100%" height="100%">
              <DynamicPieChart>
                <Pie
                  activeIndex={activeIndex}
                  activeShape={renderActiveShape}
                  data={typeData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="count"
                  onMouseEnter={onPieEnter}
                >
                  {typeData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
              </DynamicPieChart>
            </ResponsiveContainer>
          )}
        </Box>
      </CardContent>
    </Card>
  );
};

export default AnomalyVisualization;
