# Backend API Service

Core API service for the multi-repo system demo.

## Description

This is a mock backend API service written in Python (Flask/FastAPI).
It provides REST APIs consumed by frontend and mobile applications.

## APIs Provided

### Authentication
- `POST /auth/login` - User login
- `POST /auth/logout` - User logout
- `GET /auth/verify` - Verify token

### Users
- `GET /users/:id` - Get user by ID
- `POST /users` - Create new user
- `PUT /users/:id` - Update user
- `DELETE /users/:id` - Delete user

### Orders
- `GET /orders` - List orders
- `GET /orders/:id` - Get order by ID
- `POST /orders` - Create new order
- `PUT /orders/:id` - Update order

## Dependencies

This service depends on:
- **auth-lib** - Shared authentication library
- **database-schemas** - Shared database schemas
- PostgreSQL database
- Redis for caching

## Consumed By

This API is consumed by:
- **frontend-app** - Web application
- **mobile-app** - Mobile application
- **reporting-service** - Analytics service

## Technology Stack

- Language: Python 3.11
- Framework: FastAPI
- Database: PostgreSQL
- Cache: Redis
- Auth: JWT tokens

## Example Usage

```python
# User login
POST /auth/login
{
  "email": "user@example.com",
  "password": "secret"
}

Response:
{
  "token": "jwt_token_here",
  "user_id": 123,
  "email_verified": true
}
```

## Breaking Changes Example

If we add a **required** field like `email_verified` to the login response,
it's a breaking change because:
- Frontend app must handle the new field
- Mobile app must handle the new field
- Old clients will fail if they don't expect it

## Impact Analysis Scenarios

### Scenario 1: Non-Breaking Change (LOW Risk)
**Change**: Add optional field `last_login_at` to `/users/:id` response
- Impact: Existing clients ignore it
- Risk: LOW
- Action: Standard deployment

### Scenario 2: Breaking Change (HIGH Risk)
**Change**: Add required field `email_verified` to `/auth/login` response
- Impact: Frontend & mobile apps must be updated
- Risk: HIGH
- Action: Coordinate deployment, use feature flags

### Scenario 3: Internal Refactoring (LOW Risk)
**Change**: Refactor internal database queries
- Impact: No API changes, internal only
- Risk: LOW
- Action: Run integration tests, standard deployment

