# Demo Script - Multi-Repo Impact Analyzer

## 🎬 Quick Demo (5 minutes)

This demo walks through the complete system using realistic scenarios.

---

## Prerequisites

```bash
# Ensure setup is complete
cd /home/messx/Projects/multi-repo-impact-analyzer
source venv/bin/activate

# Verify installation
python -m src.main version
```

---

## Demo 1: Safe Change (Optional Field) ✅

### Scenario
A backend developer wants to add tracking for user login activity by adding an optional `last_login_at` field to the User model.

### Steps

**1. Review the Change**

```bash
# Show the sample code
cat sample-repos/backend-api/api/users.py | grep -A 5 "class UserResponse"
```

Expected output:
```python
class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime
    # last_login_at: Optional[datetime] = None  # Commented for demo
```

**2. Run Analysis**

```bash
# Mock mode (no API keys needed)
python test_workflow.py --mock
```

**3. Expected Output**

```
✓ ChangeAnalyzer: Found 1 changed file
✓ DependencyMapper: Found 2 dependent repositories  
✓ ImpactAssessor: Risk score 3.5/10 (LOW)

RISK LEVEL: LOW

CHANGED COMPONENTS:
  • UserResponse (schema)
    - Added optional field: last_login_at

AFFECTED REPOSITORIES:
  • frontend-app (can adopt when ready)
  • mobile-app (can adopt when ready)

RECOMMENDATIONS:
  • Optional field - no breaking changes
  • Update API documentation
  • Frontend and mobile can adopt incrementally
```

**Why it's safe:**
- ✅ Optional field (has default value)
- ✅ Existing clients work without changes
- ✅ Clients can adopt when ready

---

## Demo 2: Breaking Change (Required Field) ⚠️

### Scenario
Security team wants to add email verification, requiring a new `email_verified` field in the login response.

### Steps

**1. Review the Change**

```bash
# Show the problematic change
cat sample-repos/backend-api/api/auth.py | grep -A 5 "class LoginResponse"
```

Expected output:
```python
class LoginResponse(BaseModel):
    token: str
    user_id: int
    # email_verified: bool  # BREAKING CHANGE!
```

**2. Show Frontend Type Definition**

```bash
cat sample-repos/frontend-app/src/types/api.ts | grep -A 5 "LoginResponse"
```

Expected output:
```typescript
export interface LoginResponse {
  token: string;
  user_id: number;
  // If backend adds required field, TypeScript will error!
}
```

**3. Run Analysis**

```bash
# This would analyze the breaking change PR
python -m src.main analyze <PR_URL>  # Requires real PR

# Or run integration test
pytest tests/test_integration.py::TestIntegrationScenarios::test_scenario_2_breaking_required_field -v
```

**4. Expected Output**

```
⚠️  RISK LEVEL: HIGH (Score: 8.5/10)

🔴 BREAKING CHANGES DETECTED:
  • LoginResponse schema modified
    - Added REQUIRED field: email_verified

AFFECTED REPOSITORIES:
  • frontend-app (Confidence: 95%)
    - Impact: TypeScript compilation will fail
    - File: src/types/api.ts

  • mobile-app (Confidence: 95%)
    - Impact: Runtime errors, app store update required
    - File: src/types/api.ts

RECOMMENDATIONS:
  1. ⚠️ BREAKING CHANGE: Coordinate multi-repo deployment
  2. Frontend: Update LoginResponse type
  3. Mobile: Update type + submit to app stores (1-7 day review)
  4. ⭐ BEST PRACTICE: Make field optional first
  5. Add feature flag for gradual rollout
  6. Wait 90 days for mobile users to update

POTENTIAL FAILURE MODES:
  • Old mobile app versions will crash on login
  • Frontend will have TypeScript errors
  • Cannot force mobile users to update immediately
```

**Why it's breaking:**
- 🚨 Required field (no default value)
- 🚨 TypeScript will error in frontend
- 🚨 Mobile app will crash
- 🚨 App store review delays (1-7 days)

---

## Demo 3: Internal Refactor (No Impact) ✅

### Scenario
Security team wants to improve password hashing by switching from SHA256 to bcrypt.

### Steps

**1. Review the Change**

```bash
# Show internal method change
cat sample-repos/backend-api/api/auth.py | grep -A 5 "_hash_password"
```

