import React, { createContext, useState, useEffect, useContext } from 'react';
import axios from 'axios';

// Create the auth context
const AuthContext = createContext();

export const useAuth = () => useContext(AuthContext);

export const AuthProvider = ({ children }) => {
  const [currentUser, setCurrentUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Check if user is already logged in on initial load
  useEffect(() => {
    const checkAuthStatus = async () => {
      const token = localStorage.getItem('token');
      const storedUser = localStorage.getItem('user');
      
      if (token && storedUser) {
        try {
          // Configure axios to use the token for all requests
          axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
          
          // Validate token by making a request to the user profile endpoint
          const response = await axios.get('/api/v1/users/me');
          
          if (response.status === 200) {
            setCurrentUser(response.data);
          } else {
            // If token is invalid, clear local storage
            localStorage.removeItem('token');
            localStorage.removeItem('user');
          }
        } catch (err) {
          console.error('Error validating auth token:', err);
          localStorage.removeItem('token');
          localStorage.removeItem('user');
          setError('Session expired. Please log in again.');
        }
      }
      
      setLoading(false);
    };

    checkAuthStatus();
  }, []);

  // Login function
  const login = async (email, password) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await axios.post('/api/v1/auth/login', {
        email,
        password,
      });

      if (response.data.success) {
        const { token, user } = response.data;
        
        // Store token and user info
        localStorage.setItem('token', token.access_token);
        localStorage.setItem('user', JSON.stringify(user));
        
        // Set auth header for future requests
        axios.defaults.headers.common['Authorization'] = `Bearer ${token.access_token}`;
        
        setCurrentUser(user);
        return { success: true, user };
      } else {
        setError('Login failed. Please check your credentials.');
        return { success: false, error: 'Login failed' };
      }
    } catch (err) {
      console.error('Login error:', err);
      const errorMessage = err.response?.data?.detail || 'Login failed. Please try again.';
      setError(errorMessage);
      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  };

  // Logout function
  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    delete axios.defaults.headers.common['Authorization'];
    setCurrentUser(null);
  };

  // Register function
  const register = async (userData) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await axios.post('/api/v1/users/', userData);
      
      if (response.status === 201) {
        return { success: true };
      } else {
        setError('Registration failed. Please try again.');
        return { success: false, error: 'Registration failed' };
      }
    } catch (err) {
      console.error('Registration error:', err);
      const errorMessage = err.response?.data?.detail || 'Registration failed. Please try again.';
      setError(errorMessage);
      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  };

  // Update user profile
  const updateProfile = async (userData) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await axios.put('/api/v1/users/me', userData);
      
      if (response.status === 200) {
        setCurrentUser(response.data);
        localStorage.setItem('user', JSON.stringify(response.data));
        return { success: true, user: response.data };
      } else {
        setError('Failed to update profile. Please try again.');
        return { success: false, error: 'Update failed' };
      }
    } catch (err) {
      console.error('Profile update error:', err);
      const errorMessage = err.response?.data?.detail || 'Failed to update profile. Please try again.';
      setError(errorMessage);
      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  };

  // Change password
  const changePassword = async (currentPassword, newPassword) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await axios.post('/api/v1/users/me/password', {
        current_password: currentPassword,
        new_password: newPassword,
      });
      
      if (response.status === 200) {
        return { success: true };
      } else {
        setError('Failed to change password. Please try again.');
        return { success: false, error: 'Password change failed' };
      }
    } catch (err) {
      console.error('Password change error:', err);
      const errorMessage = err.response?.data?.detail || 'Failed to change password. Please try again.';
      setError(errorMessage);
      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  };

  // Request password reset
  const requestPasswordReset = async (email) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await axios.post('/api/v1/auth/password-reset', { email });
      
      if (response.status === 200) {
        return { success: true };
      } else {
        setError('Failed to request password reset. Please try again.');
        return { success: false, error: 'Password reset request failed' };
      }
    } catch (err) {
      console.error('Password reset request error:', err);
      const errorMessage = err.response?.data?.detail || 'Failed to request password reset. Please try again.';
      setError(errorMessage);
      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  };

  // Reset password with token
  const resetPassword = async (token, newPassword) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await axios.post('/api/v1/auth/reset-password', {
        token,
        new_password: newPassword
      });
      
      if (response.status === 200) {
        return { success: true };
      } else {
        setError('Failed to reset password. Please try again.');
        return { success: false, error: 'Password reset failed' };
      }
    } catch (err) {
      console.error('Password reset error:', err);
      const errorMessage = err.response?.data?.detail || 'Failed to reset password. Please try again.';
      setError(errorMessage);
      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  };

  // Value object to be provided to consumers of this context
  const value = {
    currentUser,
    loading,
    error,
    isAuthenticated: !!currentUser,
    login,
    logout,
    register,
    updateProfile,
    changePassword,
    requestPasswordReset,
    resetPassword,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

export default AuthContext;
