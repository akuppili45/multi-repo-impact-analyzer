# Real-World Testing Plan 🧪

## 📋 Overview

This guide helps you test the Multi-Repo Impact Analyzer with **real GitHub pull requests** instead of mocked data.

---

## 🎯 Prerequisites

### 1. API Keys Required

You need:

**GitHub Personal Access Token:**
- Go to: https://github.com/settings/tokens
- Click "Generate new token (classic)"
- Scopes needed:
  - ✅ `repo` (Full control of private repositories)
  - ✅ `read:org` (Read org and team membership)
- Copy token and save it

**OpenAI API Key:**
- Go to: https://platform.openai.com/api-keys
- Click "Create new secret key"
- Copy key and save it
- **Note:** You need GPT-4 access (may require paid account)

### 2. Configure Environment

```bash
cd /home/messx/Projects/multi-repo-impact-analyzer

# Copy example env file
cp .env.example .env

# Edit with your keys
nano .env
```

Add your keys:
```
GITHUB_TOKEN=ghp_your_github_token_here
OPENAI_API_KEY=sk-your_openai_key_here
```

### 3. Verify Setup

```bash
# Activate virtual environment
source venv/bin/activate

# Check system
python -m src.main check
```

Expected output:
```
✓ GitHub API: Configured
✓ OpenAI API: Configured
✓ Dependency Graph: Loaded
✓ Sample Repos: Available

System Status: Ready
```

---

## 🧪 Test Scenarios

### Scenario 1: Test with Your Own Repository ⭐ RECOMMENDED

**Best for first test** - You control the code and can verify results.

#### Step 1: Create a Test PR

```bash
# Clone your own repository
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO

# Create a test branch
git checkout -b test/analyzer

# Make a simple change (e.g., add a field to a model)
# Edit a file...
nano src/models/user.py  # Or any file

# Commit and push
git add .
git commit -m "Test: Add optional field to User model"
git push origin test/analyzer

# Create PR on GitHub
gh pr create --title "Test: Add optional field" --body "Testing impact analyzer"
```

#### Step 2: Analyze the PR

```bash
# Get PR URL from GitHub
# Example: https://github.com/YOUR_USERNAME/YOUR_REPO/pull/123

# Run analysis
python -m src.main analyze https://github.com/YOUR_USERNAME/YOUR_REPO/pull/123
```

#### Step 3: Verify Results

Check that the analyzer correctly identifies:
- ✅ Changed files
- ✅ Changed components (functions, classes, APIs)
- ✅ Type of change (feature, bugfix, refactor)
- ✅ Risk level

---

### Scenario 2: Public Open-Source Repository

**Test with real-world code** - Use a public repository you're familiar with.

#### Good Candidates:

**Small/Medium Projects:**
- FastAPI projects
- Flask applications
- React applications
- Node.js services

#### Example: Analyze a Real FastAPI PR

```bash
# Find a merged PR from a public FastAPI project
# Example URL: https://github.com/tiangolo/fastapi/pull/9000

python -m src.main analyze https://github.com/tiangolo/fastapi/pull/9000
```

**What to look for:**
- Does it identify the correct changed components?
- Are breaking changes detected correctly?
- Are recommendations relevant?

---

### Scenario 3: Multi-Repo System (If Available)

**Best test for multi-repo features** - Requires access to related repositories.

#### Example Setup:

If you have:
- `my-backend-api` repository
- `my-frontend-app` repository  
- Both in same organization

#### Step 1: Update Dependency Graph

Edit `data/mock_dependencies.json`:

```json
{
  "repositories": {
    "my-backend-api": {
      "depends_on": [],
      "used_by": ["my-frontend-app"]
    },
    "my-frontend-app": {
      "depends_on": ["my-backend-api"],
      "used_by": []
    }
  }
}
```

#### Step 2: Make a Breaking Change in Backend

```bash
# In my-backend-api
git checkout -b test/breaking-change

# Add required field to API response
# Edit api/users.py or similar
nano api/users.py

# Add: email_verified: bool  # Required field

git commit -am "Add email verification field"
git push origin test/breaking-change

# Create PR
gh pr create --title "Add email verification" --body "Requires frontend update"
```

