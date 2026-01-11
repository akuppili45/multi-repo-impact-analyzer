# Usage Guide

## Quick Start

### 1. Set Up Environment

```bash
# Navigate to project
cd /home/messx/Projects/multi-repo-impact-analyzer

# Create virtual environment (if not done)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set API keys
export OPENAI_API_KEY="your_openai_key"
export GITHUB_TOKEN="your_github_token"  # Optional but recommended
```

### 2. Check Configuration

```bash
python -m src.main check
```

This will verify:
- ✓ Python version
- ✓ API keys are set
- ✓ Required packages installed

### 3. Analyze a Pull Request

```bash
python -m src.main analyze --pr-url https://github.com/owner/repo/pull/123
```

## CLI Commands

### `analyze` - Analyze a PR

**Basic usage:**
```bash
python -m src.main analyze --pr-url <GitHub PR URL>
```

**All options:**
```bash
python -m src.main analyze \
  --pr-url https://github.com/owner/repo/pull/123 \
  --output output/ \
  --format both \
  --verbose \
  --github-token <token> \
  --openai-key <key>
```

**Options:**
- `--pr-url` (required): GitHub PR URL
- `--output`, `-o`: Output directory (default: `output/`)
- `--format`, `-f`: Output format - `console`, `json`, or `both` (default: `both`)
- `--verbose`, `-v`: Enable detailed logging
- `--github-token`: GitHub API token (or set `GITHUB_TOKEN` env var)
- `--openai-key`: OpenAI API key (or set `OPENAI_API_KEY` env var)

**Examples:**
```bash
# Basic analysis with console output and JSON report
python -m src.main analyze --pr-url https://github.com/owner/repo/pull/123

# Console output only
python -m src.main analyze --pr-url <url> --format console

# JSON only (for automation)
python -m src.main analyze --pr-url <url> --format json

# Verbose mode (see all logs)
python -m src.main analyze --pr-url <url> --verbose

# Custom output directory
python -m src.main analyze --pr-url <url> --output /tmp/reports/
```

### `check` - Check Environment

```bash
python -m src.main check
```

Verifies your setup is correct.

### `version` - Show Version

```bash
python -m src.main version
```

Shows version information.

## Output Formats

### Console Output

Beautiful, colored terminal output with tables:

```
📊 IMPACT ANALYSIS REPORT
━━━━━━━━━━━━━━━━━━━━━━━━
🔴 Risk Level: HIGH
Impact Score: 7.5/10

┌─ PR Information ─┐
│ Repository: owner/repo
│ PR Number: #123
│ Title: Add authentication
└───────────────────┘

┌─ Changed Components ─┐
│ API: POST /auth/login (Breaking: Yes)
└───────────────────────┘

┌─ Affected Repositories ─┐
│ frontend-app (runtime, 100%)
│ mobile-app (runtime, 100%)
└──────────────────────────┘

💡 Recommendations:
  1. Enable feature flag
  2. Notify affected teams
  3. Deploy during low-traffic window
```

### JSON Output

Machine-readable JSON file saved to `output/` directory:

```json
{
  "pr_url": "https://github.com/owner/repo/pull/123",
  "pr_title": "Add authentication",
  "pr_number": 123,
  "repo_name": "owner/repo",
  "analyzed_at": "2026-01-10T12:34:56",
  "change_info": {
    "changed_components": [...],
    "has_breaking_changes": true
  },
  "dependency_info": {
    "reverse_dependencies": [...],
    "total_affected_repos": 2
  },
  "impact_assessment": {
    "impact_score": 7.5,
    "risk_level": "high",
    "recommendations": [...]
  }
}
```

## Example Workflows

### Scenario 1: Quick Manual Check

```bash
# Analyze a PR you're reviewing
python -m src.main analyze --pr-url <PR-URL>

# Review the console output
# Check the JSON report in output/ directory
```

### Scenario 2: CI/CD Integration

```bash
# Run in CI/CD pipeline (JSON only for parsing)
python -m src.main analyze \
  --pr-url $PR_URL \
  --format json \
  --output /tmp/reports/

# Parse the JSON and make decisions
# (e.g., block deployment if risk > 8.0)
```

### Scenario 3: Batch Analysis

```bash
# Analyze multiple PRs
for pr in pr1 pr2 pr3; do
  python -m src.main analyze --pr-url $pr --format json
done

# Aggregate results from output/
```

## Troubleshooting

### "OPENAI_API_KEY not set"

```bash
export OPENAI_API_KEY="sk-..."
```

Or pass directly:
```bash
python -m src.main analyze --pr-url <url> --openai-key "sk-..."
```

### "GitHub API rate limit"

Set a GitHub token:
```bash
export GITHUB_TOKEN="ghp_..."
```

This increases rate limits from 60 to 5000 requests/hour.

### "Module not found"

Install dependencies:
```bash
pip install -r requirements.txt
```

### Analysis takes too long

- **First run**: May take 30-60 seconds (fetching data, calling GPT-4)
- **Normal**: Usually 20-40 seconds
- **Timeout**: If > 2 minutes, check API connectivity

### Mock Test (No API Keys)

Test without real APIs:
```bash
python test_workflow.py --mock
```

## Advanced Usage

### Custom Dependency Graph

```python
from src.workflows.analysis_workflow import create_workflow_from_clients

workflow = create_workflow_from_clients(
    github_token="token",
    openai_key="key",
    dependency_graph_path="/path/to/custom_graph.json"
)

state = workflow.run("https://github.com/...")
```

### Programmatic Access

```python
from src.workflows.analysis_workflow import analyze_pr

# Simple
state = analyze_pr("https://github.com/owner/repo/pull/123")

# Access results
print(f"Risk: {state.impact_assessment.risk_level}")
print(f"Score: {state.impact_assessment.impact_score}")
print(f"Affected: {state.dependency_info.total_affected_repos}")

# Get report
report = state.to_report()
print(report.to_console_output())
```

## Tips

1. **Use GitHub Token**: Avoids rate limits
2. **Check with `--mock` first**: Test without API calls
3. **Save JSON reports**: Good for audit trail
4. **Verbose mode**: Helpful for debugging
5. **Batch processing**: Use `--format json` for automation

---

**Need help?** Check the [README](./README_POC.md) or run:
```bash
python -m src.main --help
```

