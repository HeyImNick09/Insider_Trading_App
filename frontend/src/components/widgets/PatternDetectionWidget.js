import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  CardHeader,
  Divider,
  Typography,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Chip,
  CircularProgress,
  Button,
  Menu,
  MenuItem,
  IconButton,
  Tooltip,
  Alert,
  Collapse,
} from '@mui/material';
import {
  TrendingUp as TrendingUpIcon,
  Group as GroupIcon,
  Timeline as TimelineIcon,
  Business as BusinessIcon,
  BarChart as BarChartIcon,
  FilterList as FilterListIcon,
  MoreVert as MoreVertIcon,
  InfoOutlined as InfoIcon,
  ArrowDropDown as ArrowDropDownIcon,
  CheckCircle as CheckCircleIcon,
  Warning as WarningIcon,
} from '@mui/icons-material';
import axios from 'axios';
import { format } from 'date-fns';
import { 
  analyzeAllPatterns,
  detectClusterActivity,
  detectUnusualVolume,
  detectInsiderConsensus,
  detectExecutiveActivity,
  detectBuyTheDip
} from '../../utils/patternDetection';

// Mock data for development - will be replaced with API calls
const mockTrades = [
  {
    id: 1,
    ticker: 'AAPL',
    company_name: 'Apple Inc.',
    insider_id: 101,
    insider_name: 'Tim Cook',
    insider_title: 'CEO',
    transaction_type: 'SELL',
    shares_traded: 50000,
    share_price: 175.25,
    total_value: 8762500,
    transaction_date: '2023-05-15T00:00:00Z',
  },
  {
    id: 2,
    ticker: 'AAPL',
    company_name: 'Apple Inc.',
    insider_id: 102,
    insider_name: 'Luca Maestri',
    insider_title: 'CFO',
    transaction_type: 'SELL',
    shares_traded: 25000,
    share_price: 174.50,
    total_value: 4362500,
    transaction_date: '2023-05-16T00:00:00Z',
  },
  {
    id: 3,
    ticker: 'MSFT',
    company_name: 'Microsoft Corporation',
    insider_id: 201,
    insider_name: 'Satya Nadella',
    insider_title: 'CEO',
    transaction_type: 'BUY',
    shares_traded: 15000,
    share_price: 310.75,
    total_value: 4661250,
    transaction_date: '2023-05-10T00:00:00Z',
  },
  {
    id: 4,
    ticker: 'MSFT',
    company_name: 'Microsoft Corporation',
    insider_id: 202,
    insider_name: 'Amy Hood',
    insider_title: 'CFO',
    transaction_type: 'BUY',
    shares_traded: 8000,
    share_price: 309.50,
    total_value: 2476000,
    transaction_date: '2023-05-12T00:00:00Z',
  },
  {
    id: 5,
    ticker: 'MSFT',
    company_name: 'Microsoft Corporation',
    insider_id: 203,
    insider_name: 'Brad Smith',
    insider_title: 'President',
    transaction_type: 'BUY',
    shares_traded: 10000,
    share_price: 312.25,
    total_value: 3122500,
    transaction_date: '2023-05-14T00:00:00Z',
  },
  {
    id: 6,
    ticker: 'GOOGL',
    company_name: 'Alphabet Inc.',
    insider_id: 301,
    insider_name: 'Sundar Pichai',
    insider_title: 'CEO',
    transaction_type: 'BUY',
    shares_traded: 5000,
    share_price: 125.30,
    total_value: 626500,
    transaction_date: '2023-05-05T00:00:00Z',
  },
];

