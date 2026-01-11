# Multi-Repository Impact Analyzer - POC

> **Proof of Concept**: Automated multi-repo impact analysis using LLMs and LangGraph

## 🎯 What This POC Demonstrates

This POC shows how LLMs and agent orchestration can automatically:
1. Analyze code changes in a GitHub PR
2. Discover cross-repository dependencies
3. Assess impact and calculate risk scores
4. Generate actionable recommendations

## 🏗️ Architecture (POC)

```
GitHub PR URL
    ↓
LangGraph Orchestrator
    ↓
┌─────────────────┬──────────────────┬─────────────────┐
│ Change Analyzer │ Dependency Mapper│ Impact Assessor │
│   (GPT-4)       │    (GPT-4)       │    (GPT-4)      │
└─────────────────┴──────────────────┴─────────────────┘
    ↓
Impact Report (Console + JSON)
```

## 📋 Prerequisites

- Python 3.11 or higher
- OpenAI API key (GPT-4 access recommended)
- GitHub Personal Access Token
- Git installed

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd multi-repo-impact-analyzer
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # On Linux/Mac
# OR
venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your API keys
nano .env  # or use your preferred editor
```

Required keys:
- `OPENAI_API_KEY`: Get from https://platform.openai.com/api-keys
- `GITHUB_TOKEN`: Create at https://github.com/settings/tokens (needs `repo` scope)

### 5. Run the POC

```bash
# Analyze a GitHub PR
python -m src.main --pr-url https://github.com/owner/repo/pull/123

# Example with verbose output
python -m src.main --pr-url https://github.com/owner/repo/pull/123 --verbose
```

## 📁 Project Structure

```
multi-repo-impact-analyzer/
├── src/
│   ├── main.py                    # CLI entry point
│   ├── agents/                    # Agent implementations
│   │   ├── change_analyzer.py
│   │   ├── dependency_mapper.py
│   │   └── impact_assessor.py
│   ├── models/
│   │   └── state.py               # State definitions
│   ├── utils/
│   │   ├── github_client.py       # GitHub API wrapper
│   │   └── llm_client.py          # OpenAI wrapper
│   └── workflows/
│       └── analysis_workflow.py   # LangGraph workflow
├── tests/                         # Unit tests
├── sample-repos/                  # Sample repos for testing
├── data/
│   └── mock_dependencies.json     # Mock dependency graph
├── output/                        # Analysis results
├── requirements.txt
├── .env.example
└── README_POC.md
```

## 🧪 Testing with Sample Data

We provide sample repositories for testing:

```bash
# Test with mock repositories
python -m src.main --sample-test scenario-1  # Non-breaking change
python -m src.main --sample-test scenario-2  # Breaking change
python -m src.main --sample-test scenario-3  # Internal refactor
```

## 📊 Example Output

```
✓ Fetching PR data...
✓ Change Analyzer: Found 3 changed files, 1 API change detected
✓ Dependency Mapper: Found 2 dependent repositories
✓ Impact Assessor: Risk score 7.5/10 (High)

📊 Impact Report:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔴 HIGH RISK CHANGE DETECTED

Changed Components:
  • API Endpoint: POST /users (response schema modified)
  • Breaking Change: Added required field 'email_verified'

Affected Repositories:
  • frontend-app (3 API calls impacted)
  • mobile-app (2 API calls impacted)

Recommendations:
  1. Add feature flag for email_verified field
  2. Update API documentation
  3. Notify frontend & mobile teams
  4. Plan coordinated deployment

Full report saved to: output/analysis_20250131_143022.json
```

## 🔧 Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_agents.py -v
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint
flake8 src/ tests/

# Type checking
mypy src/
```

## ⚠️ POC Limitations

This is a proof of concept with intentional limitations:

- ❌ No database (uses in-memory/JSON)
- ❌ No webhooks (manual trigger only)
- ❌ No UI/dashboard
- ❌ Limited to 3 core agents
- ❌ No historical tracking
- ❌ No production-grade error handling
- ❌ No performance optimization

These will be addressed in Phase 2.

## 📈 Success Metrics (POC)

- ✅ Analyzes a PR in < 2 minutes
- ✅ Correctly identifies changed components
- ✅ Discovers dependent repositories
- ✅ Generates actionable insights
- ✅ Demonstrates agent coordination

## 🐛 Troubleshooting

### "OpenAI API Error"
- Check your `OPENAI_API_KEY` in `.env`
- Verify you have API credits
- Check if you have GPT-4 access

### "GitHub API Rate Limit"
- Use authenticated requests (add `GITHUB_TOKEN`)
- Wait for rate limit to reset
- Use smaller PRs for testing

### "Module Not Found"
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

## 📚 Learn More

- [Full Documentation](./01_PROBLEM_STATEMENT.md)
- [Architecture Design](./02_ARCHITECTURE_DESIGN.md)
- [Technical Approach](./03_TECHNICAL_APPROACH.md)
- [POC Implementation Plan](./04_POC_PLAN.md)

## 🤝 Contributing

This is currently a personal POC project. Feedback welcome!

## 📝 License

TBD

---

**POC Version**: 0.1.0  
**Last Updated**: December 31, 2025



