# Multi-Repository Impact Analyzer 🔍

> **An intelligent, LLM-powered system for automated impact analysis across multi-repository systems using LangGraph, Groq, and OpenAI.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/LangGraph-latest-green.svg)](https://github.com/langchain-ai/langgraph)
[![Groq](https://img.shields.io/badge/Groq-Free-brightgreen.svg)](https://groq.com/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-orange.svg)](https://openai.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 What is This?

When you make a change to one service in a multi-repository system, how do you know what else might break? This tool **automatically analyzes GitHub pull requests** and tells you:

- 🔍 What changed (APIs, schemas, configs, dependencies)
- 🌐 Which other repositories are affected
- ⚠️ Whether it's a breaking change
- 📊 Risk level and impact score
- 💡 Specific recommendations for deployment

**Powered by LangGraph orchestrating 3 specialized AI agents** that work together to provide intelligent, semantic code analysis.

---

## ✨ Key Features

### Implemented in POC ✅

- **Semantic Code Analysis** - LLM understands code meaning, not just text matching
- **Multi-Repo Dependency Mapping** - Finds explicit and implicit cross-repo dependencies
- **Breaking Change Detection** - Identifies API contract violations
- **Risk Scoring** - Calculates impact scores (0-10) and risk levels (LOW/MEDIUM/HIGH/CRITICAL)
- **Actionable Recommendations** - Provides specific steps for safe deployment
- **Mobile-Aware** - Understands app store delays and backward compatibility needs
- **CLI Interface** - Easy-to-use command-line tool with rich output
- **LangGraph Orchestration** - Three agents working in sequence with state management

### Future Enhancements 🚀

- Test Plan Generation
- CI/CD Pipeline Integration
- Vector/Graph Database Storage
- GitHub Webhooks
- Slack/Teams Notifications
- Historical Analysis & Learning

---

## 🏗️ Architecture

```mermaid
graph LR
    A[GitHub PR] --> B[ChangeAnalyzer Agent]
    B --> C[DependencyMapper Agent]
    C --> D[ImpactAssessor Agent]
    D --> E[Impact Report]
    
    B -.->|fallback| F[Heuristic Analysis]
    C -.->|queries| G[Dependency Graph]
    D -.->|uses| H[Risk Scoring Algorithm]
    
    style B fill:#4CAF50
    style C fill:#2196F3
    style D fill:#FF9800
    style E fill:#9C27B0
```

### Three Intelligent Agents

1. **ChangeAnalyzer** 🔍
   - Fetches PR data from GitHub
   - Uses LLM to analyze semantic changes
   - Identifies changed components (APIs, schemas, configs)
   - Detects breaking changes
   - Fallback to heuristics if LLM fails

2. **DependencyMapper** 🌐
   - Performs static analysis (package.json, requirements.txt)
   - Queries dependency graph for reverse dependencies
   - Uses LLM to infer implicit dependencies
   - Merges findings with confidence scores

3. **ImpactAssessor** 📊
   - Calculates impact score (0-10 scale)
   - Determines risk level (LOW/MEDIUM/HIGH/CRITICAL)
   - Uses LLM to generate specific recommendations
   - Analyzes potential failure modes
   - References historical incidents

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- GitHub Personal Access Token
- **LLM API Key** (choose one):
  - **Groq API Key** (FREE, recommended) - Get it at [console.groq.com](https://console.groq.com/)
  - OR OpenAI API Key (requires credits) - Get it at [platform.openai.com](https://platform.openai.com/)

### Installation

```bash
# Clone the repository
git clone https://github.com/messX/multi-repo-impact-analyzer.git
cd multi-repo-impact-analyzer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure API keys
cp .env.example .env
# Edit .env and add your keys:
```

**Option 1: Using Groq (FREE & Fast!)** ⚡
```bash
# .env file
GITHUB_TOKEN=your_github_token_here
GROQ_API_KEY=your_groq_api_key_here
```

**Option 2: Using OpenAI**
```bash
# .env file
GITHUB_TOKEN=your_github_token_here
OPENAI_API_KEY=your_openai_api_key_here
```

**Note:** If both keys are set, Groq will be used by default (it's free and faster!).

### Usage

```bash
# Analyze a pull request
python -m src.main analyze --pr-url https://github.com/owner/repo/pull/123

# Save report to custom directory
python -m src.main analyze --pr-url https://github.com/owner/repo/pull/123 --output custom-dir/

# Output both console and JSON
python -m src.main analyze --pr-url https://github.com/owner/repo/pull/123 --format both

# Check environment setup
python -m src.main check-env

# Check version
python -m src.main version
```

### 🆓 Why Groq?

- **100% FREE** - No credit card required
- **10x Faster** than OpenAI GPT-4
- **Excellent Quality** - Uses Llama 3.3 70B model
- **Generous Limits** - 14,400 requests/day on free tier

[Get your free Groq API key →](https://console.groq.com/)

---

## 📊 Example Output

```bash
$ python -m src.main analyze https://github.com/owner/backend-api/pull/202

🔍 Multi-Repository Impact Analyzer
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Analyzing PR #202: Add email verification requirement
Repository: backend-api
Author: security-team

⚙️  Running Analysis Pipeline...
  ✓ ChangeAnalyzer: Found 1 changed file, 1 breaking change detected
  ✓ DependencyMapper: Found 2 dependent repositories
  ✓ ImpactAssessor: Risk score 8.5/10 (HIGH)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 IMPACT REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️  RISK LEVEL: HIGH (Score: 8.5/10)

🔴 BREAKING CHANGES DETECTED:

  • LoginResponse schema modified
    - Added required field: email_verified (bool)
    - Location: api/auth.py:18

📁 CHANGED COMPONENTS:

  • LoginResponse (schema)
    - Description: Added required email verification field
    - File: api/auth.py

🌐 AFFECTED REPOSITORIES:

  • frontend-app (Confidence: 95%)
    - Reason: Uses POST /auth/login endpoint
    - Impact: TypeScript compilation will fail

  • mobile-app (Confidence: 95%)
    - Reason: Uses POST /auth/login endpoint  
    - Impact: Runtime errors, app store update required

💡 RECOMMENDATIONS:

  1. BREAKING CHANGE: Coordinate multi-repo deployment
  2. Frontend: Update LoginResponse type in src/types/api.ts
  3. Mobile: Update LoginResponse + submit to app stores (1-7 day review)
  4. Consider making field optional first, then required after client updates
  5. Add feature flag for gradual rollout
  6. Wait 90 days for mobile user updates before enforcing

⚠️  POTENTIAL FAILURE MODES:

  • Old mobile app versions will crash on login
  • Frontend TypeScript errors until updated
  • Cannot force mobile users to update immediately

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📄 Full report saved to: output/analysis_20260110_143022.json
```

---

## 🧪 Running Tests

### Unit Tests

```bash
# Run all unit tests
pytest tests/test_models.py -v
pytest tests/test_github_client.py -v
pytest tests/test_change_analyzer.py -v
```

### Integration Tests

```bash
# Run integration test suite
./run_integration_tests.sh

# Or use pytest directly
pytest tests/test_integration.py -v

# Run specific scenario
pytest tests/test_integration.py::TestIntegrationScenarios::test_scenario_2_breaking_required_field -v
```

### Mock Mode (No API Keys Required)

```bash
# Test workflow without calling real APIs
python test_workflow.py --mock
```

---

## 📁 Project Structure

```
multi-repo-impact-analyzer/
├── src/
│   ├── agents/
│   │   ├── change_analyzer.py       # Agent 1: Analyzes PR changes
│   │   ├── dependency_mapper.py     # Agent 2: Maps dependencies
│   │   └── impact_assessor.py       # Agent 3: Assesses impact
│   ├── models/
│   │   └── state.py                 # Pydantic data models
│   ├── utils/
│   │   ├── github_client.py         # GitHub API wrapper
│   │   └── llm_client.py            # OpenAI API wrapper
│   ├── workflows/
│   │   └── analysis_workflow.py     # LangGraph workflow
│   └── main.py                      # CLI entry point
│
├── tests/
│   ├── test_integration.py          # Integration tests
│   ├── test_scenarios.py            # Test scenario data
│   └── [unit tests]
│
├── sample-repos/                    # Mock repositories for testing
│   ├── backend-api/                 # Python/FastAPI service
│   ├── frontend-app/                # React/TypeScript app
│   └── mobile-app/                  # React Native app
│
├── data/
│   └── mock_dependencies.json       # Dependency graph
│
└── [documentation files]
```

---

## 🎓 How It Works

### 1. Pull Request Analysis

When you provide a PR URL, the **ChangeAnalyzer** agent:
- Fetches PR metadata and file diffs using GitHub API
- Sends code changes to GPT-4 for semantic analysis
- Identifies changed components (APIs, schemas, functions, configs)
- Detects breaking changes vs safe changes
- Falls back to heuristics if LLM fails

### 2. Dependency Discovery

The **DependencyMapper** agent:
- Performs static analysis (parses package.json, requirements.txt, etc.)
- Queries the dependency graph for reverse dependencies
- Uses GPT-4 to infer implicit dependencies based on changed components
- Merges explicit and implicit dependencies with confidence scores

### 3. Impact Assessment

The **ImpactAssessor** agent:
- Calculates impact score based on:
  - Number of affected repositories
  - Presence of breaking changes
  - Criticality of affected services
  - Type of changes (API, schema, config)
- Determines risk level (LOW/MEDIUM/HIGH/CRITICAL)
- Uses GPT-4 to generate specific, actionable recommendations
- Identifies potential failure modes

### 4. LangGraph Orchestration

LangGraph manages the workflow:
- Sequential execution: ChangeAnalyzer → DependencyMapper → ImpactAssessor
- State management: Each agent updates a shared `AnalysisState`
- Error handling: Graceful degradation if agents fail
- Logging: Progress tracking and debugging

---

## 🧩 Test Scenarios

The project includes 5 realistic test scenarios based on sample repositories:

### Scenario 1: Safe Optional Field ✅
**Change:** Add `last_login_at: Optional[datetime]` to User model  
**Risk:** LOW - Optional fields don't break existing clients

### Scenario 2: Breaking Required Field ⚠️
**Change:** Add `email_verified: bool` to LoginResponse  
**Risk:** HIGH - Requires multi-repo coordination, mobile app updates

### Scenario 3: Internal Refactor ✅
**Change:** Refactor `_hash_password()` internal method  
**Risk:** LOW - Internal changes have no external impact

### Scenario 4: New Endpoint ✅
**Change:** Add `/users/{id}/preferences` endpoints  
**Risk:** LOW - Safe addition, clients can adopt when ready

### Scenario 5: Remove Endpoint ⚠️
**Change:** Delete deprecated `/users/list` endpoint  
**Risk:** HIGH - Breaking change for clients still using it

---

## 📊 Current Status

### POC Progress: 83% Complete (10/12 Steps)

```
[████████████████████████████░░░░] 83%

✅ Step 1:  Project Setup & Structure
✅ Step 2:  Data Models & State
✅ Step 3:  GitHub & LLM Clients
✅ Step 4:  ChangeAnalyzer Agent
✅ Step 5:  DependencyMapper Agent
✅ Step 6:  ImpactAssessor Agent
✅ Step 7:  LangGraph Workflow
✅ Step 8:  CLI Interface
✅ Step 9:  Sample Repositories
✅ Step 10: Integration Testing
🔄 Step 11: Documentation (In Progress)
⏳ Step 12: Demo Preparation
```

### Statistics

- **Lines of Code:** ~3,500+
- **Test Coverage:** 6 integration tests, 15+ unit tests
- **Documentation:** 15+ markdown files (~6,000 lines)
- **Sample Code:** 3 repositories with functional code

---

## 📚 Documentation

### Planning & Design
- [Architecture Design](./02_ARCHITECTURE_DESIGN.md) - High-level architecture with Mermaid diagrams
- [Technical Approach](./03_TECHNICAL_APPROACH.md) - Implementation strategy
- [POC Plan](./04_POC_PLAN.md) - 12-step implementation plan

### User Guides
- [Setup Guide](./SETUP.md) - Installation and configuration
- [Usage Guide](./USAGE_GUIDE.md) - CLI commands and options
- [Testing Guide](./TESTING_GUIDE.md) - Running tests

### Developer Docs
- [Sample Repos Guide](./SAMPLE_REPOS_GUIDE.md) - Understanding sample repositories
- [Integration Tests](./tests/INTEGRATION_TESTS.md) - Integration test documentation
- [Progress Tracker](./PROGRESS.md) - Current development status

---

## 🔮 Future Roadmap

### Phase 2: Extended Analysis (Post-POC)
- [ ] Test Planner Agent - Generate integration test plans
- [ ] CI/CD Gating Agent - Automated deployment criteria
- [ ] Vector Database - Semantic code search
- [ ] Graph Database - Complex dependency modeling

### Phase 3: Production Readiness
- [ ] GitHub Webhooks - Automatic PR analysis
- [ ] Slack/Teams Integration - Team notifications
- [ ] Dashboard UI - Web interface
- [ ] Historical Tracking - Learn from past incidents

### Phase 4: Advanced Features
- [ ] Multi-LLM Support - Claude, Gemini, local models
- [ ] Cost Optimization - Caching, smart prompting
- [ ] Performance Tuning - Parallel analysis
- [ ] Custom Rules - Organization-specific policies

---

## 🐛 Known Limitations (POC)

- **Mock Dependencies:** Uses JSON file, not real graph database
- **No Historical Data:** Cannot learn from past incidents yet
- **Single PR Analysis:** No batch processing
- **Manual Trigger:** Requires CLI command (no webhooks)
- **Limited Test Coverage:** Core functionality only
- **No UI:** Command-line only

---

## 🤝 Contributing

This is currently a POC/learning project. Feedback and suggestions are welcome!

### Providing Feedback

- Open an issue for bugs or feature requests
- Share your multi-repo pain points
- Suggest improvements to the analysis logic

---

## 📝 License

MIT License - See [LICENSE](LICENSE) file for details

---

## 👤 Author

**Manu Chauhan**

- Building this as a POC for automated multi-repo impact analysis
- Exploring LangGraph and LLM-powered code understanding
- Planning to publish a detailed blog article

---

## 🙏 Acknowledgments

- **LangGraph** - For the excellent agent orchestration framework
- **OpenAI** - For GPT-4 API access
- **GitHub** - For the comprehensive API
- **LangChain** - For LLM integration utilities

---

## 📖 Learn More

### Blog Article (Coming Soon)
I'm writing a detailed blog article covering:
- The multi-repo impact problem
- Why LLMs are perfect for this
- LangGraph agent architecture
- Implementation details
- Lessons learned

### Related Reading
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [GitHub REST API](https://docs.github.com/en/rest)
- [OpenAI API](https://platform.openai.com/docs)

---

**Last Updated:** January 10, 2026  
**Version:** 0.1.0 (POC)  
**Status:** 83% Complete - Integration testing done, documentation in progress

---

<div align="center">

**⭐ Star this repo if you find it interesting!**

[Report Bug](https://github.com/user/multi-repo-impact-analyzer/issues) · [Request Feature](https://github.com/user/multi-repo-impact-analyzer/issues)

</div>
