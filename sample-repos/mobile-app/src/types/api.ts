/**
 * API Type Definitions for Mobile App
 * 
 * CRITICAL: These must match backend-api response schemas!
 * 
 * MOBILE-SPECIFIC RISK:
 * - Breaking changes require app store submission
 * - iOS review: 1-7 days
 * - Android review: few hours to 1 day
 * - Users don't update immediately
 * - Must support old versions for months!
 */

export interface LoginResponse {
  token: string;
  user_id: number;
  // CRITICAL BREAKING CHANGE SCENARIO:
  // If backend adds 'email_verified: boolean' as required,
  // old app versions will break!
  // 
  // Solution: Backend must make it optional first, then
  // wait for 90%+ users to update before making it required
}

export interface User {
  id: number;
  email: string;
  created_at: string;
}

export interface Order {
  id: number;
  user_id: number;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  created_at: string;
}

export interface OrderItem {
  product_id: number;
  quantity: number;
  price: number;
}

export type OrderStatus = 'pending' | 'processing' | 'completed' | 'cancelled';

