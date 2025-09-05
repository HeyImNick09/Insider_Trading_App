import React from 'react';
import { 
  Box, 
  Grid, 
  Card, 
  CardContent, 
  CardHeader,
  Skeleton
} from '@mui/material';

/**
 * Dashboard Skeleton Component
 * 
 * Displays a loading skeleton for the Dashboard page while content is being loaded
 */
const DashboardSkeleton = () => {
  return (
    <Box sx={{ width: '100%', p: { xs: 1, sm: 2, md: 3 } }}>
      {/* Page Title Skeleton */}
      <Skeleton variant="text" width="250px" height={40} sx={{ mb: 3 }} />
      
      {/* Stats Cards Skeleton */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {[1, 2, 3, 4].map((item) => (
          <Grid item xs={12} sm={6} md={3} key={item}>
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
      
      {/* Main Content Skeleton */}
      <Grid container spacing={3}>
        {/* Left Column */}
        <Grid item xs={12} md={8}>
          <Card sx={{ mb: 3 }}>
            <CardHeader
              title={<Skeleton variant="text" width="60%" />}
              action={<Skeleton variant="rectangular" width={100} height={36} />}
            />
            <CardContent>
              <Skeleton variant="rectangular" width="100%" height={300} />
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader
              title={<Skeleton variant="text" width="40%" />}
              action={<Skeleton variant="rectangular" width={100} height={36} />}
            />
            <CardContent>
              <Box sx={{ mb: 2 }}>
                <Skeleton variant="text" width="100%" height={30} />
                <Skeleton variant="text" width="100%" height={30} />
                <Skeleton variant="text" width="100%" height={30} />
                <Skeleton variant="text" width="100%" height={30} />
                <Skeleton variant="text" width="100%" height={30} />
              </Box>
              <Skeleton variant="rectangular" width={120} height={36} />
            </CardContent>
          </Card>
        </Grid>
        
        {/* Right Column */}
        <Grid item xs={12} md={4}>
          <Card sx={{ mb: 3 }}>
            <CardHeader
              title={<Skeleton variant="text" width="70%" />}
            />
            <CardContent>
              <Skeleton variant="rectangular" width="100%" height={200} />
            </CardContent>
          </Card>
          
          <Card>
            <CardHeader
              title={<Skeleton variant="text" width="50%" />}
            />
            <CardContent>
              {[1, 2, 3, 4].map((item) => (
                <Box key={item} sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Skeleton variant="circular" width={32} height={32} sx={{ mr: 2 }} />
                  <Box sx={{ width: '100%' }}>
                    <Skeleton variant="text" width="70%" height={24} />
                    <Skeleton variant="text" width="40%" height={20} />
                  </Box>
                </Box>
              ))}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default DashboardSkeleton;
