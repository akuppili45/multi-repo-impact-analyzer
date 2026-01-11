# Sample Repositories Guide

## Quick Reference

This directory contains **minimal but functional** code demonstrating a realistic multi-repo system.

### File Structure

```
sample-repos/
├── README.md                          # This file
├── backend-api/                       # Python/FastAPI REST API
│   ├── api/
│   │   ├── __init__.py
│   │   ├── auth.py                   # Login, logout, token verification
│   │   ├── users.py                  # User CRUD operations
│   │   └── orders.py                 # Order management
│   ├── main.py                       # FastAPI application
│   ├── requirements.txt              # Python dependencies
│   └── README.md                     # Backend documentation
├── frontend-app/                     # React/TypeScript web app
│   ├── src/
│   │   ├── types/
│   │   │   └── api.ts               # Type definitions
│   │   ├── services/
│   │   │   └── api.ts               # API client (axios)
│   │   └── components/
│   │       ├── LoginPage.tsx        # Login form
│   │       └── UserProfile.tsx      # User profile display
│   ├── package.json                 # Node dependencies
│   └── README.md                    # Frontend documentation
└── mobile-app/                      # React Native mobile app
    ├── src/
    │   ├── types/
    │   │   └── api.ts               # Type definitions
    │   ├── services/
    │   │   └── api.ts               # API client with offline support
    │   └── screens/
    │       ├── LoginScreen.tsx      # Login screen
    │       └── OrdersScreen.tsx     # Orders list
    ├── package.json                 # Node dependencies
    └── README.md                    # Mobile documentation
```

## Key Code Examples

### Backend API Endpoint (Python)

```python
# backend-api/api/auth.py
class LoginResponse(BaseModel):
    token: str
    user_id: int
    # NOTE: Adding 'email_verified: bool' as required
    # would be a BREAKING CHANGE!

@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    # Returns JWT token
    return LoginResponse(token="jwt_...", user_id=1)
```

### Frontend API Call (TypeScript)

```typescript
// frontend-app/src/services/api.ts
export interface LoginResponse {
  token: string;
  user_id: number;
  // BREAKING CHANGE: If backend adds required field,
  // TypeScript will error until we update!
}

export const authApi = {
  login: async (email: string, password: string) => {
    const response = await api.post<LoginResponse>('/auth/login', {
      email, password
    });
    return response.data;
  }
};
```

### Mobile API Call (React Native)

```typescript
// mobile-app/src/services/api.ts
export const authApi = {
  login: async (email: string, password: string) => {
    try {
      const response = await api.post('/auth/login', { email, password });
      return response.data;
    } catch (error) {
      if (error.response?.status === 400) {
        // API contract changed!
        throw new Error('APP_UPDATE_REQUIRED');
      }
    }
  }
};
```

## Impact Analysis Examples

### Example 1: Safe Change ✅

**PR:** Add optional field to User model

```python
# backend-api/api/users.py
class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime
    last_login_at: Optional[datetime] = None  # NEW optional field
```

**Impact:**
- ✅ frontend-app: No changes needed (optional field)
- ✅ mobile-app: No changes needed (optional field)
- ✅ Risk: LOW

**LLM Analysis:**
```
✓ Change: Added optional field 'last_login_at'
✓ Impacted: frontend-app, mobile-app
✓ Breaking: No
✓ Risk: LOW
✓ Action: Optional - clients can use new field when ready
```

---

### Example 2: Breaking Change ⚠️

**PR:** Add required field to LoginResponse

```python
# backend-api/api/auth.py
class LoginResponse(BaseModel):
    token: str
    user_id: int
    email_verified: bool  # NEW required field - BREAKING!
```

**Impact:**
- ⚠️ frontend-app: TypeScript errors, must update
- ⚠️ mobile-app: Runtime errors, must update + app store submission
- 🚨 Risk: HIGH

**LLM Analysis:**
```
⚠️ Change: Added required field 'email_verified' to LoginResponse
⚠️ Impacted: frontend-app (src/types/api.ts, src/services/api.ts)
⚠️ Impacted: mobile-app (src/types/api.ts, src/services/api.ts)
⚠️ Breaking: YES
🚨 Risk: HIGH

Recommendations:
1. Add field as optional first (backend)
2. Deploy frontend updates
3. Submit mobile app to stores (1-7 days review)
4. Wait 90 days for user updates
5. Then make field required
```

---

### Example 3: Internal Refactor ✅

**PR:** Refactor internal password hashing

```python
# backend-api/api/auth.py
def _hash_password(password: str) -> str:
    # NEW: Use bcrypt instead of plain SHA256
    return bcrypt.hashpw(password, bcrypt.gensalt())
```

