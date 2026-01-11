/**
 * API Service
 * 
 * Centralized API calls to backend-api service.
 * This module is directly impacted by backend API changes!
 */

import axios from 'axios';
import type { LoginResponse, User, Order } from '../types/api';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

/**
 * Authentication API calls
 */
export const authApi = {
  /**
   * User login
   * 
   * DEPENDENCY: POST /auth/login
   * BREAKING CHANGE IMPACT: If response structure changes, this will break!
   */
  login: async (email: string, password: string): Promise<LoginResponse> => {
    const response = await api.post<LoginResponse>('/auth/login', {
      email,
      password,
    });
    return response.data;
  },

  logout: async (): Promise<void> => {
    await api.post('/auth/logout');
  },

  verifyToken: async (token: string): Promise<boolean> => {
    try {
      await api.get('/auth/verify', { params: { token } });
      return true;
    } catch {
      return false;
    }
  },
};

/**
 * User API calls
 */
export const userApi = {
  /**
   * Get user by ID
   * 
   * DEPENDENCY: GET /users/:id
   */
  getUser: async (userId: number): Promise<User> => {
    const response = await api.get<User>(`/users/${userId}`);
    return response.data;
  },

  createUser: async (email: string, password: string): Promise<User> => {
    const response = await api.post<User>('/users', { email, password });
    return response.data;
  },

  updateUser: async (userId: number, data: { email?: string }): Promise<User> => {
    const response = await api.put<User>(`/users/${userId}`, data);
    return response.data;
  },
};

/**
 * Order API calls
 */
export const orderApi = {
  /**
   * Get user's orders
   * 
   * DEPENDENCY: GET /orders
   */
  getOrders: async (userId?: number): Promise<Order[]> => {
    const response = await api.get<Order[]>('/orders', {
      params: userId ? { user_id: userId } : {},
    });
    return response.data;
  },

  getOrder: async (orderId: number): Promise<Order> => {
    const response = await api.get<Order>(`/orders/${orderId}`);
    return response.data;
  },

  createOrder: async (userId: number, items: any[]): Promise<Order> => {
    const response = await api.post<Order>('/orders', {
      user_id: userId,
      items,
    });
    return response.data;
  },
};

export default api;

