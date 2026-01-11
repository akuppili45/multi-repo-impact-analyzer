# Integration Tests Documentation

## Overview

The integration tests verify that the complete multi-repo impact analyzer workflow works end-to-end, from PR URL input to impact report generation.

## Test Structure

### Test Files

1. **`test_integration.py`** - Main integration tests with realistic scenarios
2. **`test_scenarios.py`** - Test data and scenario definitions
3. **`test_models.py`** - Unit tests for data models
4. **`test_github_client.py`** - Unit tests for GitHub API client
5. **`test_change_analyzer.py`** - Unit tests for ChangeAnalyzer agent

### Test Classes

#### `TestIntegrationScenarios`

Tests complete workflows for realistic multi-repo scenarios based on `sample-repos/`.

**Scenarios:**

1. **Safe Optional Field** - Add optional field to User model (LOW risk)
2. **Breaking Required Field** - Add required field to LoginResponse (HIGH risk)
3. **Internal Refactor** - Refactor password hashing (LOW risk, no external impact)

#### `TestEndToEndWorkflow`

Tests the complete LangGraph workflow from start to finish:
- PR URL parsing
- ChangeAnalyzer execution
- DependencyMapper execution
- ImpactAssessor execution
- Final report generation

#### `TestErrorHandling`

Tests error handling and graceful degradation:
- GitHub API failures
- LLM API failures with fallback
- Invalid input handling

## Running Tests

### Quick Start

```bash
# Activate virtual environment
source venv/bin/activate

# Run all integration tests
./run_integration_tests.sh

# Run with verbose output
./run_integration_tests.sh --verbose

# Quick smoke test
./run_integration_tests.sh --quick
```

### Manual pytest Commands

```bash
# Run all integration tests
pytest tests/test_integration.py -v

# Run specific scenario
pytest tests/test_integration.py::TestIntegrationScenarios::test_scenario_1_safe_optional_field -v

# Run with detailed output
pytest tests/test_integration.py -vv --tb=long

# Run scenario data tests
pytest tests/test_scenarios.py -v
```

## Test Scenarios Explained

### Scenario 1: Safe Optional Field ✅

**Change:** Add `last_login_at: Optional[datetime]` to `UserResponse` in `backend-api/api/users.py`

**Why it's safe:**
- Optional field (has default value)
- Existing clients continue to work without changes
- Clients can adopt the new field when ready

**Expected Results:**
- Risk Level: LOW
- Breaking Changes: 0
- Affected Repos: frontend-app, mobile-app (can use when ready)
- Impact Score: ≤ 5.0

**LLM Analysis:**
```python
{
  "changed_components": [
    {
      "name": "UserResponse",
      "type": "schema",
      "description": "Added optional field last_login_at"
    }
  ],
  "breaking_changes": [],
  "recommendations": [
    "Optional field - no breaking changes",
    "Frontend and mobile apps can adopt when ready"
  ]
}
```

---

### Scenario 2: Breaking Required Field ⚠️

**Change:** Add `email_verified: bool` to `LoginResponse` in `backend-api/api/auth.py`

**Why it's breaking:**
- Required field (no default value)
- Existing clients expect only `token` and `user_id`
- TypeScript will error in frontend
- Mobile app will crash at runtime

**Expected Results:**
- Risk Level: HIGH or CRITICAL
- Breaking Changes: 1+
- Affected Repos: frontend-app, mobile-app (must update immediately)
- Impact Score: ≥ 7.0

**Mobile-Specific Risks:**
- App store review required (1-7 days)
- Cannot force users to update
- Old app versions will break
- Must support backward compatibility

**LLM Analysis:**
```python
{
  "changed_components": [
    {
      "name": "LoginResponse",
      "type": "schema",
      "description": "Added required field email_verified"
    }
  ],
  "breaking_changes": [
    {
      "component": "LoginResponse",
      "severity": "high",
      "description": "Added required field to response schema"
    }
  ],
  "recommendations": [
    "BREAKING CHANGE: Coordinate multi-repo deployment",
    "Make field optional first, then required after client updates",
    "Mobile: Submit to app stores, wait 90 days"
  ]
}
```

---

### Scenario 3: Internal Refactor ✅

**Change:** Refactor `_hash_password()` method in `backend-api/api/auth.py`

**Why it's safe:**
- Internal implementation detail (private method)
- No API contract changes
- No external dependencies

**Expected Results:**
- Risk Level: LOW
- Breaking Changes: 0
- Affected Repos: None (or minimal)
- Impact Score: ≤ 4.0

