# Preparation Reading List 📚

## 🎯 What to Read Before Real-World Testing

This guide tells you **exactly which documents to read** and in what order to prepare for testing with real GitHub PRs.

---

## 📖 Essential Reading (Must Read)

### 1. **GITHUB_SETUP_GUIDE.md** ⭐ START HERE
**Time:** 10 minutes  
**Why:** Learn how to publish your code to GitHub safely

**What you'll learn:**
- ✅ How to push code to GitHub
- ✅ Security checks (no API keys leaked)
- ✅ Repository setup and configuration
- ✅ Making your repo discoverable

**Action items:**
- Create GitHub repository
- Push your code
- Verify .env is not uploaded

---

### 2. **REAL_WORLD_TESTING_PLAN.md** ⭐ READ SECOND
**Time:** 15 minutes  
**Why:** Complete guide to testing with real PRs

**What you'll learn:**
- ✅ How to get API keys (GitHub + OpenAI)
- ✅ Test scenarios from simple to complex
- ✅ What to observe in results
- ✅ Cost considerations ($0.02-$0.10 per analysis)
- ✅ Troubleshooting common issues

**Action items:**
- Get GitHub Personal Access Token
- Get OpenAI API key (with GPT-4 access)
- Configure .env file
- Run system check

---

### 3. **USAGE_GUIDE.md** ⭐ READ THIRD
**Time:** 10 minutes  
**Why:** Learn how to use the CLI tool

**What you'll learn:**
- ✅ CLI commands and options
- ✅ How to analyze a PR
- ✅ Output formats (console + JSON)
- ✅ Examples with expected outputs

**Action items:**
- Test `python -m src.main version`
- Test `python -m src.main check`
- Practice analyze command format

---

## 📚 Supporting Documentation (Recommended)

### 4. **README.md**
**Time:** 10 minutes  
**Why:** Overall project understanding

**Sections to focus on:**
- How It Works (3-agent system)
- Quick Start (installation recap)
- Example Output (what to expect)
- Known Limitations (POC constraints)

---

### 5. **DEMO.md**
**Time:** 15 minutes  
**Why:** See concrete examples and scenarios

**Sections to focus on:**
- Demo 1: Safe Change (optional field)
- Demo 2: Breaking Change (required field)
- Demo 3: Internal Refactor (no impact)
- Understanding the Agents (how each works)

---

### 6. **TESTING_GUIDE.md**
**Time:** 5 minutes  
**Why:** Understand the test suite

**Sections to focus on:**
- Quick Start (running tests)
- Integration Test Scenarios
- Mock Mode (testing without API keys)

---

## 🔍 Reference Documentation (As Needed)

### 7. **SETUP.md**
**Time:** 5 minutes  
**When:** If you need to reinstall or set up on new machine

**Covers:**
- Virtual environment setup
- Dependency installation
- Configuration

---

### 8. **CODE_REVIEW.md**
**Time:** 20 minutes  
**When:** If you want to understand the code deeply

**Covers:**
- Code quality assessment
- Each agent's implementation
- Architecture decisions
- Potential improvements

---

### 9. **SAMPLE_REPOS_GUIDE.md**
**Time:** 10 minutes  
**When:** To understand the sample code structure

**Covers:**
- Sample repository structure
- Test scenarios explained
- Breaking vs safe changes
- Mobile-specific considerations

---

### 10. **tests/INTEGRATION_TESTS.md**
**Time:** 10 minutes  
**When:** To understand how tests work

**Covers:**
- Test scenarios in detail
- Mock data structure
- How to run specific tests
- Assertion patterns

---

## 📅 Suggested Reading Order

### Day 1: Setup and Basics (45 minutes)

```
Morning:
1. GITHUB_SETUP_GUIDE.md (10 min)
   → Action: Push code to GitHub

2. REAL_WORLD_TESTING_PLAN.md (15 min)
   → Action: Get API keys, configure .env

3. USAGE_GUIDE.md (10 min)
   → Action: Run system check

4. README.md (10 min)
   → Action: Understand architecture
```

### Day 2: Testing and Validation (30 minutes)

```
Morning:
5. DEMO.md (15 min)
   → Action: Understand test scenarios

6. TESTING_GUIDE.md (5 min)
   → Action: Run integration tests

7. SAMPLE_REPOS_GUIDE.md (10 min)
   → Action: Review sample code
```

### As Needed: Deep Dive

```
8. CODE_REVIEW.md (when debugging)
9. tests/INTEGRATION_TESTS.md (when writing tests)
10. SETUP.md (when troubleshooting environment)
```

---

## ✅ Pre-Testing Checklist

After reading the essential docs, verify:

### Technical Setup
- [ ] Code pushed to GitHub successfully
- [ ] .env file configured with API keys
- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] System check passes: `python -m src.main check`

### Understanding
- [ ] Know how to get GitHub PR URL
- [ ] Understand the 3-agent workflow
- [ ] Know what "breaking change" means
- [ ] Understand risk levels (LOW/MEDIUM/HIGH/CRITICAL)
- [ ] Know cost implications (~$0.02-$0.10 per analysis)

### Safety
- [ ] .env file NOT uploaded to GitHub
- [ ] .gitignore properly configured
- [ ] API keys kept secure
- [ ] Understand rate limits (OpenAI + GitHub)

---

## 🎓 Key Concepts to Understand

Before testing, make sure you understand:

