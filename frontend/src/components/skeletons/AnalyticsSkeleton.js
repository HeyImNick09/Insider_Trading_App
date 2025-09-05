import React from 'react';
import { 
  Box, 
  Grid, 
  Card, 
  CardContent, 
  CardHeader,
  Skeleton,
  Tabs,
  Tab,
  Divider
} from '@mui/material';

/**
 * Analytics Skeleton Component
 * 
 * Displays a loading skeleton for the Analytics page while content is being loaded
 */
const AnalyticsSkeleton = () => {
  return (
    <Box sx={{ width: '100%', p: { xs: 1, sm: 2, md: 3 } }}>
      {/* Page Title Skeleton */}
      <Skeleton variant="text" width="250px" height={40} sx={{ mb: 3 }} />
      
      {/* Tabs Skeleton */}
      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs value={0}>
          <Tab label={<Skeleton variant="text" width={100} />} />
          <Tab label={<Skeleton variant="text" width={100} />} />
          <Tab label={<Skeleton variant="text" width={100} />} />
          <Tab label={<Skeleton variant="text" width={100} />} />
        </Tabs>
      </Box>
      
      {/* Summary Cards Skeleton */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {[1, 2, 3].map((item) => (
          <Grid item xs={12} sm={4} key={item}>
            <Card>
              <CardContent>
                <Skeleton variant="text" width="60%" height={24} />
                <Box sx={{ display: 'flex', alignItems: 'center', mt: 2 }}>
                  <Skeleton variant="circular" width={40} height={40} sx={{ mr: 2 }} />
                  <Skeleton variant="text" width="70%" height={36} />
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
      
      {/* Main Charts Skeleton */}
      <Grid container spacing={3}>
        {/* Chart 1 */}
        <Grid item xs={12} md={6}>
          <Card sx={{ mb: 3 }}>
            <CardHeader
              title={<Skeleton variant="text" width="60%" />}
              action={<Skeleton variant="rectangular" width={100} height={36} />}
            />
            <Divider />
            <CardContent>
              <Skeleton variant="rectangular" width="100%" height={300} />
            </CardContent>
          </Card>
        </Grid>
        
        {/* Chart 2 */}
        <Grid item xs={12} md={6}>
          <Card sx={{ mb: 3 }}>
            <CardHeader
              title={<Skeleton variant="text" width="50%" />}
              action={<Skeleton variant="rectangular" width={100} height={36} />}
            />
            <Divider />
            <CardContent>
              <Skeleton variant="rectangular" width="100%" height={300} />
            </CardContent>
          </Card>
        </Grid>
        
        {/* Chart 3 - Full Width */}
        <Grid item xs={12}>
          <Card>
            <CardHeader
              title={<Skeleton variant="text" width="40%" />}
              action={<Skeleton variant="rectangular" width={100} height={36} />}
            />
            <Divider />
            <CardContent>
              <Skeleton variant="rectangular" width="100%" height={400} />
            </CardContent>
          </Card>
        </Grid>
      </Grid>
      
      {/* Data Table Skeleton */}
      <Card sx={{ mt: 3 }}>
        <CardHeader
          title={<Skeleton variant="text" width="180px" />}
          action={<Skeleton variant="rectangular" width={100} height={36} />}
        />
        <Divider />
        <CardContent>
          {/* Table Header */}
          <Box sx={{ display: 'flex', mb: 1 }}>
            <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
            <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
            <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
            <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
            <Skeleton variant="text" width="10%" height={24} />
          </Box>
          
          {/* Table Rows */}
          {[...Array(5)].map((_, index) => (
            <Box key={index} sx={{ display: 'flex', py: 1.5, borderBottom: '1px solid rgba(255, 255, 255, 0.12)' }}>
              <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
              <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
              <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
              <Skeleton variant="text" width="20%" height={24} sx={{ mr: 2 }} />
              <Skeleton variant="text" width="10%" height={24} />
            </Box>
          ))}
        </CardContent>
      </Card>
    </Box>
  );
};

export default AnalyticsSkeleton;
