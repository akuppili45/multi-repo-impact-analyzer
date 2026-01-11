# Quick Start: Real-World Testing 🚀

## 📖 30-Minute Guide to Your First Real Test

---

## Step 1: Read These 3 Docs (20 minutes)

### ✅ Must Read (in order):

1. **GITHUB_SETUP_GUIDE.md** (10 min)
   - How to push code safely to GitHub
   
2. **REAL_WORLD_TESTING_PLAN.md** (15 min, focus on Prerequisites section)
   - How to get API keys
   - How to configure .env

3. **USAGE_GUIDE.md** (5 min, focus on Commands section)
   - How to run the analyzer

---

## Step 2: Get API Keys (10 minutes)

### GitHub Personal Access Token

1. Go to: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Give it a name: "Multi-Repo Analyzer"
4. Select scopes:
   - ✅ `repo` (Full control of private repositories)
   - ✅ `read:org` (Read org and team membership)
5. Click "Generate token"
6. **Copy the token immediately** (you won't see it again!)

### OpenAI API Key

1. Go to: https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Name it: "Multi-Repo Analyzer"
4. **Copy the key immediately**

**Note:** You need GPT-4 access (may require payment method on file)

---

## Step 3: Configure .env (2 minutes)

```bash
cd /home/messx/Projects/multi-repo-impact-analyzer

# Copy example file
cp .env.example .env

# Edit with your keys
nano .env
```

Add:
```bash
GITHUB_TOKEN=ghp_your_actual_token_here
OPENAI_API_KEY=sk-your_actual_key_here
```

Save and exit (Ctrl+X, then Y, then Enter)

---

## Step 4: Verify Setup (2 minutes)

```bash
# Activate virtual environment
source venv/bin/activate

# Run system check
python -m src.main check
```

**Expected output:**
```
✓ GitHub API: Configured
✓ OpenAI API: Configured
✓ Dependency Graph: Loaded (7 repos)
✓ Sample Repos: Available (3 repos)

System Status: Ready
```

---

## Step 5: Your First Test (5 minutes)

### Option A: Create a Test PR in Your Repo

```bash
# Clone your own repository
cd /tmp
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO

# Create test branch
git checkout -b test/analyzer-demo

# Make a tiny change (add a comment)
echo "# Test comment for analyzer" >> README.md

# Commit and push
git add README.md
git commit -m "Test: Add comment for analyzer demo"
git push origin test/analyzer-demo

# Create PR
gh pr create --title "Test: Analyzer Demo" --body "Testing the analyzer"
```

### Option B: Use a Public PR

Find a small, recent PR from a public repository:
- FastAPI: https://github.com/tiangolo/fastapi/pulls
- Flask: https://github.com/pallets/flask/pulls
- Any repo you're familiar with

---

## Step 6: Run Analysis (2 minutes)

```bash
cd /home/messx/Projects/multi-repo-impact-analyzer
source venv/bin/activate

# Run analyzer
python -m src.main analyze https://github.com/YOUR_USERNAME/YOUR_REPO/pull/XXX
```

**This will:**
1. Fetch PR data from GitHub (5-10 seconds)
2. Analyze changes with GPT-4 (20-40 seconds)
3. Map dependencies (10-20 seconds)
4. Assess impact (10-20 seconds)
5. Display beautiful report

**Cost:** ~$0.02-$0.10

---

## Step 7: Review Results (5 minutes)

Check that you see:

```
🔍 Multi-Repository Impact Analyzer
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Analyzing PR #XXX: [Title]
Repository: [repo-name]
Author: [author]

⚙️  Running Analysis Pipeline...
  ✓ ChangeAnalyzer: Found X changed files
  ✓ DependencyMapper: Found Y repositories
  ✓ ImpactAssessor: Risk score Z/10

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 IMPACT REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[Risk level, changes, recommendations...]
```

---

## ✅ Success Criteria

Your first test is successful if:

- [ ] Analysis completes without errors
- [ ] Changed files are correctly identified
- [ ] Risk level makes sense for the change
- [ ] Recommendations are relevant
- [ ] Total time < 2 minutes

---

## 🐛 Troubleshooting

### Error: "GitHub API error"

**Check:**
```bash
# Test GitHub token
curl -H "Authorization: token YOUR_TOKEN" https://api.github.com/user

# Should show your GitHub profile
```

### Error: "OpenAI API error"

**Check:**
1. Is your API key correct?
2. Do you have GPT-4 access?
3. Is there a payment method on file?
4. Check usage: https://platform.openai.com/usage

### Error: "Module not found"

**Fix:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

---

## 💰 Cost Tracking

After your test, check costs:

**OpenAI:**
- Visit: https://platform.openai.com/usage
- Look for recent API call
- Should be ~$0.02-$0.10

**GitHub:**
- Free (within rate limits)
- Check: https://api.github.com/rate_limit

---

## 📝 Document Your Results

Create a test log:

```bash
# Save your first test
cat > testing-logs/first-test.md << 'EOF'
# First Real Test

## Date: $(date)

## PR Tested
- URL: [your PR URL]
- Type: [add comment / fix typo / etc]

## Results
- Risk Level: [LOW/MEDIUM/HIGH]
- Impact Score: [X/10]
- Accuracy: [compared to your manual assessment]

## Notes
- What worked well:
- What could be improved:
- Questions:
EOF
```

---

## 🎯 Next Steps

After your first successful test:

1. **Try a Breaking Change** - Test with a PR that adds a required field
2. **Test Different Repos** - Try various repositories
3. **Compare Results** - Manual review vs automated
4. **Adjust Prompts** - If accuracy is low
5. **Write Blog Post** - Share your findings!

---

## 📚 Full Documentation

For detailed information, see:

- **GITHUB_SETUP_GUIDE.md** - Publishing to GitHub
- **REAL_WORLD_TESTING_PLAN.md** - Comprehensive testing guide
- **PREPARATION_READING_LIST.md** - All docs to read
- **USAGE_GUIDE.md** - CLI commands
- **DEMO.md** - Example scenarios

---

## 🎊 Congratulations!

You've completed your first real-world test!

**You've now:**
- ✅ Set up API keys
- ✅ Configured the system
- ✅ Analyzed a real PR
- ✅ Seen the AI in action

**Next:** Try more complex scenarios and share your results!

---

**Questions?** Check REAL_WORLD_TESTING_PLAN.md for detailed troubleshooting.

**Ready for more?** See test scenarios in REAL_WORLD_TESTING_PLAN.md.

