import React from 'react';
import { render, screen, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import axios from 'axios';
import { AuthProvider, useAuth } from '../../contexts/AuthContext';

// Mock axios
jest.mock('axios');

// Test component that uses AuthContext
const TestComponent = () => {
  const { 
    currentUser, 
    loading, 
    error, 
    login, 
    logout, 
    register, 
    isAuthenticated,
    requestPasswordReset,
    resetPassword 
  } = useAuth();

  return (
    <div>
      <div data-testid="loading">{loading ? 'Loading' : 'Not Loading'}</div>
      <div data-testid="error">{error || 'No Error'}</div>
      <div data-testid="authenticated">{isAuthenticated ? 'Authenticated' : 'Not Authenticated'}</div>
      {currentUser && (
        <div data-testid="user-info">
          {currentUser.email} - {currentUser.first_name} {currentUser.last_name}
        </div>
      )}
      <button onClick={() => login('test@example.com', 'password123')} data-testid="login-btn">
        Login
      </button>
      <button onClick={logout} data-testid="logout-btn">
        Logout
      </button>
      <button 
        onClick={() => register('new@example.com', 'password123', 'New', 'User')} 
        data-testid="register-btn"
      >
        Register
      </button>
      <button 
        onClick={() => requestPasswordReset('test@example.com')} 
        data-testid="reset-request-btn"
      >
        Request Reset
      </button>
      <button 
        onClick={() => resetPassword('token123', 'newpassword123')} 
        data-testid="reset-password-btn"
      >
        Reset Password
      </button>
    </div>
  );
};

describe('AuthContext', () => {
  beforeEach(() => {
    localStorage.clear();
    jest.clearAllMocks();
  });

  test('provides initial state correctly', () => {
    render(
      <AuthProvider>
        <TestComponent />
      </AuthProvider>
    );

    expect(screen.getByTestId('loading')).toHaveTextContent('Not Loading');
    expect(screen.getByTestId('error')).toHaveTextContent('No Error');
    expect(screen.getByTestId('authenticated')).toHaveTextContent('Not Authenticated');
    expect(screen.queryByTestId('user-info')).not.toBeInTheDocument();
  });

  test('handles login successfully', async () => {
    const mockUser = {
      id: 1,
      email: 'test@example.com',
      first_name: 'Test',
      last_name: 'User'
    };

    const mockResponse = {
      status: 200,
      data: {
        success: true,
        token: {
          access_token: 'mock-token',
          token_type: 'bearer'
        },
        user: mockUser
      }
    };

    axios.post.mockResolvedValueOnce(mockResponse);

    render(
      <AuthProvider>
        <TestComponent />
      </AuthProvider>
    );

    await act(async () => {
      userEvent.click(screen.getByTestId('login-btn'));
    });

    await waitFor(() => {
      expect(screen.getByTestId('authenticated')).toHaveTextContent('Authenticated');
      expect(screen.getByTestId('user-info')).toHaveTextContent('test@example.com - Test User');
    });

    expect(axios.post).toHaveBeenCalledWith('/api/v1/auth/login', {
      email: 'test@example.com',
      password: 'password123'
    });

    // Check that token was stored in localStorage
    expect(localStorage.getItem('token')).toBe('mock-token');
    expect(localStorage.getItem('user')).toBeTruthy();
  });

  test('handles login failure', async () => {
    const errorMessage = 'Invalid credentials';
    axios.post.mockRejectedValueOnce({
      response: {
        data: {
          detail: errorMessage
        }
      }
    });

    render(
      <AuthProvider>
        <TestComponent />
      </AuthProvider>
    );

    await act(async () => {
      userEvent.click(screen.getByTestId('login-btn'));
    });

    await waitFor(() => {
      expect(screen.getByTestId('error')).toHaveTextContent(errorMessage);
      expect(screen.getByTestId('authenticated')).toHaveTextContent('Not Authenticated');
    });
  });

  test('handles logout correctly', async () => {
    // Setup initial authenticated state
    localStorage.setItem('token', 'mock-token');
    localStorage.setItem('user', JSON.stringify({
      id: 1,
      email: 'test@example.com',
      first_name: 'Test',
      last_name: 'User'
    }));

    render(
      <AuthProvider>
        <TestComponent />
      </AuthProvider>
    );

    // Verify initial authenticated state
    expect(screen.getByTestId('authenticated')).toHaveTextContent('Authenticated');

    // Perform logout
    await act(async () => {
      userEvent.click(screen.getByTestId('logout-btn'));
    });

    // Verify logged out state
    expect(screen.getByTestId('authenticated')).toHaveTextContent('Not Authenticated');
    expect(localStorage.getItem('token')).toBeNull();
    expect(localStorage.getItem('user')).toBeNull();
  });

  test('handles registration successfully', async () => {
    const mockUser = {
      id: 2,
      email: 'new@example.com',
      first_name: 'New',
      last_name: 'User'
    };

    axios.post.mockResolvedValueOnce({
      status: 201,
      data: mockUser
    });

    render(
      <AuthProvider>
        <TestComponent />
      </AuthProvider>
    );

    await act(async () => {
      userEvent.click(screen.getByTestId('register-btn'));
    });

    expect(axios.post).toHaveBeenCalledWith('/api/v1/users/', {
      email: 'new@example.com',
      password: 'password123',
      first_name: 'New',
      last_name: 'User'
    });
  });

  test('handles password reset request successfully', async () => {
    axios.post.mockResolvedValueOnce({
      status: 200,
      data: { message: 'Password reset email sent' }
    });

    render(
      <AuthProvider>
        <TestComponent />
      </AuthProvider>
    );

    await act(async () => {
      userEvent.click(screen.getByTestId('reset-request-btn'));
    });

    expect(axios.post).toHaveBeenCalledWith('/api/v1/auth/password-reset', { 
      email: 'test@example.com' 
    });
  });

  test('handles password reset successfully', async () => {
    axios.post.mockResolvedValueOnce({
      status: 200,
      data: { message: 'Password updated successfully' }
    });

    render(
      <AuthProvider>
        <TestComponent />
      </AuthProvider>
    );

    await act(async () => {
      userEvent.click(screen.getByTestId('reset-password-btn'));
    });

    expect(axios.post).toHaveBeenCalledWith('/api/v1/auth/reset-password', { 
      token: 'token123',
      new_password: 'newpassword123'
    });
  });
});
