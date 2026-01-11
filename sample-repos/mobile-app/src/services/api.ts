/**
 * API Service for Mobile App
 * 
 * DEPENDENCY: backend-api service
 * 
 * MOBILE-SPECIFIC CONSIDERATIONS:
 * - Offline support required
 * - Must handle API version mismatches gracefully
 * - Cache responses for offline use
 * - Show helpful errors for API changes
 */

import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Keychain from 'react-native-keychain';
import type { LoginResponse, User, Order } from '../types/api';

const API_BASE_URL = 'http://localhost:8000'; // In production: use env config

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use(async (config) => {
  try {
    const credentials = await Keychain.getGenericPassword();
    if (credentials) {
      config.headers.Authorization = `Bearer ${credentials.password}`;
    }
  } catch (error) {
    console.error('Failed to get auth token:', error);
  }
  return config;
});

/**
 * Authentication API
 */
export const authApi = {
  /**
   * User login
   * 
   * CRITICAL DEPENDENCY: POST /auth/login
   * 
   * BREAKING CHANGE IMPACT:
   * If backend changes response structure, mobile app breaks!
   * Cannot force users to update immediately.
   * Must handle gracefully!
   */
  login: async (email: string, password: string): Promise<LoginResponse> => {
    try {
      const response = await api.post<LoginResponse>('/auth/login', {
        email,
        password,
      });

      // Store token securely
      await Keychain.setGenericPassword('auth_token', response.data.token);
      await AsyncStorage.setItem('user_id', response.data.user_id.toString());

      // BREAKING CHANGE HANDLING:
      // If backend adds new required field, check for it:
      // 
      // if (!response.data.email_verified && response.data.email_verified !== undefined) {
      //   throw new Error('EMAIL_NOT_VERIFIED');
      // }

      return response.data;
    } catch (error: any) {
      if (error.response?.status === 400) {
        // Possible API contract change!
        throw new Error('APP_UPDATE_REQUIRED');
      }
      throw error;
    }
  },

  logout: async (): Promise<void> => {
    await Keychain.resetGenericPassword();
    await AsyncStorage.clear();
    await api.post('/auth/logout');
  },
};

/**
 * User API with offline fallback
 */
export const userApi = {
  /**
   * Get user by ID with caching
   * 
   * DEPENDENCY: GET /users/:id
   */
  getUser: async (userId: number): Promise<User> => {
    const cacheKey = `user_${userId}`;

    try {
      const response = await api.get<User>(`/users/${userId}`);
      
      // Cache for offline use
      await AsyncStorage.setItem(cacheKey, JSON.stringify(response.data));
      
      return response.data;
    } catch (error) {
      // Fallback to cached data
      const cached = await AsyncStorage.getItem(cacheKey);
      if (cached) {
        console.warn('Using cached user data (offline)');
        return JSON.parse(cached);
      }
      throw error;
    }
  },
};

/**
 * Order API with offline fallback
 */
export const orderApi = {
  /**
   * Get user's orders with caching
   * 
   * DEPENDENCY: GET /orders
   */
  getOrders: async (userId: number): Promise<Order[]> => {
    const cacheKey = `orders_${userId}`;

    try {
      const response = await api.get<Order[]>('/orders', {
        params: { user_id: userId },
      });

      // Cache for offline use
      await AsyncStorage.setItem(cacheKey, JSON.stringify(response.data));

      return response.data;
    } catch (error) {
      // Fallback to cached data
      const cached = await AsyncStorage.getItem(cacheKey);
      if (cached) {
        console.warn('Using cached orders (offline)');
        return JSON.parse(cached);
      }
      throw error;
    }
  },

  getOrder: async (orderId: number): Promise<Order> => {
    const response = await api.get<Order>(`/orders/${orderId}`);
    return response.data;
  },
};

export default api;

