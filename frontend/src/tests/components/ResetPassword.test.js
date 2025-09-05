import React from 'react';
import { render, screen, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { AuthProvider } from '../../contexts/AuthContext';
import ResetPassword from '../../components/ResetPassword';

// Mock useNavigate
const mockNavigate = jest.fn();
jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useNavigate: () => mockNavigate,
  useLocation: () => ({
    search: '?token=valid-token'
  })
}));

// Mock useAuth
const mockResetPassword = jest.fn();
jest.mock('../../contexts/AuthContext', () => ({
  ...jest.requireActual('../../contexts/AuthContext'),
  useAuth: () => ({
    resetPassword: mockResetPassword,
    loading: false,
    error: null,
    currentUser: null,
    isAuthenticated: false
  })
}));

describe('ResetPassword Component', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders reset password form', () => {
    render(
      <MemoryRouter initialEntries={['/reset-password?token=valid-token']}>
        <AuthProvider>
          <ResetPassword />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(screen.getByText(/Reset Your Password/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/New Password/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Confirm Password/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Reset Password/i })).toBeInTheDocument();
  });

  test('validates password match', async () => {
    render(
      <MemoryRouter initialEntries={['/reset-password?token=valid-token']}>
        <AuthProvider>
          <ResetPassword />
        </AuthProvider>
      </MemoryRouter>
    );

    // Enter different passwords
    await act(async () => {
      await userEvent.type(screen.getByLabelText(/New Password/i), 'password123');
      await userEvent.type(screen.getByLabelText(/Confirm Password/i), 'different');
      await userEvent.click(screen.getByRole('button', { name: /Reset Password/i }));
    });

    // Should show error message
    expect(screen.getByText(/Passwords do not match/i)).toBeInTheDocument();
    expect(mockResetPassword).not.toHaveBeenCalled();
  });

  test('validates password length', async () => {
    render(
      <MemoryRouter initialEntries={['/reset-password?token=valid-token']}>
        <AuthProvider>
          <ResetPassword />
        </AuthProvider>
      </MemoryRouter>
    );

    // Enter short password
    await act(async () => {
      await userEvent.type(screen.getByLabelText(/New Password/i), 'short');
      await userEvent.type(screen.getByLabelText(/Confirm Password/i), 'short');
      await userEvent.click(screen.getByRole('button', { name: /Reset Password/i }));
    });

    // Should show error message
    expect(screen.getByText(/Password must be at least 8 characters/i)).toBeInTheDocument();
    expect(mockResetPassword).not.toHaveBeenCalled();
  });

  test('submits form with valid data', async () => {
    mockResetPassword.mockResolvedValueOnce({ success: true });

    render(
      <MemoryRouter initialEntries={['/reset-password?token=valid-token']}>
        <AuthProvider>
          <ResetPassword />
        </AuthProvider>
      </MemoryRouter>
    );

    // Enter valid passwords
    await act(async () => {
      await userEvent.type(screen.getByLabelText(/New Password/i), 'newpassword123');
      await userEvent.type(screen.getByLabelText(/Confirm Password/i), 'newpassword123');
      await userEvent.click(screen.getByRole('button', { name: /Reset Password/i }));
    });

    // Should call resetPassword with correct args
    expect(mockResetPassword).toHaveBeenCalledWith('valid-token', 'newpassword123');
    
    // Should redirect to login on success
    await waitFor(() => {
      expect(mockNavigate).toHaveBeenCalledWith('/login', { 
        state: { message: 'Password reset successful. Please login with your new password.' } 
      });
    });
  });

  test('handles reset password failure', async () => {
    mockResetPassword.mockResolvedValueOnce({ 
      success: false, 
      error: 'Invalid or expired token' 
    });

    render(
      <MemoryRouter initialEntries={['/reset-password?token=invalid-token']}>
        <AuthProvider>
          <ResetPassword />
        </AuthProvider>
      </MemoryRouter>
    );

    // Enter valid passwords
    await act(async () => {
      await userEvent.type(screen.getByLabelText(/New Password/i), 'newpassword123');
      await userEvent.type(screen.getByLabelText(/Confirm Password/i), 'newpassword123');
      await userEvent.click(screen.getByRole('button', { name: /Reset Password/i }));
    });

    // Should show error message
    await waitFor(() => {
      expect(screen.getByText(/Invalid or expired token/i)).toBeInTheDocument();
    });
    
    // Should not redirect
    expect(mockNavigate).not.toHaveBeenCalled();
  });

  test('redirects authenticated users', async () => {
    // Override the mock to simulate authenticated user
    jest.mock('../../contexts/AuthContext', () => ({
      ...jest.requireActual('../../contexts/AuthContext'),
      useAuth: () => ({
        resetPassword: mockResetPassword,
        loading: false,
        error: null,
        currentUser: { id: 1, email: 'test@example.com' },
        isAuthenticated: true
      })
    }));

    render(
      <MemoryRouter initialEntries={['/reset-password?token=valid-token']}>
        <Routes>
          <Route path="/reset-password" element={<ResetPassword />} />
        </Routes>
      </MemoryRouter>
    );

    // Should redirect authenticated users to dashboard
    await waitFor(() => {
      expect(mockNavigate).toHaveBeenCalledWith('/dashboard');
    });
  });
});
