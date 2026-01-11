# Testing Guide

## Quick Start

### 1. Setup Virtual Environment

```bash
# Create virtual environment
cd /home/messx/Projects/multi-repo-impact-analyzer
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Tests

```bash
# Quick smoke test
pytest tests/test_scenarios.py::test_scenario_data_completeness -v

# Run all integration tests
./run_integration_tests.sh

# Or use pytest directly
pytest tests/test_integration.py -v
```

## Test Organization

### Unit Tests
- `tests/test_models.py` - Data model tests
- `tests/test_github_client.py` - GitHub API client tests
- `tests/test_change_analyzer.py` - ChangeAnalyzer agent tests

### Integration Tests
- `tests/test_integration.py` - End-to-end workflow tests
- `tests/test_scenarios.py` - Test scenario data

### Test Documentation
- `tests/INTEGRATION_TESTS.md` - Detailed integration test docs

## Running Specific Tests

### By Test File

```bash
# Unit tests
pytest tests/test_models.py -v
pytest tests/test_github_client.py -v
pytest tests/test_change_analyzer.py -v

# Integration tests
pytest tests/test_integration.py -v
pytest tests/test_scenarios.py -v
```

### By Test Class

```bash
# Test specific scenario
pytest tests/test_integration.py::TestIntegrationScenarios -v

# Test workflow
pytest tests/test_integration.py::TestEndToEndWorkflow -v

# Test error handling
pytest tests/test_integration.py::TestErrorHandling -v
```

### By Test Method

```bash
# Test specific scenario
pytest tests/test_integration.py::TestIntegrationScenarios::test_scenario_1_safe_optional_field -v

# Test breaking change
pytest tests/test_integration.py::TestIntegrationScenarios::test_scenario_2_breaking_required_field -v
```

## Test Output Levels

### Default (--tb=auto)
```bash
pytest tests/test_integration.py
```

### Verbose (-v)
```bash
pytest tests/test_integration.py -v
```

### Very Verbose (-vv)
```bash
pytest tests/test_integration.py -vv
```

### With Full Traceback (--tb=long)
```bash
pytest tests/test_integration.py --tb=long
```

## Coverage

### Run with Coverage

```bash
# Install coverage
pip install pytest-cov

# Run tests with coverage
pytest tests/ --cov=src --cov-report=html

# View coverage report
open htmlcov/index.html
```

### Coverage Goals
- Line Coverage: ≥ 80%
- Branch Coverage: ≥ 70%
- Critical paths: 100%

## Integration Test Scenarios

### Scenario 1: Safe Optional Field ✅
**Risk:** LOW  
**Test:** `test_scenario_1_safe_optional_field`

```python
# Change: Add optional field to User model
class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime
    last_login_at: Optional[datetime] = None  # NEW

# Expected: No breaking changes, low risk
```

### Scenario 2: Breaking Required Field ⚠️
**Risk:** HIGH  
**Test:** `test_scenario_2_breaking_required_field`

```python
# Change: Add required field to LoginResponse
class LoginResponse(BaseModel):
    token: str
    user_id: int
    email_verified: bool  # NEW REQUIRED

# Expected: Breaking change, high risk, coordination needed
```

### Scenario 3: Internal Refactor ✅
**Risk:** LOW  
**Test:** `test_scenario_3_internal_refactor`

```python
# Change: Refactor internal method
def _hash_password(password: str) -> str:
    # Switch from SHA256 to bcrypt
    return bcrypt.hashpw(...)

# Expected: No external impact, low risk
```

## Mock Strategy

### GitHub Client

```python
mock_github_client.parse_pr_url.return_value = ("owner", "repo", 123)
mock_github_client.get_pr.return_value = {...}
mock_github_client.get_file_changes.return_value = [...]
```

### LLM Client

```python
# Sequential responses for different agents
mock_llm_client.analyze_code.side_effect = [
    {...},  # ChangeAnalyzer
    {...},  # DependencyMapper
    {...},  # ImpactAssessor
]
```

## Debugging Tests

### Print Debug Info

```bash
# Add -s to see print statements
pytest tests/test_integration.py -v -s
```

### Drop into Debugger

```python
# Add breakpoint in test
def test_scenario():
    result = analyze()
    import pdb; pdb.set_trace()  # Drop into debugger
    assert result is not None
```

### Use pytest --pdb

```bash
# Automatically drop into debugger on failure
pytest tests/test_integration.py --pdb
```

## Common Issues

### Issue: pytest not found

```bash
# Solution: Activate virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: Import errors

```bash
# Solution: Ensure you're in project root
cd /home/messx/Projects/multi-repo-impact-analyzer
pytest tests/
```

### Issue: Mock not working

```python
# Solution: Check mock setup
# Use side_effect for multiple calls
mock.method.side_effect = [result1, result2, result3]
```

## Continuous Integration (Future)

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest tests/ --cov=src
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## Test Data

Test data is defined in `tests/test_scenarios.py`:

```python
TestScenarioData.get_scenario_1_data()  # Safe change
TestScenarioData.get_scenario_2_data()  # Breaking change
TestScenarioData.get_scenario_3_data()  # Internal refactor
TestScenarioData.get_scenario_4_data()  # New endpoint
TestScenarioData.get_scenario_5_data()  # Remove endpoint
```

## Next Steps

After tests pass:

1. ✅ Run all tests: `./run_integration_tests.sh`
2. ✅ Check coverage: `pytest --cov=src tests/`
3. ✅ Review test output
4. → Move to Step 11: Documentation
5. → Move to Step 12: Demo Preparation

## Related Documentation

- `tests/INTEGRATION_TESTS.md` - Detailed integration test docs
- `USAGE_GUIDE.md` - CLI usage guide
- `README_POC.md` - POC overview
- `sample-repos/README.md` - Sample repositories guide

---

**Last Updated:** 2026-01-10  
**Status:** Integration tests complete, ready to run (requires venv setup)