Expected output:
```python
def _hash_password(password: str) -> str:
    # Internal implementation - no API changes
    return hashlib.sha256(password.encode()).hexdigest()
```

**2. Run Analysis**

```bash
# Integration test
pytest tests/test_integration.py::TestIntegrationScenarios::test_scenario_3_internal_refactor -v
```

**3. Expected Output**

```
✓ RISK LEVEL: LOW (Score: 2.0/10)

CHANGED COMPONENTS:
  • _hash_password (function)
    - Internal refactoring only

AFFECTED REPOSITORIES:
  • None (internal change)

RECOMMENDATIONS:
  • Internal refactoring - no external impact
  • Ensure password hash compatibility for existing users
  • Update security documentation
```

**Why it's safe:**
- ✅ Internal implementation detail (private method)
- ✅ No API contract changes
- ✅ No external dependencies affected

---

## Demo 4: Real PR Analysis (Requires API Keys)

### Setup

```bash
# Configure API keys
cp .env.example .env
# Edit .env:
#   GITHUB_TOKEN=your_token
#   OPENAI_API_KEY=your_key
```

### Run Analysis

```bash
# Analyze a real GitHub PR
python -m src.main analyze https://github.com/owner/repo/pull/123

# Save report to file
python -m src.main analyze https://github.com/owner/repo/pull/123 --output report.json

# View saved report
cat report.json | jq
```

### Expected Flow

```
🔍 Multi-Repository Impact Analyzer
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Analyzing PR #123: [PR Title]
Repository: [repo-name]
Author: [author]

⚙️  Running Analysis Pipeline...
  ⏳ ChangeAnalyzer: Analyzing code changes...
  ✓ ChangeAnalyzer: Found X changed files, Y components
  
  ⏳ DependencyMapper: Mapping dependencies...
  ✓ DependencyMapper: Found Z dependent repositories
  
  ⏳ ImpactAssessor: Assessing impact...
  ✓ ImpactAssessor: Risk score W/10 (LEVEL)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 IMPACT REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[Detailed report follows...]
```

---

## Demo 5: CLI Commands

### Version Check

```bash
python -m src.main version
```

Output:
```
Multi-Repository Impact Analyzer
Version: 0.1.0 (POC)
Status: Ready
```

### Check System

```bash
python -m src.main check
```

Output:
```
✓ GitHub API: Configured
✓ OpenAI API: Configured
✓ Dependency Graph: Loaded (7 repos)
✓ Sample Repos: Available (3 repos)

System Status: Ready
```

### Help

```bash
python -m src.main --help
```

---

## Demo 6: Integration Tests

### Run All Tests

```bash
./run_integration_tests.sh
```

Expected output:
```
=================================
Multi-Repo Impact Analyzer
Integration Test Suite
=================================

✓ Virtual environment active
✓ pytest installed

Running integration tests...

tests/test_integration.py::TestIntegrationScenarios::test_scenario_1_safe_optional_field PASSED
tests/test_integration.py::TestIntegrationScenarios::test_scenario_2_breaking_required_field PASSED
tests/test_integration.py::TestIntegrationScenarios::test_scenario_3_internal_refactor PASSED
tests/test_integration.py::TestEndToEndWorkflow::test_complete_workflow_with_all_agents PASSED

=================================
✓ All tests passed!
=================================
```

### Run Specific Scenario

```bash
# Test breaking change scenario
pytest tests/test_integration.py::TestIntegrationScenarios::test_scenario_2_breaking_required_field -vv
```

---

## Demo 7: Understanding the Agents

### ChangeAnalyzer Agent

**What it does:**
- Fetches PR data from GitHub API
- Analyzes code diffs using GPT-4
- Identifies changed components (APIs, schemas, functions)
- Detects breaking changes
- Falls back to heuristics if LLM fails

**Example prompt to GPT-4:**
```
Analyze this Python code change and identify:
1. Changed components (APIs, functions, schemas, configs)
2. Breaking changes
3. Change types (feature, bugfix, refactor, breaking)

Code diff:
[actual diff from GitHub]
```

### DependencyMapper Agent

**What it does:**
- Parses dependency files (package.json, requirements.txt)
- Queries dependency graph for reverse dependencies
- Uses GPT-4 to infer implicit dependencies
- Merges findings with confidence scores

**Example prompt to GPT-4:**
```
Given this API change in backend-api:
- Changed component: LoginResponse (added field: email_verified)

Which repositories might be affected?
Consider: API clients, type definitions, mobile apps.
```