**LLM Analysis:**
```python
{
  "changed_components": [
    {
      "name": "_hash_password",
      "type": "function",
      "description": "Internal refactoring - no API changes"
    }
  ],
  "breaking_changes": [],
  "recommendations": [
    "Internal refactoring - no external impact",
    "Ensure password hash compatibility"
  ]
}
```

---

## Test Data Structure

### Mock GitHub PR Response

```python
{
    "number": 123,
    "title": "PR title",
    "body": "PR description",
    "base_branch": "main",
    "head_branch": "feature/branch",
    "author": "developer",
    "created_at": datetime.now(),
    "state": "open",
}
```

### Mock File Changes

```python
{
    "filename": "api/users.py",
    "status": "modified",
    "additions": 5,
    "deletions": 2,
    "patch": "@@ -10,6 +10,7 @@ class UserResponse...",
}
```

### Mock LLM Responses

Each agent expects specific response formats:

**ChangeAnalyzer:**
```python
{
    "changed_components": [...],
    "breaking_changes": [...],
    "change_types": ["feature", "bugfix", etc.],
    "summary": "Brief description"
}
```

**DependencyMapper:**
```python
{
    "implicit_dependencies": [
        {
            "repository": "frontend-app",
            "reason": "Uses endpoint X",
            "confidence": 0.9
        }
    ]
}
```

**ImpactAssessor:**
```python
{
    "recommendations": ["Action 1", "Action 2"],
    "failure_modes": ["Risk 1", "Risk 2"]
}
```

## Assertions

### Change Analysis Assertions

```python
# Verify files were analyzed
assert len(change_info.changed_files) > 0

# Verify components detected
assert any(comp.name == "UserResponse" for comp in change_info.changed_components)

# Verify breaking changes
assert len(change_info.breaking_changes) == 0  # or > 0 for breaking scenarios
```

### Dependency Analysis Assertions

```python
# Verify affected repos
affected_repos = [dep.repository for dep in dependency_info.affected_repositories]
assert "frontend-app" in affected_repos
assert "mobile-app" in affected_repos
```

### Impact Assessment Assertions

```python
# Verify risk level
assert impact.risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]

# Verify impact score
assert impact.impact_score <= 5.0  # Low risk

# Verify recommendations
assert len(impact.recommendations) > 0
```

## Mocking Strategy

### GitHub Client Mocking

```python
@pytest.fixture
def mock_github_client():
    client = Mock()
    client.parse_pr_url.return_value = ("owner", "repo", 123)
    client.get_pr.return_value = {...}
    client.get_file_changes.return_value = [...]
    return client
```

### LLM Client Mocking

```python
@pytest.fixture
def mock_llm_client():
    client = Mock()
    # Different responses for each agent
    client.analyze_code.side_effect = [
        {...},  # ChangeAnalyzer response
        {...},  # DependencyMapper response
        {...},  # ImpactAssessor response
    ]
    return client
```

## Coverage Goals

- **Line Coverage:** ≥ 80%
- **Branch Coverage:** ≥ 70%
- **Integration Paths:** All 3 scenarios covered

### Critical Paths to Test

1. ✅ Safe change detection
2. ✅ Breaking change detection
3. ✅ Internal change detection
4. ✅ Multi-repo dependency mapping
5. ✅ Risk scoring
6. ✅ Recommendation generation
7. ✅ Error handling
8. ✅ LLM fallback logic

## Continuous Integration

### GitHub Actions (Future)

```yaml
name: Integration Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.11
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run integration tests
        run: |
          pytest tests/test_integration.py -v
```

## Troubleshooting

### Common Issues

**Issue:** `ModuleNotFoundError: No module named 'src'`
```bash
# Solution: Ensure you're in project root
cd /path/to/multi-repo-impact-analyzer
python -m pytest tests/
```

**Issue:** Mock not working correctly
```bash
# Solution: Check mock setup order
# LLM mock needs side_effect for multiple calls
mock_llm.analyze_code.side_effect = [resp1, resp2, resp3]
```

**Issue:** Tests pass but workflow fails
```bash
# Solution: Test with real GitHub/LLM APIs
python -m src.main analyze <real-pr-url>
```

## Next Steps

After integration tests pass:

1. ✅ Run tests: `./run_integration_tests.sh`
2. ✅ Verify all scenarios pass
3. ✅ Check coverage: `pytest --cov=src tests/`
4. → Move to Step 11: Documentation
5. → Move to Step 12: Demo Preparation

## Related Files

- `tests/test_integration.py` - Main test file
- `tests/test_scenarios.py` - Test data
- `sample-repos/` - Test repositories
- `data/mock_dependencies.json` - Dependency graph
- `test_workflow.py` - Workflow testing script (root level)

---

**Last Updated:** 2026-01-10  
**Status:** Integration tests complete, ready for execution

