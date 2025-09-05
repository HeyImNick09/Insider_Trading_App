import React from 'react';
import {
  Box,
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
  Divider,
} from '@mui/material';
import HistoricalComparisonWidget from '../components/widgets/HistoricalComparisonWidget';

const HistoricalComparison = () => {
  return (
    <Container maxWidth="xl" sx={{ mt: 2, mb: 4 }}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          Historical Data Comparison
        </Typography>
      </Box>
      
      <Grid container spacing={3}>
        <Grid item xs={12}>
          <HistoricalComparisonWidget />
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Understanding Insider Trading Patterns
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <Typography variant="body2" paragraph>
                Insider trading patterns can provide valuable insights when compared with stock price movements. 
                When insiders buy or sell shares, they may be signaling their confidence in the company's future prospects.
              </Typography>
              <Typography variant="body2" paragraph>
                Significant insider buying during price dips may indicate that insiders believe the stock is undervalued. 
                Conversely, selling during price peaks might suggest insiders think the stock is fully valued.
              </Typography>
              <Typography variant="body2">
                Use the comparison tools above to identify correlations between insider activity and price movements, 
                which can help inform your investment decisions.
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Interpreting the Data
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <Typography variant="body2" paragraph>
                <strong>Stock Price vs. Trading Volume:</strong> Look for spikes in insider trading volume that precede 
                significant price movements. This may indicate that insiders anticipated the change.
              </Typography>
              <Typography variant="body2" paragraph>
                <strong>Buy vs. Sell Volume:</strong> A higher ratio of buying to selling could signal insider confidence, 
                while the opposite might indicate concerns about future performance.
              </Typography>
              <Typography variant="body2" paragraph>
                <strong>Insider Comparison:</strong> Different insiders may have different track records. Some executives 
                might have better timing or access to information than others.
              </Typography>
              <Typography variant="body2">
                <strong>Company Comparison:</strong> Compare insider trading patterns across similar companies to identify 
                sector-wide trends versus company-specific signals.
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
};

export default HistoricalComparison;