### ImpactAssessor Agent

**What it does:**
- Calculates impact score (0-10)
- Determines risk level (LOW/MEDIUM/HIGH/CRITICAL)
- Uses GPT-4 to generate recommendations
- Identifies potential failure modes

**Example prompt to GPT-4:**
```
Assess the impact of this change:
- Breaking change: Added required field to LoginResponse
- Affected repos: frontend-app, mobile-app

Provide:
1. Specific recommendations
2. Potential failure modes
3. Deployment coordination steps
```

---

## Demo 8: Sample Repositories

### Backend API (Python/FastAPI)

```bash
# View API endpoints
cat sample-repos/backend-api/main.py

# View auth endpoints
cat sample-repos/backend-api/api/auth.py

# View user endpoints
cat sample-repos/backend-api/api/users.py
```

### Frontend App (React/TypeScript)

```bash
# View type definitions
cat sample-repos/frontend-app/src/types/api.ts

# View API client
cat sample-repos/frontend-app/src/services/api.ts

# View login component
cat sample-repos/frontend-app/src/components/LoginPage.tsx
```

### Mobile App (React Native)

```bash
# View type definitions
cat sample-repos/mobile-app/src/types/api.ts

# View API client with offline support
cat sample-repos/mobile-app/src/services/api.ts

# View login screen
cat sample-repos/mobile-app/src/screens/LoginScreen.tsx
```

---

## Demo 9: Dependency Graph

### View Mock Dependencies

```bash
cat data/mock_dependencies.json | jq
```

Expected structure:
```json
{
  "repositories": {
    "backend-api": {
      "depends_on": ["auth-lib", "database-schemas"],
      "used_by": ["frontend-app", "mobile-app", "reporting-service"]
    },
    "frontend-app": {
      "depends_on": ["backend-api", "design-system"],
      "used_by": []
    }
  }
}
```

---

## Demo 10: Output Formats

### Console Output (Default)

Rich, colored output with:
- ✅ Status indicators
- 📊 Impact scores
- 🔴 Breaking changes
- 💡 Recommendations

### JSON Output

```bash
python -m src.main analyze <PR_URL> --output report.json

# View with jq
cat report.json | jq '.impact_assessment'
```

JSON structure:
```json
{
  "pr_url": "...",
  "change_info": {...},
  "dependency_info": {...},
  "impact_assessment": {
    "risk_level": "HIGH",
    "impact_score": 8.5,
    "recommendations": [...],
    "failure_modes": [...]
  }
}
```

---

## 🎓 Key Takeaways

### What This Demo Shows

1. **Semantic Understanding** - LLM understands code meaning, not just text
2. **Multi-Repo Awareness** - Finds impacts across repository boundaries
3. **Breaking Change Detection** - Identifies API contract violations
4. **Mobile Considerations** - Understands app store delays and backward compatibility
5. **Actionable Recommendations** - Provides specific steps, not generic advice

### Real-World Value

- ✅ **Catches issues early** - Before code is merged
- ✅ **Saves time** - No manual cross-repo analysis
- ✅ **Reduces incidents** - Prevents breaking changes from reaching production
- ✅ **Improves communication** - Alerts affected teams automatically
- ✅ **Learns patterns** - Can be trained on historical incidents

---

## 📝 Demo Checklist

Before presenting:

- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] API keys configured (for real PR analysis)
- [ ] Sample repos reviewed
- [ ] Integration tests passing
- [ ] Mock mode tested
- [ ] CLI commands verified

---

## 🚀 Next Steps After Demo

1. **Gather Feedback** - What would make this more useful?
2. **Test with Real PRs** - Analyze actual pull requests
3. **Measure Accuracy** - Compare with manual analysis
4. **Identify Gaps** - What's missing?
5. **Plan Phase 2** - Test planner, CI/CD gating, etc.

---

## 📖 Related Documentation

- [README.md](./README.md) - Project overview
- [USAGE_GUIDE.md](./USAGE_GUIDE.md) - Detailed CLI usage
- [TESTING_GUIDE.md](./TESTING_GUIDE.md) - Running tests
- [sample-repos/README.md](./sample-repos/README.md) - Understanding sample repos

---

**Last Updated:** January 10, 2026  
**Demo Duration:** 5-10 minutes  
**Status:** Ready to present! 🎉