**Impact:**
- ✅ frontend-app: No impact (internal change)
- ✅ mobile-app: No impact (internal change)
- ✅ Risk: LOW

**LLM Analysis:**
```
✓ Change: Refactored internal method '_hash_password'
✓ Impacted: None (internal implementation)
✓ Breaking: No
✓ Risk: LOW
✓ Action: None required
```

## Running the Code

### Backend API

```bash
cd sample-repos/backend-api

# Install dependencies
pip install -r requirements.txt

# Run server
python main.py

# Test
curl http://localhost:8000/
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password"}'
```

### Frontend App

```bash
cd sample-repos/frontend-app

# Install dependencies
npm install

# Run dev server
npm run dev

# Open http://localhost:5173
```

### Mobile App

```bash
cd sample-repos/mobile-app

# Install dependencies
npm install

# Run iOS simulator
npm run ios

# Run Android emulator
npm run android
```

## Using in Impact Analyzer

```bash
# Analyze a PR
python -m src.main analyze https://github.com/user/backend-api/pull/123

# The analyzer will:
# 1. Fetch PR changes
# 2. Parse backend-api code
# 3. Find references in frontend-app and mobile-app
# 4. Use LLM to assess impact
# 5. Generate risk score and recommendations
```

## Why This Matters

### Type Safety

TypeScript in frontend/mobile **enforces** API contracts:

```typescript
// If backend changes LoginResponse, TypeScript errors appear immediately!
const login = (data: LoginResponse) => {
  localStorage.setItem('token', data.token);
  localStorage.setItem('user_id', data.user_id.toString());
  // If 'email_verified' is added as required, TypeScript will error here
};
```

### Mobile-Specific Risks

Mobile apps have unique deployment challenges:

1. **App Store Review**: 1-7 days for iOS, hours to 1 day for Android
2. **User Updates**: Users don't update immediately (90-day cycle typical)
3. **Backward Compatibility**: Must support old versions for months
4. **Breaking Changes**: Can affect users for extended periods

### Real-World Scenarios

These examples mirror actual production issues:

- Stripe API v1 → v2 migration (required 6-month overlap)
- AWS SDK breaking changes (support old versions for 1+ year)
- Mobile SDK updates (careful rollout required)

## Testing with the Analyzer

### Test Scenario 1: Add Optional Field

```bash
# Create a branch
cd sample-repos/backend-api
git checkout -b add-last-login

# Edit api/users.py
# Add: last_login_at: Optional[datetime] = None

# Commit and create PR
git commit -am "Add last_login_at field"
git push

# Analyze
python -m src.main analyze https://github.com/.../pull/1

# Expected: LOW risk, no breaking changes
```

### Test Scenario 2: Add Required Field

```bash
# Create a branch
git checkout -b add-email-verified

# Edit api/auth.py
# Add: email_verified: bool  # to LoginResponse

# Commit and create PR
git commit -am "Add email verification"
git push

# Analyze
python -m src.main analyze https://github.com/.../pull/2

# Expected: HIGH risk, breaking change, multi-repo coordination required
```

### Test Scenario 3: Internal Refactor

```bash
# Create a branch
git checkout -b refactor-password-hash

# Edit api/auth.py
# Change _hash_password implementation

# Commit and create PR
git commit -am "Refactor password hashing"
git push

# Analyze
python -m src.main analyze https://github.com/.../pull/3

# Expected: LOW risk, internal change, no external impact
```

## Advanced Usage

### Custom Dependency Graph

Edit `data/mock_dependencies.json`:

```json
{
  "repositories": {
    "backend-api": {
      "depends_on": ["auth-lib", "database-schemas"],
      "used_by": ["frontend-app", "mobile-app", "reporting-service"]
    }
  }
}
```

### Adding More Repos

Create new directories:
- `sample-repos/reporting-service/`
- `sample-repos/auth-lib/`
- `sample-repos/design-system/`

Follow the same pattern: minimal functional code + inline comments.

## Summary

These sample repos provide:

✅ **Realistic examples** - Real API contracts and type definitions  
✅ **Breaking change scenarios** - Inline comments showing risks  
✅ **Multi-language support** - Python, TypeScript, React Native  
✅ **Dependency chains** - Frontend/mobile depend on backend  
✅ **Mobile considerations** - Offline support, app store delays  
✅ **LLM analysis targets** - Rich, semantic code for AI to analyze

They make the POC feel **production-ready** and demonstrate the **real-world value** of automated multi-repo impact analysis!