### 1. **Breaking vs Safe Changes**

**Breaking Changes** (HIGH risk):
- Adding required field to API response
- Removing an endpoint
- Changing authentication flow
- Modifying database schema

**Safe Changes** (LOW risk):
- Adding optional field
- Adding new endpoint
- Refactoring internal code
- Fixing bugs

### 2. **The 3 Agents**

**ChangeAnalyzer:**
- Analyzes what changed in the PR
- Uses GPT-4 for semantic understanding
- Identifies APIs, schemas, functions
- Detects breaking changes

**DependencyMapper:**
- Finds which repos depend on changed code
- Uses static analysis + dependency graph + LLM
- Provides confidence scores

**ImpactAssessor:**
- Calculates risk score (0-10)
- Determines risk level
- Generates specific recommendations
- Considers mobile/frontend implications

### 3. **Risk Levels**

- **LOW (0-3):** Safe changes, minimal impact
- **MEDIUM (4-6):** Some coordination needed
- **HIGH (7-8):** Breaking change, multi-repo coordination
- **CRITICAL (9-10):** Security or critical system changes

### 4. **Cost Structure**

**Per Analysis:**
- GitHub API: Free (5,000 requests/hour)
- OpenAI GPT-4: ~$0.02-$0.10 per PR
- OpenAI GPT-3.5: ~$0.002-$0.01 per PR

**Tips:**
- Use integration tests (mocked) for development
- Use real API only for validation
- Start with small PRs (1-3 files)

---

## 📊 What to Expect from Testing

### Scenario 1: Your First Test (Small PR)

**Example:** Add a comment or fix a typo

**Expected Result:**
```
✓ Analysis complete
Risk Level: LOW
Impact Score: 1.5/10
Recommendations:
  • Internal change - no external impact
  • Safe to merge
```

### Scenario 2: Add Optional Field

**Example:** Add `last_login_at?: datetime` to User model

**Expected Result:**
```
✓ Analysis complete
Risk Level: LOW
Impact Score: 3.0/10
Changed Components:
  • User schema (added optional field)
Recommendations:
  • Optional field - no breaking changes
  • Update API documentation
```

### Scenario 3: Breaking Change

**Example:** Add required field `email_verified: bool`

**Expected Result:**
```
⚠️ Analysis complete
Risk Level: HIGH
Impact Score: 8.5/10
🔴 BREAKING CHANGES DETECTED
Affected Repositories:
  • frontend-app
  • mobile-app
Recommendations:
  • Coordinate multi-repo deployment
  • Mobile app store update required (1-7 days)
```

---

## 🚀 Quick Start Commands

After reading, these are your main commands:

```bash
# 1. Activate environment
source venv/bin/activate

# 2. System check
python -m src.main check

# 3. Analyze a PR (REAL API CALL - costs money!)
python -m src.main analyze https://github.com/owner/repo/pull/123

# 4. Save results to file
python -m src.main analyze <PR_URL> --output report.json

# 5. Run tests (FREE - uses mocks)
pytest tests/test_integration.py -v
```

---

## 💡 Pro Tips

### Tip 1: Start Small
Begin with your own repository where you can:
- Control the changes
- Verify accuracy manually
- Iterate quickly

### Tip 2: Use Mock Mode First
Test the workflow without API costs:
```bash
python test_workflow.py --mock
```

### Tip 3: Save Everything
Keep a testing log:
```bash
mkdir testing-logs
python -m src.main analyze <PR_URL> --output testing-logs/test-$(date +%Y%m%d).json
```

### Tip 4: Compare with Manual Analysis
Before running the analyzer:
1. Manually review the PR
2. Note what you think the impact is
3. Run the analyzer
4. Compare results

### Tip 5: Watch Costs
Check OpenAI usage:
- Visit: https://platform.openai.com/usage
- Set billing alerts
- Use GPT-3.5 for testing (cheaper)

---

## 📞 Getting Help

### If You Get Stuck

1. **Check Troubleshooting** in REAL_WORLD_TESTING_PLAN.md
2. **Review Example Output** in DEMO.md
3. **Check Logs** for error messages
4. **Test with Mock Mode** first
5. **Verify API Keys** are correct

### Common Questions

**Q: How much will testing cost?**
A: ~$0.02-$0.10 per PR with GPT-4, much less with GPT-3.5

**Q: Can I test without API keys?**
A: Yes! Run `python test_workflow.py --mock`

**Q: How long does analysis take?**
A: Typically 30-90 seconds for small PRs

**Q: What if results are inaccurate?**
A: Start with simple PRs, compare with manual review, document findings

---

## ✅ You're Ready When...

You can answer these questions:

- [ ] How do I push code to GitHub safely?
- [ ] Where do I get API keys?
- [ ] How do I configure .env?
- [ ] What command analyzes a PR?
- [ ] What's the difference between breaking and safe changes?
- [ ] How much will testing cost?
- [ ] What are the 3 agents and what do they do?
- [ ] How do I interpret the risk level?

---

## 🎯 Next Steps

1. **Read the 3 essential docs** (GITHUB_SETUP_GUIDE, REAL_WORLD_TESTING_PLAN, USAGE_GUIDE)
2. **Push code to GitHub**
3. **Get API keys and configure .env**
4. **Run system check**
5. **Try your first test with a small PR**
6. **Document results and iterate**

---

**Happy Testing!** 🚀

Remember: Start small, test incrementally, and document your findings!

