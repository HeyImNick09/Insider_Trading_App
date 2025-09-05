import React from 'react';
import { 
  Box, 
  Grid, 
  Card, 
  CardContent, 
  CardHeader,
  Skeleton,
  Divider,
  Paper
} from '@mui/material';

/**
 * Trades Skeleton Component
 * 
 * Displays a loading skeleton for the Trades page while content is being loaded
 */
const TradesSkeleton = () => {
  return (
    <Box sx={{ width: '100%', p: { xs: 1, sm: 2, md: 3 } }}>
      {/* Page Title Skeleton */}
      <Skeleton variant="text" width="200px" height={40} sx={{ mb: 3 }} />
      
      {/* Filters Section Skeleton */}
      <Paper sx={{ p: 2, mb: 3 }}>
        <Skeleton variant="text" width="120px" height={24} sx={{ mb: 2 }} />
        <Grid container spacing={2}>
          <Grid item xs={12} sm={6} md={3}>
            <Skeleton variant="rectangular" width="100%" height={56} />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Skeleton variant="rectangular" width="100%" height={56} />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Skeleton variant="rectangular" width="100%" height={56} />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Box sx={{ display: 'flex', justifyContent: 'flex-end' }}>
              <Skeleton variant="rectangular" width="120px" height={36} sx={{ mr: 1 }} />
              <Skeleton variant="rectangular" width="120px" height={36} />
            </Box>
          </Grid>
        </Grid>
      </Paper>
      
      {/* Trades Table Skeleton */}
      <Card>
        <CardHeader
          title={<Skeleton variant="text" width="180px" />}
          action={<Skeleton variant="rectangular" width={100} height={36} />}
        />
        <Divider />
        <CardContent>
          {/* Table Header */}
          <Box sx={{ display: 'flex', mb: 1 }}>
            <Skeleton variant="text" width="15%" height={24} sx={{ mr: 2 }} />
            <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
            <Skeleton variant="text" width="15%" height={24} sx={{ mr: 2 }} />
            <Skeleton variant="text" width="15%" height={24} sx={{ mr: 2 }} />
            <Skeleton variant="text" width="15%" height={24} sx={{ mr: 2 }} />
            <Skeleton variant="text" width="10%" height={24} />
          </Box>
          
          {/* Table Rows */}
          {[...Array(10)].map((_, index) => (
            <Box key={index} sx={{ display: 'flex', py: 1.5, borderBottom: '1px solid rgba(255, 255, 255, 0.12)' }}>
              <Skeleton variant="text" width="15%" height={24} sx={{ mr: 2 }} />
              <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
              <Skeleton variant="text" width="15%" height={24} sx={{ mr: 2 }} />
              <Skeleton variant="text" width="15%" height={24} sx={{ mr: 2 }} />
              <Skeleton variant="text" width="15%" height={24} sx={{ mr: 2 }} />
              <Skeleton variant="text" width="10%" height={24} />
            </Box>
          ))}
          
          {/* Pagination */}
          <Box sx={{ display: 'flex', justifyContent: 'flex-end', mt: 2 }}>
            <Skeleton variant="rectangular" width={300} height={36} />
          </Box>
        </CardContent>
      </Card>
    </Box>
  );
};

export default TradesSkeleton;
