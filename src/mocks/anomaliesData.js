/**
 * anomaliesData.js
 * 
 * Mock data for testing the anomalies alert system
 */

// Generate a timestamp within the last 24 hours
const getRandomRecentTimestamp = () => {
  const now = new Date();
  const hoursAgo = Math.floor(Math.random() * 24);
  const minutesAgo = Math.floor(Math.random() * 60);
  const secondsAgo = Math.floor(Math.random() * 60);
  
  return new Date(
    now.getTime() - 
    (hoursAgo * 60 * 60 * 1000) - 
    (minutesAgo * 60 * 1000) - 
    (secondsAgo * 1000)
  ).toISOString();
};

// Anomaly types
const ANOMALY_TYPES = [
  'PRICE_SPIKE',
  'VOLUME_SURGE',
  'VOLATILITY_CHANGE',
  'CORRELATION_BREAK',
  'INSIDER_ACTIVITY',
  'MARKET_SENTIMENT',
  'TECHNICAL_BREAK',
  'NEWS_IMPACT'
];

// Severity levels
const SEVERITY_LEVELS = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'];

// Stock symbols
const SYMBOLS = [
  'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 
  'TSLA', 'NVDA', 'JPM', 'V', 'PG',
  'JNJ', 'UNH', 'HD', 'BAC', 'XOM'
];

// Descriptions for each anomaly type
const DESCRIPTIONS = {
  PRICE_SPIKE: [
    'Unusual price movement detected with 3 standard deviations from mean',
    'Rapid price increase of over 5% in 15 minutes',
    'Sudden price drop of over 4% without market correlation'
  ],
  VOLUME_SURGE: [
    'Trading volume 5x higher than 30-day average',
    'Unusual options activity with 10x normal volume',
    'Block trades detected with significant premium to market'
  ],
  VOLATILITY_CHANGE: [
    'Implied volatility spike of 40% above historical average',
    'Volatility crush detected after earnings announcement',
    'Volatility term structure inversion detected'
  ],
  CORRELATION_BREAK: [
    'Unusual decorrelation from sector peers',
    'Breaking historical correlation with market index',
    'Correlation flip from positive to negative with benchmark'
  ],
  INSIDER_ACTIVITY: [
    'Multiple insider purchases reported within 48 hours',
    'CEO purchased significant shares outside trading window',
    'CFO sold 80% of holdings immediately after earnings'
  ],
  MARKET_SENTIMENT: [
    'Social media sentiment shifted dramatically negative',
    'Unusual options put/call ratio suggesting bearish sentiment',
    'News sentiment analysis indicates extreme positive shift'
  ],
  TECHNICAL_BREAK: [
    'Price broke through 200-day moving average with volume confirmation',
    'RSI divergence detected on daily timeframe',
    'Triple bottom pattern completed with volume confirmation'
  ],
  NEWS_IMPACT: [
    'Breaking news: Potential acquisition announcement',
    'Regulatory investigation announced after market hours',
    'Unexpected CEO departure announced'
  ]
};

// Potential impacts
const POTENTIAL_IMPACTS = [
  'May lead to short-term price volatility',
  'Could signal upcoming earnings surprise',
  'Potential for gap in next trading session',
  'May indicate institutional accumulation',
  'Could trigger stop-loss cascades',
  'Possible short squeeze developing',
  'May precede major company announcement',
  'Could affect option pricing and implied volatility'
];

// Recommended actions
const RECOMMENDED_ACTIONS = [
  'Monitor closely for confirmation of trend change',
  'Consider adjusting position sizing for this asset',
  'Review stop-loss levels based on new volatility profile',
  'Analyze correlation with related assets for confirmation',
  'Check upcoming events that might explain the anomaly',
  'Consider hedging exposure if holding significant position',
  'Wait for volume confirmation before taking action',
  'Review insider trading patterns for additional signals'
];

// Generate a single mock anomaly
const generateMockAnomaly = (id) => {
  const type = ANOMALY_TYPES[Math.floor(Math.random() * ANOMALY_TYPES.length)];
  const severity = SEVERITY_LEVELS[Math.floor(Math.random() * SEVERITY_LEVELS.length)];
  const symbol = SYMBOLS[Math.floor(Math.random() * SYMBOLS.length)];
  const descriptions = DESCRIPTIONS[type];
  const description = descriptions[Math.floor(Math.random() * descriptions.length)];
  
  return {
    id: `anomaly-${id}`,
    type,
    severity,
    symbol,
    title: `${type.replace('_', ' ')} detected for ${symbol}`,
    description,
    timestamp: getRandomRecentTimestamp(),
    potentialImpact: POTENTIAL_IMPACTS[Math.floor(Math.random() * POTENTIAL_IMPACTS.length)],
    recommendedAction: RECOMMENDED_ACTIONS[Math.floor(Math.random() * RECOMMENDED_ACTIONS.length)],
    actionUrl: Math.random() > 0.5 ? `/analysis/${symbol}` : null,
    read: false,
    dismissed: false
  };
};

// Generate mock anomalies data
export const generateMockAnomalies = (count = 20) => {
  return Array.from({ length: count }, (_, i) => generateMockAnomaly(i + 1));
};

// Generate a new random anomaly (for simulating real-time updates)
export const generateNewAnomaly = () => {
  const id = `anomaly-${Date.now()}`;
  return generateMockAnomaly(id);
};

// Default export of 20 mock anomalies
export default generateMockAnomalies();