#### Step 3: Analyze

```bash
python -m src.main analyze https://github.com/YOUR_ORG/my-backend-api/pull/XXX
```

**Expected Results:**
- ✅ Breaking change detected
- ✅ `my-frontend-app` listed as affected
- ✅ HIGH risk level
- ✅ Recommendations mention coordinated deployment

---

## 📊 Test Cases by Complexity

### Level 1: Simple Tests (Start Here) ✅

| Test | Description | Expected Result |
|------|-------------|-----------------|
| **Add Comment** | Add code comment | LOW risk, no impact |
| **Fix Typo** | Fix typo in string | LOW risk, minimal impact |
| **Add Optional Field** | Add optional parameter | LOW risk, safe change |
| **Internal Refactor** | Rename private method | LOW risk, no external impact |

### Level 2: Moderate Tests 🟡

| Test | Description | Expected Result |
|------|-------------|-----------------|
| **Add Endpoint** | New API endpoint | MEDIUM risk, additive change |
| **Modify Response** | Change API response structure | MEDIUM-HIGH risk if not optional |
| **Update Dependencies** | Bump package version | MEDIUM risk, depends on breaking |
| **Change Config** | Modify configuration | MEDIUM risk, deployment concern |

### Level 3: Complex Tests 🔴

| Test | Description | Expected Result |
|------|-------------|-----------------|
| **Breaking API Change** | Add required field | HIGH risk, breaking change |
| **Remove Endpoint** | Delete deprecated API | HIGH risk, breaking change |
| **Schema Migration** | Database schema change | HIGH risk, coordination needed |
| **Auth Changes** | Modify authentication | CRITICAL risk, security concern |

---

## 🔍 What to Observe

### 1. ChangeAnalyzer Output

**Good Signs:**
- ✅ Correctly identifies changed files
- ✅ Detects changed components (APIs, schemas, functions)
- ✅ Classifies change type accurately
- ✅ Identifies breaking changes when present

**Red Flags:**
- ❌ Misses obvious breaking changes
- ❌ Classifies feature as refactor
- ❌ Doesn't detect API changes
- ❌ Empty component list

### 2. DependencyMapper Output

**Good Signs:**
- ✅ Finds dependent repositories
- ✅ Confidence scores make sense
- ✅ Identifies implicit dependencies

**Red Flags:**
- ❌ No dependencies found for API change
- ❌ Confidence scores all 100% or 0%
- ❌ Lists unrelated repositories

### 3. ImpactAssessor Output

**Good Signs:**
- ✅ Risk level matches change severity
- ✅ Impact score correlates with risk
- ✅ Recommendations are specific and actionable
- ✅ Considers mobile/frontend implications

**Red Flags:**
- ❌ Breaking change shows LOW risk
- ❌ Safe change shows HIGH risk
- ❌ Generic recommendations
- ❌ Missing mobile considerations

---

## 💰 Cost Considerations

### OpenAI API Costs

**Per PR Analysis (estimated):**
- GPT-4: ~2,000-5,000 tokens
- Cost: ~$0.02-$0.10 per analysis
- GPT-3.5 Turbo: ~$0.002-$0.01 per analysis

### Tips to Minimize Costs:

1. **Start with Small PRs**
   - Test with 1-2 file changes first
   - Avoid PRs with 50+ files

2. **Use GPT-3.5 for Testing**
   - Edit `src/utils/llm_client.py`
   - Change default model to `gpt-3.5-turbo`
   - Less accurate but much cheaper

3. **Limit Test Runs**
   - Use integration tests (free, mocked)
   - Only use real API for final validation

4. **Cache Results**
   - Save analysis JSON
   - Reuse for testing output formatting

---

## 📝 Testing Checklist

### Before Each Test

- [ ] API keys configured in .env
- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] System check passes: `python -m src.main check`

### During Test

