import React, { Suspense, lazy } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { SnackbarProvider } from 'notistack';
import { CircularProgress, Box } from '@mui/material';
import Layout from './components/Layout';
import ProtectedRoute from './components/ProtectedRoute';
import { AuthProvider } from './contexts/AuthContext';
import './App.css';

// Performance monitoring in development mode
import PerformanceMonitor from './components/PerformanceMonitor';

// Lazy load all page components
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Trades = lazy(() => import('./pages/Trades'));
const Analytics = lazy(() => import('./pages/Analytics'));
const Notifications = lazy(() => import('./pages/Notifications'));
const AlertSettings = lazy(() => import('./pages/AlertSettings'));
const DataVisualization = lazy(() => import('./pages/DataVisualization'));
const Watchlists = lazy(() => import('./pages/Watchlists'));
const HistoricalComparison = lazy(() => import('./pages/HistoricalComparison'));
const ResponsiveTest = lazy(() => import('./pages/ResponsiveTest'));

// Auth pages are smaller, but still benefit from lazy loading
const Login = lazy(() => import('./pages/Login'));
const Register = lazy(() => import('./pages/Register'));
const ForgotPassword = lazy(() => import('./pages/ForgotPassword'));
const ResetPassword = lazy(() => import('./pages/ResetPassword'));

// Create a dark theme for professional trading application
const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#2196f3',
    },
    secondary: {
      main: '#f50057',
    },
    background: {
      default: '#121212',
      paper: '#1e1e1e',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    h4: {
      fontWeight: 600,
    },
    h5: {
      fontWeight: 500,
    },
  },
  components: {
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          boxShadow: '0 4px 20px 0 rgba(0,0,0,0.12)',
        },
      },
    },
  },
});

// Loading fallback component
const LoadingFallback = () => (
  <Box sx={{ width: '100%', height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', p: 3 }}>
    <CircularProgress size={60} thickness={4} sx={{ mb: 2 }} />
    <Box sx={{ color: 'text.secondary', fontSize: '0.875rem' }}>Loading...</Box>
  </Box>
);

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <SnackbarProvider maxSnack={3} autoHideDuration={3000}>
      <AuthProvider>
        {process.env.NODE_ENV === 'development' && <PerformanceMonitor />}
        <Suspense fallback={<LoadingFallback />}>
          <Routes>
          {/* Public routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />
          <Route path="/reset-password" element={<ResetPassword />} />
          
          {/* Protected routes */}
          <Route path="/" element={
            <ProtectedRoute>
              <Layout>
                <Dashboard />
              </Layout>
            </ProtectedRoute>
          } />
          <Route path="/dashboard" element={
            <ProtectedRoute>
              <Layout>
                <Dashboard />
              </Layout>
            </ProtectedRoute>
          } />
          <Route path="/notifications" element={
            <ProtectedRoute>
              <Layout>
                <Notifications />
              </Layout>
            </ProtectedRoute>
          } />
          <Route path="/alert-settings" element={
            <ProtectedRoute>
              <Layout>
                <AlertSettings />
              </Layout>
            </ProtectedRoute>
          } />
          <Route path="/trades" element={
            <ProtectedRoute>
              <Layout>
                <Trades />
              </Layout>
            </ProtectedRoute>
          } />
          <Route path="/analytics" element={
            <ProtectedRoute>
              <Layout>
                <Analytics />
              </Layout>
            </ProtectedRoute>
          } />
          <Route path="/visualization" element={
            <ProtectedRoute>
              <Layout>
                <DataVisualization />
              </Layout>
            </ProtectedRoute>
          } />
          <Route path="/watchlists" element={
            <ProtectedRoute>
              <Layout>
                <Watchlists />
              </Layout>
            </ProtectedRoute>
          } />
          <Route path="/historical-comparison" element={
            <ProtectedRoute>
              <Layout>
                <HistoricalComparison />
              </Layout>
            </ProtectedRoute>
          } />
          
          {/* Responsive Design Test Route - Development Only */}
          <Route path="/responsive-test" element={
            <ResponsiveTest />
          } />
          
          {/* Redirect any unknown routes to dashboard */}
          <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </AuthProvider>
      </SnackbarProvider>
    </ThemeProvider>
  );
}

export default App;
