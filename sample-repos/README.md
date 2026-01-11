# Sample Repositories

This directory contains **minimal but functional** sample repositories that demonstrate a realistic multi-repo system for the POC.

## Purpose

These sample repos are used to:
1. **Demonstrate multi-repo dependencies** - Show how changes in one repo impact others
2. **Provide realistic test scenarios** - Enable integration testing with actual code
3. **Show impact analysis in action** - Illustrate breaking changes, API contracts, etc.

## Repositories

### 1. backend-api (Python/FastAPI)

**Description:** Core REST API service  
**Language:** Python 3.11+ / FastAPI  
**Dependencies:** None (it's the base service)  
**Used by:** frontend-app, mobile-app, reporting-service

**Key Files:**
- `main.py` - FastAPI application entry point
- `api/auth.py` - Authentication endpoints (login, logout, verify)
- `api/users.py` - User management endpoints
- `api/orders.py` - Order management endpoints
- `requirements.txt` - Python dependencies

**API Endpoints:**
```
POST   /auth/login      - User authentication
POST   /auth/logout     - User logout
GET    /auth/verify     - Token verification
GET    /users/{id}      - Get user by ID
GET    /users/          - List users
POST   /users/          - Create user
PUT    /users/{id}      - Update user
DELETE /users/{id}      - Delete user
GET    /orders/         - List orders
GET    /orders/{id}     - Get order by ID
POST   /orders/         - Create order
PUT    /orders/{id}/status - Update order status
```

**Running:**
```bash
cd backend-api
pip install -r requirements.txt
python main.py  # Runs on http://localhost:8000
```

---

### 2. frontend-app (React/TypeScript)

**Description:** Web application for end users  
**Language:** TypeScript / React 18  
**Dependencies:** backend-api  
**Used by:** None

**Key Files:**
- `src/types/api.ts` - TypeScript type definitions matching backend API
- `src/services/api.ts` - API client with axios
- `src/components/LoginPage.tsx` - Login form component
- `src/components/UserProfile.tsx` - User profile display
- `package.json` - Node.js dependencies

**API Dependencies:**
- Uses `POST /auth/login` for authentication
- Uses `GET /users/{id}` for user data
- Uses `GET /orders` for order history

**Impact Scenarios:**
- ✅ **Safe:** Backend adds optional field `last_login_at` to User
- ⚠️ **Breaking:** Backend adds required field `email_verified` to LoginResponse
- ⚠️ **Breaking:** Backend changes `/auth/login` response structure

**Running:**
```bash
cd frontend-app
npm install
npm run dev  # Runs on http://localhost:5173
```

---

### 3. mobile-app (React Native/TypeScript)

**Description:** iOS/Android mobile application  
**Language:** TypeScript / React Native  
**Dependencies:** backend-api  
**Used by:** None

**Key Files:**
- `src/types/api.ts` - TypeScript type definitions
- `src/services/api.ts` - API client with offline support
- `src/screens/LoginScreen.tsx` - Mobile login screen
- `src/screens/OrdersScreen.tsx` - Orders list with caching
- `package.json` - Node.js dependencies

**API Dependencies:**
- Uses `POST /auth/login` for authentication
- Uses `GET /users/{id}` for user data
- Uses `GET /orders` for order history

**Mobile-Specific Considerations:**
- **Offline support** - Caches API responses
- **Slow updates** - App store review takes days
- **Old versions** - Users don't update immediately
- **Critical impact** - Breaking changes affect users for months

**Impact Scenarios:**
- ✅ **Safe:** Backend adds optional fields
- ⚠️ **High Risk:** Backend changes required fields
- 🚨 **Critical:** Backend changes authentication flow

**Running:**
```bash
cd mobile-app
npm install
npm run ios     # iOS simulator
npm run android # Android emulator
```

---

## Test Scenarios

### Scenario 1: Low-Risk Change ✅
**Change:** Add optional field `last_login_at` to User model in backend-api

**Impact:**
- ✅ frontend-app: No changes required (field is optional)
- ✅ mobile-app: No changes required (can use cached data)
- ✅ reporting-service: Can start using new field when ready

**Risk Level:** LOW

---

### Scenario 2: High-Risk Change ⚠️
**Change:** Add required field `email_verified: boolean` to LoginResponse

**Impact:**
- ⚠️ frontend-app: Must update to handle `email_verified`
- ⚠️ mobile-app: Must update AND submit to app stores
- ⚠️ Risk: Old mobile app versions will break!

**Required Actions:**
1. Backend: Add field as optional first
2. Frontend: Deploy changes
3. Mobile: Submit app updates
4. Wait: 90 days for user updates
5. Backend: Make field required

**Risk Level:** HIGH

---

### Scenario 3: Internal Refactor ✅
**Change:** Refactor `_hash_password()` internal method in auth.py

**Impact:**
- ✅ frontend-app: No impact (internal change)
- ✅ mobile-app: No impact (internal change)
- ✅ Other services: No impact

**Risk Level:** LOW

---

## Dependency Graph

```
backend-api (Python/FastAPI)
    ↓ (depends on)
    ├─ auth-lib (password hashing) [NOT IMPLEMENTED IN POC]
    └─ database-schemas (data models) [NOT IMPLEMENTED IN POC]

    ↑ (used by)
    ├─ frontend-app (React/TypeScript) 
    ├─ mobile-app (React Native/TypeScript)
    └─ reporting-service (Python) [NOT IMPLEMENTED IN POC]
```

---

## Usage in POC

These repositories are used by the impact analyzer to:

1. **Fetch real code** - Use GitHub API to get actual files
2. **Analyze dependencies** - Parse `requirements.txt`, `package.json`
3. **Detect impacts** - LLM analyzes changed files vs dependent code
4. **Generate reports** - Produce impact assessments with specific examples

Example:
```bash
# Analyze a PR that changes backend-api/api/auth.py
python -m src.main analyze https://github.com/user/backend-api/pull/123

# Output shows:
# - Changed files: api/auth.py
# - Changed components: LoginResponse model
# - Impacted repos: frontend-app, mobile-app
# - Risk level: HIGH
# - Recommendations: Update mobile app, coordinate releases
```

---

## Extending for Full System

To convert to a full multi-repo system:

1. **Add more repos:**
   - `reporting-service` - Analytics service
   - `auth-lib` - Shared authentication library
   - `database-schemas` - Shared data models
   - `design-system` - Shared UI components

2. **Add real databases:**
   - PostgreSQL for backend-api
   - Redis for caching

3. **Add CI/CD:**
   - GitHub Actions workflows
   - Automated tests
   - Deployment pipelines

4. **Add monitoring:**
   - Error tracking
   - Performance monitoring
   - Usage analytics

---

## Notes

- **Minimal but realistic:** Code is simplified but demonstrates real patterns
- **Comments as documentation:** Inline comments explain breaking change scenarios
- **Type safety:** TypeScript ensures API contract compliance
- **Error handling:** Shows graceful degradation and offline support
- **Mobile considerations:** Highlights unique mobile deployment challenges

These sample repos make the POC feel complete and demonstrate the **real-world value** of automated multi-repo impact analysis!