- [ ] Note PR URL
- [ ] Record start time
- [ ] Capture full output
- [ ] Save JSON report
- [ ] Note any errors

### After Test

- [ ] Compare output to manual analysis
- [ ] Verify accuracy of results
- [ ] Document any issues
- [ ] Update notes on improvements

---

## 🐛 Troubleshooting

### Issue: GitHub API Rate Limit

**Error:** `API rate limit exceeded`

**Solution:**
```bash
# Check rate limit
curl -H "Authorization: token YOUR_TOKEN" https://api.github.com/rate_limit

# Wait for reset or use authenticated token
```

### Issue: OpenAI API Error

**Error:** `Rate limit reached` or `Insufficient quota`

**Solutions:**
1. Check OpenAI billing: https://platform.openai.com/account/billing
2. Add payment method if needed
3. Wait for rate limit reset
4. Use GPT-3.5-turbo instead

### Issue: No Dependencies Found

**Possible Causes:**
- Mock dependency graph doesn't include your repos
- Repository not in organization scope
- Static analysis couldn't parse dependency files

**Solution:**
```bash
# Update mock dependency graph
nano data/mock_dependencies.json

# Add your repositories:
{
  "repositories": {
    "your-repo": {
      "depends_on": [],
      "used_by": ["other-repo"]
    }
  }
}
```

### Issue: Inaccurate Results

**What to check:**
1. Is the PR diff complete? (Check GitHub)
2. Are file types supported? (Python, TypeScript, JavaScript)
3. Is the LLM response being parsed correctly? (Check logs)
4. Are you testing with appropriate PR size? (<10 files recommended)

---

## 📊 Success Metrics

Track these metrics across tests:

### Accuracy Metrics

| Metric | Target | How to Measure |
|--------|--------|----------------|
| **Breaking Change Detection** | >90% | Compare with manual review |
| **Component Identification** | >85% | Check if APIs/functions found |
| **Dependency Discovery** | >80% | Verify affected repos |
| **Risk Level Accuracy** | >85% | Does risk match severity? |

### Performance Metrics

| Metric | Target | How to Measure |
|--------|--------|----------------|
| **Analysis Time** | <2 min | Time from start to report |
| **Token Usage** | <5k tokens | Check OpenAI dashboard |
| **Cost per Analysis** | <$0.10 | OpenAI API costs |

### Quality Metrics

| Metric | Target | How to Measure |
|--------|--------|----------------|
| **Recommendation Usefulness** | 4/5 | Manual rating |
| **False Positives** | <10% | Safe changes marked as breaking |
| **False Negatives** | <5% | Breaking changes marked as safe |

---

## 📁 Save Your Results

Create a testing log:

```bash
mkdir -p testing-logs

# After each test, save:
python -m src.main analyze <PR_URL> --output testing-logs/test-$(date +%Y%m%d-%H%M%S).json
```

Create a summary file:

```bash
# testing-logs/SUMMARY.md
# Test Results Summary

## Test 1: Add Optional Field
- **PR:** https://github.com/user/repo/pull/123
- **Date:** 2026-01-10
- **Result:** ✅ Correctly identified as LOW risk
- **Accuracy:** 9/10
- **Notes:** Missed one implicit dependency

## Test 2: Breaking Change
- **PR:** https://github.com/user/repo/pull/124
- **Date:** 2026-01-10
- **Result:** ✅ Correctly identified as HIGH risk
- **Accuracy:** 10/10
- **Notes:** Excellent recommendations
```

---

## 🚀 Next Steps After Testing

1. **Document Findings**
   - What worked well?
   - What needs improvement?
   - Any bugs or edge cases?

2. **Share Results**
   - Blog article with real examples
   - LinkedIn post with screenshots
   - GitHub README with case studies

3. **Iterate**
   - Fix identified issues
   - Improve prompts for better accuracy
   - Add support for more file types

4. **Plan Phase 2**
   - Based on real-world learnings
   - Address identified gaps
   - Add most-requested features

---

**Ready to test with real PRs?** 🎉

Start with Level 1 tests using your own repository!