const mockPriceHistory = {
  'AAPL': [
    { date: '2023-04-15T00:00:00Z', price: 165.50 },
    { date: '2023-04-30T00:00:00Z', price: 169.75 },
    { date: '2023-05-15T00:00:00Z', price: 175.25 },
  ],
  'MSFT': [
    { date: '2023-04-15T00:00:00Z', price: 340.50 },
    { date: '2023-04-30T00:00:00Z', price: 315.25 },
    { date: '2023-05-15T00:00:00Z', price: 310.75 },
  ],
  'GOOGL': [
    { date: '2023-04-15T00:00:00Z', price: 135.75 },
    { date: '2023-04-30T00:00:00Z', price: 128.50 },
    { date: '2023-05-15T00:00:00Z', price: 125.30 },
  ],
};

const PatternDetectionWidget = ({ limit = 5 }) => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [patterns, setPatterns] = useState([]);
  const [filterAnchorEl, setFilterAnchorEl] = useState(null);
  const [selectedPatternType, setSelectedPatternType] = useState('all');
  const [infoOpen, setInfoOpen] = useState(false);
  const [trades, setTrades] = useState([]);
  const [priceHistory, setPriceHistory] = useState({});
  
  // Pattern type options
  const patternTypes = [
    { value: 'all', label: 'All Patterns' },
    { value: 'cluster', label: 'Cluster Activity', icon: <GroupIcon fontSize="small" /> },
    { value: 'volume', label: 'Unusual Volume', icon: <BarChartIcon fontSize="small" /> },
    { value: 'consensus', label: 'Insider Consensus', icon: <CheckCircleIcon fontSize="small" /> },
    { value: 'executive', label: 'Executive Activity', icon: <BusinessIcon fontSize="small" /> },
    { value: 'dip', label: 'Buy The Dip', icon: <TimelineIcon fontSize="small" /> },
  ];

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        
        // In production, replace with actual API calls
        // const tradesResponse = await axios.get('/api/v1/trades/recent?limit=500');
        // const priceResponse = await axios.get('/api/v1/market/price-history');
        
        // Using mock data for now
        setTimeout(() => {
          setTrades(mockTrades);
          setPriceHistory(mockPriceHistory);
          setLoading(false);
        }, 1000);
      } catch (err) {
        console.error('Error fetching pattern detection data:', err);
        setError('Failed to load pattern data. Please try again later.');
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  useEffect(() => {
    if (trades.length && Object.keys(priceHistory).length) {
      detectPatterns();
    }
  }, [trades, priceHistory, selectedPatternType]);

  const detectPatterns = () => {
    // Get unique tickers from trades
    const tickers = [...new Set(trades.map(trade => trade.ticker))];
    
    // Detect patterns for each ticker
    const allPatterns = [];
    
    tickers.forEach(ticker => {
      const tickerTrades = trades.filter(t => t.ticker === ticker);
      const tickerPriceHistory = priceHistory[ticker] || [];
      
      // Analyze all patterns for this ticker
      const analysis = analyzeAllPatterns(tickerTrades, tickerPriceHistory, ticker);
      
      // Format detected patterns for display
      if (analysis.clusterActivity.detected && 
          (selectedPatternType === 'all' || selectedPatternType === 'cluster')) {
        allPatterns.push({
          id: `cluster-${ticker}`,
          type: 'cluster',
          ticker,
          company: tickerTrades[0]?.company_name || ticker,
          title: `Insider Cluster Activity Detected`,
          description: `${analysis.clusterActivity.buyCount} buys and ${analysis.clusterActivity.sellCount} sells in the last 30 days`,
          severity: 'high',
          icon: <GroupIcon />,
          iconColor: analysis.clusterActivity.type === 'BUY' ? 'success.main' : 
                    analysis.clusterActivity.type === 'SELL' ? 'error.main' : 'warning.main',
          data: analysis.clusterActivity
        });
      }
      
      if (analysis.unusualVolume.detected && 
          (selectedPatternType === 'all' || selectedPatternType === 'volume')) {
        allPatterns.push({
          id: `volume-${ticker}`,
          type: 'volume',
          ticker,
          company: tickerTrades[0]?.company_name || ticker,
          title: `Unusual Insider Trading Volume`,
          description: `${Math.round(analysis.unusualVolume.percentIncrease)}% increase in trading volume`,
          severity: 'medium',
          icon: <BarChartIcon />,
          iconColor: 'info.main',
          data: analysis.unusualVolume
        });
      }
      
      if (analysis.insiderConsensus.detected && 
          (selectedPatternType === 'all' || selectedPatternType === 'consensus')) {
        allPatterns.push({
          id: `consensus-${ticker}`,
          type: 'consensus',
          ticker,
          company: tickerTrades[0]?.company_name || ticker,
          title: `Insider Consensus`,
          description: `${analysis.insiderConsensus.totalInsiderCount} insiders trading in same direction`,
          severity: 'high',
          icon: <CheckCircleIcon />,
          iconColor: analysis.insiderConsensus.type === 'BUY' ? 'success.main' : 
                    analysis.insiderConsensus.type === 'SELL' ? 'error.main' : 'warning.main',
          data: analysis.insiderConsensus
        });
      }
      
      if (analysis.executiveActivity.detected && 
          (selectedPatternType === 'all' || selectedPatternType === 'executive')) {
        allPatterns.push({
          id: `executive-${ticker}`,
          type: 'executive',
          ticker,
          company: tickerTrades[0]?.company_name || ticker,
          title: `C-Level Executive Trading`,
          description: `${analysis.executiveActivity.buyCount} buys, ${analysis.executiveActivity.sellCount} sells by executives`,
          severity: 'high',
          icon: <BusinessIcon />,
          iconColor: analysis.executiveActivity.buyCount > analysis.executiveActivity.sellCount ? 
                    'success.main' : 'error.main',
          data: analysis.executiveActivity
        });
      }
      
      if (analysis.buyTheDip.detected && 
          (selectedPatternType === 'all' || selectedPatternType === 'dip')) {
        allPatterns.push({
          id: `dip-${ticker}`,
          type: 'dip',
          ticker,
          company: tickerTrades[0]?.company_name || ticker,
          title: `Insiders Buying the Dip`,
          description: `${analysis.buyTheDip.dipBuyCount} insider purchases during price dips`,
          severity: 'medium',
          icon: <TimelineIcon />,
          iconColor: 'success.main',
          data: analysis.buyTheDip
        });
      }
    });
    
    // Sort patterns by severity and limit results
    allPatterns.sort((a, b) => {
      const severityOrder = { high: 0, medium: 1, low: 2 };
      return severityOrder[a.severity] - severityOrder[b.severity];
    });
    
    setPatterns(allPatterns.slice(0, limit));
  };

  const handleFilterClick = (event) => {
    setFilterAnchorEl(event.currentTarget);
  };

  const handleFilterClose = () => {
    setFilterAnchorEl(null);
  };

  const handlePatternTypeSelect = (type) => {
    setSelectedPatternType(type);
    handleFilterClose();
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high':
        return 'error';
      case 'medium':
        return 'warning';
      case 'low':
        return 'info';
      default:
        return 'default';
    }
  };

  const getPatternTypeIcon = (type) => {
    const patternType = patternTypes.find(p => p.value === type);
    return patternType ? patternType.icon : null;
  };

  if (loading) {
    return (
      <Card>
        <CardHeader title="Trade Pattern Detection" />
        <Divider />
        <CardContent sx={{ display: 'flex', justifyContent: 'center', py: 5 }}>
          <CircularProgress />
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card>
        <CardHeader title="Trade Pattern Detection" />
        <Divider />
        <CardContent>
          <Alert severity="error">{error}</Alert>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader 
        title="Trade Pattern Detection" 
        action={
          <Box>
            <Tooltip title="Filter patterns">
              <IconButton 
                aria-label="filter patterns"
                onClick={handleFilterClick}
                size="small"
              >
                <FilterListIcon />
              </IconButton>
            </Tooltip>
            <Menu
              anchorEl={filterAnchorEl}
              open={Boolean(filterAnchorEl)}
              onClose={handleFilterClose}
            >
              {patternTypes.map((type) => (
                <MenuItem 
                  key={type.value} 
                  onClick={() => handlePatternTypeSelect(type.value)}
                  selected={selectedPatternType === type.value}
                >
                  {type.icon && <ListItemIcon>{type.icon}</ListItemIcon>}
                  <ListItemText>{type.label}</ListItemText>
                </MenuItem>
              ))}
            </Menu>
            <Tooltip title="About pattern detection">
              <IconButton 
                aria-label="about pattern detection"
                onClick={() => setInfoOpen(!infoOpen)}
                size="small"
              >
                <InfoIcon />
              </IconButton>
            </Tooltip>
          </Box>
        }
      />
      <Divider />
      <Collapse in={infoOpen}>
        <Box sx={{ p: 2, bgcolor: 'background.paper' }}>
          <Typography variant="subtitle2" gutterBottom>
            About Pattern Detection
          </Typography>
          <Typography variant="body2" color="text.secondary">
            This widget uses advanced algorithms to detect meaningful patterns in insider trading data.
            Patterns include cluster activity, unusual volume, insider consensus, executive activity, and buying during price dips.
            These patterns may indicate significant market movements or investment opportunities.
          </Typography>
        </Box>
        <Divider />
      </Collapse>
      <CardContent sx={{ p: 0 }}>
        {patterns.length === 0 ? (
          <Box sx={{ p: 3, textAlign: 'center' }}>
            <WarningIcon sx={{ fontSize: 40, color: 'text.secondary', mb: 1 }} />
            <Typography color="text.secondary">
              No trading patterns detected with current filters
            </Typography>
            {selectedPatternType !== 'all' && (
              <Button 
                variant="text" 
                color="primary" 
                onClick={() => setSelectedPatternType('all')}
                sx={{ mt: 1 }}
              >
                Show all patterns
              </Button>
            )}
          </Box>
        ) : (
          <List disablePadding>
            {patterns.map((pattern, index) => (
              <React.Fragment key={pattern.id}>
                <ListItem 
                  alignItems="flex-start"
                  sx={{
                    cursor: 'pointer',
                    '&:hover': { bgcolor: 'action.hover' },
                  }}
                >
                  <ListItemIcon sx={{ mt: 1 }}>
                    <Box 
                      sx={{ 
                        display: 'flex', 
                        alignItems: 'center', 
                        justifyContent: 'center', 
                        width: 40, 
                        height: 40, 
                        borderRadius: '50%', 
                        bgcolor: 'background.paper',
                        color: pattern.iconColor,
                      }}
                    >
                      {pattern.icon}
                    </Box>
                  </ListItemIcon>
                  <ListItemText
                    primary={
                      <Box display="flex" alignItems="center" gap={1}>
                        <Typography variant="subtitle1">{pattern.title}</Typography>
                        <Chip 
                          label={pattern.ticker} 
                          size="small" 
                          color="primary" 
                          variant="outlined"
                        />
                        <Chip 
                          label={pattern.severity.toUpperCase()} 
                          size="small" 
                          color={getSeverityColor(pattern.severity)}
                          sx={{ height: 20 }}
                        />
                      </Box>
                    }
                    secondary={
                      <>
                        <Typography variant="body2" component="span" color="text.primary">
                          {pattern.company}
                        </Typography>
                        <Typography variant="body2" component="p" sx={{ mt: 0.5 }}>
                          {pattern.description}
                        </Typography>
                      </>
                    }
                  />
                </ListItem>
                {index < patterns.length - 1 && <Divider variant="inset" component="li" />}
              </React.Fragment>
            ))}
          </List>
        )}
      </CardContent>
    </Card>
  );
};

export default PatternDetectionWidget;
