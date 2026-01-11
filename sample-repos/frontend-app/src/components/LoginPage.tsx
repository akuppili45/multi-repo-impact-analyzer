/**
 * Login Page Component
 * 
 * This component directly depends on:
 * - backend-api POST /auth/login
 * - LoginResponse type definition
 * 
 * BREAKING CHANGE IMPACT:
 * If backend changes LoginResponse structure, this component may break!
 */

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authApi } from '../services/api';

export const LoginPage: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      // Call backend API
      const response = await authApi.login(email, password);

      // Store token
      localStorage.setItem('auth_token', response.token);
      localStorage.setItem('user_id', response.user_id.toString());

      // BREAKING CHANGE SCENARIO:
      // If backend adds 'email_verified' field as required:
      // 
      // if (!response.email_verified) {
      //   navigate('/verify-email');
      //   return;
      // }
      //
      // Without this code, users with unverified emails could still log in!

      // Redirect to dashboard
      navigate('/dashboard');
    } catch (err: any) {
      if (err.response?.status === 401) {
        setError('Invalid email or password');
      } else if (err.response?.status === 400) {
        // Possible API contract change!
        setError('Login failed. Please update the app.');
      } else {
        setError('An error occurred. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <h1>Login</h1>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              disabled={loading}
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" disabled={loading}>
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </form>
      </div>
    </div>
  );
};

