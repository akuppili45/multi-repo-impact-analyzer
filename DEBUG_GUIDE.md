# 🐛 Debugging Tests Guide

This guide shows you different ways to debug tests in this project.

---

## Method 1: Add `breakpoint()` in Code (Easiest!)

### Steps:
1. Open the file you want to debug (e.g., `src/agents/change_analyzer.py`)
2. Add `breakpoint()` where you want to pause:

```python
def analyze(self, state: AnalysisState) -> AnalysisState:
    logger.info(f"Starting {self.agent_name} for PR: {state.pr_url}")
    
    breakpoint()  # 🐛 Execution will pause here!
    
    try:
        pr_metadata = self.github.get_pr_metadata(state.pr_url)
```

3. Run the test normally:
```bash
source venv/bin/activate
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success -v
```

4. When it hits the breakpoint, you'll see:
```
> /home/messx/Projects/multi-repo-impact-analyzer/src/agents/change_analyzer.py(66)analyze()
-> try:
(Pdb) 
```

---

## Method 2: Pytest with `--pdb` Flag (Debug on Failure)

Automatically drops into debugger when a test fails:

```bash
source venv/bin/activate
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success --pdb
```

---

## Method 3: Pytest with `--trace` Flag (Debug from Start)

Drops into debugger at the beginning of each test:

```bash
source venv/bin/activate
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success --trace
```

---

## Method 4: Add Breakpoint in Test File

You can also add `breakpoint()` directly in the test:

```python
def test_analyze_success(self, analyzer):
    """Test successful change analysis"""
    state = AnalysisState(pr_url="https://github.com/owner/repo/pull/123")
    
    breakpoint()  # 🐛 Debug here!
    
    result_state = analyzer.analyze(state)
    
    assert result_state.pr_number == 123
```

---

## 📚 Useful PDB Commands

Once you're in the debugger (Pdb), use these commands:

### Navigation:
- `n` (next) - Execute the current line and move to next
- `s` (step) - Step into function calls
- `c` (continue) - Continue execution until next breakpoint
- `r` (return) - Continue until current function returns
- `unt` (until) - Continue until line number greater than current

### Inspection:
- `p variable_name` - Print value of a variable
- `pp variable_name` - Pretty-print value of a variable
- `l` (list) - Show current code context
- `ll` (longlist) - Show entire function source
- `w` (where) - Show stack trace
- `a` (args) - Show function arguments

### Variable Exploration:
- `dir()` - List all variables in current scope
- `locals()` - Show all local variables
- `globals()` - Show all global variables
- `type(variable)` - Show type of variable

### Advanced:
- `!` - Execute Python code (e.g., `!x = 5`)
- `b 100` - Set breakpoint at line 100
- `cl` (clear) - Clear all breakpoints
- `q` (quit) - Exit debugger and stop execution
- `h` (help) - Show help
- `h command` - Show help for specific command

---

## 🎯 Example Debug Session

Let's debug the `analyze` method step by step:

### 1. Add breakpoint to the code:
```python
# In src/agents/change_analyzer.py
def analyze(self, state: AnalysisState) -> AnalysisState:
    logger.info(f"Starting {self.agent_name} for PR: {state.pr_url}")
    breakpoint()  # 🐛 Add this line
    try:
        pr_metadata = self.github.get_pr_metadata(state.pr_url)
```

### 2. Run the test:
```bash
source venv/bin/activate
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success -v -s
```

### 3. When it pauses, try these commands:
```
(Pdb) p state.pr_url
'https://github.com/owner/repo/pull/123'

(Pdb) p self.agent_name
'change_analyzer'

(Pdb) ll
  51     def analyze(self, state: AnalysisState) -> AnalysisState:
  52         """Main entry point for change analysis."""
  53         logger.info(f"Starting {self.agent_name} for PR: {state.pr_url}")
  54         breakpoint()
  55 ->      try:
  56             pr_metadata = self.github.get_pr_metadata(state.pr_url)
  ...

(Pdb) n    # Execute next line
(Pdb) p pr_metadata
{'pr_number': 123, 'repo_owner': 'owner', ...}

(Pdb) s    # Step into _parse_file_changes
(Pdb) c    # Continue to next breakpoint or end
```

---

## 🔥 Pro Tips

### 1. Conditional Breakpoints
```python
if some_condition:
    breakpoint()  # Only break when condition is True
```

### 2. Post-Mortem Debugging
If a test fails, use `--pdb` to inspect the state at failure:
```bash
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success --pdb
```

### 3. Debug Multiple Tests
```bash
pytest tests/test_change_analyzer.py -k "test_classify" --pdb
# Debugs all tests with "test_classify" in name
```

### 4. Verbose Output with Debugging
```bash
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success -v -s --pdb
# -v: verbose
# -s: show print statements
# --pdb: drop into debugger on failure
```

### 5. Use ipdb for Better Experience (Optional)
```bash
pip install ipdb
```

Then use `import ipdb; ipdb.set_trace()` instead of `breakpoint()` for syntax highlighting!

---

## 📝 Quick Reference Commands

Run a test with debugging:
```bash
# Start of the project directory
cd /home/messx/Projects/multi-repo-impact-analyzer

# Activate venv
source venv/bin/activate

# Option 1: Debug with breakpoint() in code
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success -v -s

# Option 2: Debug on failure
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success --pdb

# Option 3: Debug from start
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success --trace

# Option 4: Debug all tests in file
pytest tests/test_change_analyzer.py --pdb -v
```

---

## 🚀 Ready to Debug!

Now you can debug any test! Just:
1. Add `breakpoint()` where you want to pause
2. Run the test
3. Use `n`, `s`, `p`, `l` commands to navigate
4. Type `c` to continue or `q` to quit

Happy debugging! 🐛✨

