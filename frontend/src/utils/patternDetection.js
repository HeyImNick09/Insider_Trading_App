/**
 * Pattern Detection Utility for Insider Trading Data
 * 
 * This module provides algorithms to detect common patterns in insider trading data
 * that may indicate significant market movements or opportunities.
 */

/**
 * Detects clusters of insider buying or selling within a specific timeframe
 * @param {Array} trades - Array of trade objects
 * @param {string} ticker - Stock ticker symbol
 * @param {number} days - Number of days to look for cluster
 * @param {number} threshold - Minimum number of trades to consider as a cluster
 * @returns {Object} Cluster detection results
 */
export const detectClusterActivity = (trades, ticker, days = 30, threshold = 3) => {
  if (!trades || !trades.length) return { detected: false };
  
  const filteredTrades = trades.filter(trade => 
    trade.ticker === ticker && 
    isWithinDays(trade.transaction_date, days)
  );
  
  const buyTrades = filteredTrades.filter(t => t.transaction_type === 'BUY');
  const sellTrades = filteredTrades.filter(t => t.transaction_type === 'SELL');
  
  const buyCluster = buyTrades.length >= threshold;
  const sellCluster = sellTrades.length >= threshold;
  
  return {
    detected: buyCluster || sellCluster,
    type: buyCluster ? (sellCluster ? 'MIXED' : 'BUY') : (sellCluster ? 'SELL' : null),
    buyCount: buyTrades.length,
    sellCount: sellTrades.length,
    totalValue: filteredTrades.reduce((sum, trade) => sum + trade.total_value, 0),
    trades: filteredTrades
  };
};

/**
 * Detects unusual volume in insider trading compared to historical patterns
 * @param {Array} trades - Array of trade objects
 * @param {string} ticker - Stock ticker symbol
 * @param {number} lookbackDays - Days to analyze for baseline
 * @param {number} recentDays - Days to consider as recent activity
 * @param {number} volumeThreshold - Multiple of normal volume to trigger detection
 * @returns {Object} Unusual volume detection results
 */
export const detectUnusualVolume = (trades, ticker, lookbackDays = 90, recentDays = 14, volumeThreshold = 2) => {
  if (!trades || !trades.length) return { detected: false };
  
  const tickerTrades = trades.filter(trade => trade.ticker === ticker);
  const recentTrades = tickerTrades.filter(trade => isWithinDays(trade.transaction_date, recentDays));
  const historicalTrades = tickerTrades.filter(trade => 
    !isWithinDays(trade.transaction_date, recentDays) && 
    isWithinDays(trade.transaction_date, lookbackDays)
  );
  
  if (!historicalTrades.length) return { detected: false };
  
  // Calculate average daily volume for historical period
  const historicalDailyVolume = historicalTrades.reduce((sum, trade) => 
    sum + trade.shares_traded, 0) / (lookbackDays - recentDays);
  
  // Calculate average daily volume for recent period
  const recentDailyVolume = recentTrades.reduce((sum, trade) => 
    sum + trade.shares_traded, 0) / recentDays;
  
  const volumeRatio = recentDailyVolume / historicalDailyVolume;
  
  return {
    detected: volumeRatio >= volumeThreshold,
    volumeRatio,
    recentDailyVolume,
    historicalDailyVolume,
    percentIncrease: (volumeRatio - 1) * 100,
    trades: recentTrades
  };
};

/**
 * Detects consensus among insiders (multiple insiders buying/selling)
 * @param {Array} trades - Array of trade objects
 * @param {string} ticker - Stock ticker symbol
 * @param {number} days - Number of days to analyze
 * @param {number} insiderThreshold - Minimum number of unique insiders required
 * @returns {Object} Consensus detection results
 */
export const detectInsiderConsensus = (trades, ticker, days = 30, insiderThreshold = 2) => {
  if (!trades || !trades.length) return { detected: false };
  
  const recentTrades = trades.filter(trade => 
    trade.ticker === ticker && 
    isWithinDays(trade.transaction_date, days)
  );
  
  const uniqueInsiders = [...new Set(recentTrades.map(trade => trade.insider_id))];
  const buyInsiders = [...new Set(
    recentTrades.filter(t => t.transaction_type === 'BUY').map(t => t.insider_id)
  )];
  const sellInsiders = [...new Set(
    recentTrades.filter(t => t.transaction_type === 'SELL').map(t => t.insider_id)
  )];
  
  const buyConsensus = buyInsiders.length >= insiderThreshold;
  const sellConsensus = sellInsiders.length >= insiderThreshold;
  
  return {
    detected: buyConsensus || sellConsensus,
    type: buyConsensus ? (sellConsensus ? 'MIXED' : 'BUY') : (sellConsensus ? 'SELL' : null),
    buyInsiderCount: buyInsiders.length,
    sellInsiderCount: sellInsiders.length,
    totalInsiderCount: uniqueInsiders.length,
    insiders: uniqueInsiders,
    trades: recentTrades
  };
};

