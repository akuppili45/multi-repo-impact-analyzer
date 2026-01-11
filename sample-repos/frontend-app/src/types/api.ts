/**
 * API Type Definitions
 * 
 * IMPORTANT: These types must match the backend-api response schemas!
 * Breaking changes in backend will cause TypeScript errors here.
 */

export interface LoginResponse {
  token: string;
  user_id: number;
  // BREAKING CHANGE SCENARIO:
  // If backend adds 'email_verified: boolean' as required field,
  // this type must be updated or frontend will break!
}

export interface User {
  id: number;
  email: string;
  created_at: string;
  // NON-BREAKING: Optional fields can be added safely
  // last_login_at?: string;
}

export interface OrderItem {
  product_id: number;
  quantity: number;
  price: number;
}

export interface Order {
  id: number;
  user_id: number;
  items: OrderItem[];
  total: number;
  status: 'pending' | 'processing' | 'completed' | 'cancelled';
  created_at: string;
}

