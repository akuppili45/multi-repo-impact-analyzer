# Frontend Web Application

React-based web application for the multi-repo system demo.

## Description

This is a mock frontend web application built with React and TypeScript.
It consumes APIs from the backend-api service.

## Technology Stack

- Language: TypeScript
- Framework: React 18
- State Management: Redux Toolkit
- Styling: Tailwind CSS
- Build: Vite
- API Client: Axios

## Dependencies

This app depends on:
- **backend-api** - Consumes REST APIs
- **design-system** - Shared UI components

### API Dependencies

```typescript
// Authentication
POST /auth/login
GET /auth/verify

// Users
GET /users/:id
POST /users
PUT /users/:id

// Orders
GET /orders
GET /orders/:id
POST /orders
```

## Features

### 1. Authentication
- Login/logout
- Token management
- Protected routes

### 2. User Management
- View user profile
- Edit user information
- User settings

### 3. Orders
- List orders
- View order details
- Create new orders

## Impact of Backend Changes

### High Impact (Breaking Changes)

**Scenario**: Backend adds required field to `/auth/login` response

```typescript
// Before
interface LoginResponse {
  token: string;
  user_id: number;
}

// After (BREAKING!)
interface LoginResponse {
  token: string;
  user_id: number;
  email_verified: boolean;  // New required field
}

// Impact:
// - TypeScript types must be updated
// - Login flow must handle email_verified
// - May need UI changes (show verification banner)
// - Must deploy simultaneously with backend
```

### Low Impact (Non-Breaking)

**Scenario**: Backend adds optional field

```typescript
// Before
interface User {
  id: number;
  email: string;
}

// After (Non-breaking)
interface User {
  id: number;
  email: string;
  last_login_at?: string;  // Optional field
}

// Impact:
// - Can deploy independently
// - Gradual adoption
// - No immediate changes required
```

## Example API Calls

```typescript
// Login
const response = await axios.post('/auth/login', {
  email: user.email,
  password: user.password
});

// Get user
const user = await axios.get(`/users/${userId}`, {
  headers: { Authorization: `Bearer ${token}` }
});

// Create order
const order = await axios.post('/orders', {
  items: [...],
  total: 99.99
});
```

## Deployment Considerations

### When Backend API Changes:

1. **Breaking Changes**:
   - Update TypeScript interfaces
   - Update API calls
   - Test thoroughly
   - Deploy together with backend (or use feature flags)

2. **Non-Breaking Changes**:
   - Can deploy independently
   - Update interfaces when convenient
   - Gradual adoption

3. **Backend Down**:
   - Show error messages
   - Retry logic
   - Fallback UI

