# Mobile Application

React Native mobile app for the multi-repo system demo.

## Description

This is a mock mobile application built with React Native.
It provides iOS and Android apps that consume the backend-api service.

## Technology Stack

- Language: TypeScript
- Framework: React Native
- State Management: Redux Toolkit
- Navigation: React Navigation
- API Client: Axios
- Platforms: iOS & Android

## Dependencies

This app depends on:
- **backend-api** - Consumes REST APIs

### API Dependencies

```typescript
// Authentication
POST /auth/login
GET /auth/verify

// Users
GET /users/:id
PUT /users/:id

// Orders
GET /orders
GET /orders/:id
```

## Features

### 1. Authentication
- Login/logout
- Biometric authentication (Touch ID / Face ID)
- Secure token storage

### 2. User Profile
- View profile
- Edit profile
- Settings

### 3. Orders
- Order history
- Order details
- Push notifications for order updates

## Impact of Backend Changes

### Critical Impact (Breaking Changes)

**Scenario**: Backend modifies `/auth/login` response structure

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
  email_verified: boolean;
  requires_2fa: boolean;
}

// Impact:
// ❌ CRITICAL - App will crash or fail to login
// - Must update mobile app code
// - Must submit to App Store / Play Store
// - Review process takes 1-7 days
// - Old app versions in wild will break!
// 
// Solution:
// - Backend must maintain backward compatibility
// - Use API versioning (/v1/auth/login, /v2/auth/login)
// - Or make new fields optional
// - Force app update for critical changes
```

### Medium Impact (Non-Breaking but Important)

**Scenario**: Backend adds optional fields

```typescript
// Adding optional field (safe)
interface User {
  id: number;
  email: string;
  last_login_at?: string;  // Optional - OK!
}

// Impact:
// ✓ Existing apps continue working
// - Update app when convenient
// - Gradual rollout
```

## Mobile-Specific Challenges

### 1. App Store Review Time
- iOS: 1-7 days review
- Android: Few hours to 1 day
- **Cannot deploy immediately!**

### 2. Users Don't Update
- Many users stay on old versions
- Must support N-2 versions (current and 2 previous)
- Breaking changes are **extremely expensive**

### 3. Offline Support
- Mobile apps work offline
- Cached data may be stale
- Must handle API changes gracefully

## Deployment Strategy

### For Backend Breaking Changes:

```
Week 1: Backend adds new optional fields (backward compatible)
        Mobile app can start using them

Week 2: Mobile app update submitted to stores
        - iOS review (1-7 days)
        - Android review (few hours)

Week 3: Apps approved and rolling out to users
        Users gradually update

Week 4: Monitor adoption rate
        Wait until >90% users on new version

Week 5+: Backend can make fields required or remove old fields
        (only if necessary)
```

### Best Practices:

1. **API Versioning**: Use `/v1/`, `/v2/` in URLs
2. **Optional Fields**: Always make new fields optional initially
3. **Deprecation Period**: Give 3-6 months notice before removing APIs
4. **Force Update**: Only for critical security issues
5. **Feature Flags**: Test changes with small percentage of users

## Example API Calls

```typescript
// Login with error handling
try {
  const response = await axios.post('/auth/login', {
    email,
    password
  });
  
  // Store token securely
  await SecureStore.setItemAsync('auth_token', response.data.token);
  
} catch (error) {
  if (error.response?.status === 401) {
    // Invalid credentials
  } else if (error.response?.status === 400) {
    // Bad request - possibly API changed!
    Alert.alert('App Update Required', 'Please update the app');
  }
}

// Get user with offline fallback
const getUser = async (userId: number) => {
  try {
    const response = await axios.get(`/users/${userId}`);
    await AsyncStorage.setItem(`user_${userId}`, JSON.stringify(response.data));
    return response.data;
  } catch (error) {
    // Fallback to cached data
    const cached = await AsyncStorage.getItem(`user_${userId}`);
    return cached ? JSON.parse(cached) : null;
  }
};
```

## Critical Considerations

⚠️ **Mobile apps are the HIGHEST RISK for breaking changes!**

Why?
- Cannot force users to update
- App store review delays
- Users stay on old versions for months
- Breaking changes can strand users

**Always coordinate mobile deployments carefully!**