/**
 * Detects significant trades by C-level executives (CEO, CFO, COO, etc.)
 * @param {Array} trades - Array of trade objects
 * @param {string} ticker - Stock ticker symbol
 * @param {number} days - Number of days to analyze
 * @param {number} valueThreshold - Minimum USD value to be considered significant
 * @returns {Object} Executive trading detection results
 */
export const detectExecutiveActivity = (trades, ticker, days = 60, valueThreshold = 500000) => {
  if (!trades || !trades.length) return { detected: false };
  
  const executiveTitles = ['CEO', 'CFO', 'COO', 'CTO', 'PRESIDENT', 'CHAIRMAN', 'DIRECTOR'];
  
  const executiveTrades = trades.filter(trade => 
    trade.ticker === ticker && 
    isWithinDays(trade.transaction_date, days) &&
    executiveTitles.some(title => 
      trade.insider_title && trade.insider_title.toUpperCase().includes(title)
    ) &&
    trade.total_value >= valueThreshold
  );
  
  const buyTrades = executiveTrades.filter(t => t.transaction_type === 'BUY');
  const sellTrades = executiveTrades.filter(t => t.transaction_type === 'SELL');
  
  return {
    detected: executiveTrades.length > 0,
    tradeCount: executiveTrades.length,
    buyCount: buyTrades.length,
    sellCount: sellTrades.length,
    totalValue: executiveTrades.reduce((sum, trade) => sum + trade.total_value, 0),
    trades: executiveTrades
  };
};

/**
 * Detects pattern of insider buying during price dips
 * @param {Array} trades - Array of trade objects
 * @param {Array} priceHistory - Array of price history objects with date and price
 * @param {string} ticker - Stock ticker symbol
 * @param {number} days - Number of days to analyze
 * @param {number} dipThreshold - Percentage drop to consider as a dip
 * @returns {Object} Buy-the-dip pattern detection results
 */
export const detectBuyTheDip = (trades, priceHistory, ticker, days = 90, dipThreshold = 10) => {
  if (!trades || !trades.length || !priceHistory || !priceHistory.length) {
    return { detected: false };
  }
  
  const recentTrades = trades.filter(trade => 
    trade.ticker === ticker && 
    trade.transaction_type === 'BUY' &&
    isWithinDays(trade.transaction_date, days)
  );
  
  const dipBuys = recentTrades.filter(trade => {
    // Find price on trade date and lowest price in previous 30 days
    const tradeDate = new Date(trade.transaction_date);
    const previousMonth = new Date(tradeDate);
    previousMonth.setDate(previousMonth.getDate() - 30);
    
    const relevantPrices = priceHistory.filter(p => {
      const priceDate = new Date(p.date);
      return priceDate <= tradeDate && priceDate >= previousMonth;
    });
    
    if (relevantPrices.length < 5) return false; // Not enough price data
    
    const tradePrice = trade.share_price;
    const maxPrice = Math.max(...relevantPrices.map(p => p.price));
    const percentFromHigh = ((maxPrice - tradePrice) / maxPrice) * 100;
    
    return percentFromHigh >= dipThreshold;
  });
  
  return {
    detected: dipBuys.length > 0,
    dipBuyCount: dipBuys.length,
    totalBuyCount: recentTrades.length,
    percentageDipBuys: recentTrades.length ? (dipBuys.length / recentTrades.length) * 100 : 0,
    totalValue: dipBuys.reduce((sum, trade) => sum + trade.total_value, 0),
    trades: dipBuys
  };
};

/**
 * Helper function to check if a date is within specified days from now
 * @param {string|Date} date - Date to check
 * @param {number} days - Number of days to look back
 * @returns {boolean} True if date is within the specified days from now
 */
const isWithinDays = (date, days) => {
  const checkDate = new Date(date);
  const now = new Date();
  const timeDiff = now.getTime() - checkDate.getTime();
  const daysDiff = timeDiff / (1000 * 3600 * 24);
  return daysDiff <= days;
};

/**
 * Analyze a stock for all available patterns
 * @param {Array} trades - Array of trade objects
 * @param {Array} priceHistory - Array of price history objects
 * @param {string} ticker - Stock ticker symbol
 * @returns {Object} All detected patterns
 */
export const analyzeAllPatterns = (trades, priceHistory, ticker) => {
  return {
    clusterActivity: detectClusterActivity(trades, ticker),
    unusualVolume: detectUnusualVolume(trades, ticker),
    insiderConsensus: detectInsiderConsensus(trades, ticker),
    executiveActivity: detectExecutiveActivity(trades, ticker),
    buyTheDip: detectBuyTheDip(trades, priceHistory, ticker)
  };
};
