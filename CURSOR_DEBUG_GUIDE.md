# 🐛 Cursor Debugging Guide - Fix "No module named src"

This guide explains how to debug tests in Cursor when you get `ModuleNotFoundError: No module named 'src'`.

---

## 🔥 The Problem

When using Cursor's built-in debugger on test files, Python can't find the `src` module because the project root isn't in `PYTHONPATH`.

---

## ✅ **SOLUTION 1: Use Cursor's Debug Configuration (RECOMMENDED)**

I've created `.vscode/launch.json` with pre-configured debug setups.

### Steps:

1. **Open the test file** you want to debug (`tests/test_change_analyzer.py`)

2. **Add breakpoints** by clicking to the left of line numbers (red dot appears)

3. **Open Run and Debug panel**:
   - Press `Ctrl+Shift+D` (or `Cmd+Shift+D` on Mac)
   - Or click the Debug icon in the sidebar

4. **Select a debug configuration** from the dropdown:
   - **"Python: Debug test_change_analyzer.py"** - Debug all tests in the file
   - **"Python: Current Test File"** - Debug the currently open test file
   - **"Python: Debug Single Test"** - Debug test_analyze_success specifically

5. **Press F5** or click the green play button

6. **Debug!** The debugger will pause at your breakpoints

### 🎯 Example:
```python
# In tests/test_change_analyzer.py
def test_detect_language(self, analyzer):
    """Test language detection from filename"""
    # Click here to add breakpoint ← 🔴
    assert analyzer._detect_language("test.py") == "python"
    assert analyzer._detect_language("test.js") == "javascript"
```

---

## ✅ **SOLUTION 2: Run Tests from Terminal (Works 100%)**

Use the terminal with proper environment:

### Run all tests:
```bash
cd /home/messx/Projects/multi-repo-impact-analyzer
source venv/bin/activate
export PYTHONPATH=/home/messx/Projects/multi-repo-impact-analyzer
pytest tests/test_change_analyzer.py -v
```

### Run single test:
```bash
source venv/bin/activate
export PYTHONPATH=/home/messx/Projects/multi-repo-impact-analyzer
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language -v
```

### Run with debugger (--pdb):
```bash
source venv/bin/activate
export PYTHONPATH=/home/messx/Projects/multi-repo-impact-analyzer
pytest tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language --pdb -v -s
```

---

## ✅ **SOLUTION 3: Use the Helper Script**

I created `run_tests.sh` that handles all the environment setup:

```bash
# Run all tests
./run_tests.sh tests/test_change_analyzer.py -v

# Run single test
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language -v

# Run with debugger
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language --pdb -v -s
```

---

## ✅ **SOLUTION 4: Use pytest.ini (Already Configured!)**

I created `pytest.ini` which automatically sets `PYTHONPATH`. This means you can run:

```bash
source venv/bin/activate
pytest tests/test_change_analyzer.py -v
```

And it should just work!

---

## 🎮 **How to Use Cursor's Debugger**

### Method 1: Breakpoints in GUI

1. Open `tests/test_change_analyzer.py`
2. Click left of line number to add breakpoint (red dot)
3. Press `F5` or go to Run & Debug → Select config → Start

### Method 2: Add `breakpoint()` in Code

Add `breakpoint()` anywhere in the code:

```python
# In src/agents/change_analyzer.py
def _detect_language(self, filename: str) -> str:
    """Detect programming language from filename"""
    breakpoint()  # 🐛 Pause here!
    extension_map = {...}
```

Then run the test normally - it will pause at the breakpoint!

---

## 🔧 **Files I Created to Fix This**

1. **`pytest.ini`** - Sets `PYTHONPATH` automatically
2. **`.vscode/launch.json`** - Debug configurations for Cursor
3. **`.vscode/settings.json`** - Workspace Python settings
4. **`setup.py`** - Makes project installable as package
5. **`run_tests.sh`** - Helper script for running tests

---

## 🎯 **Quick Test Commands**

### Test 1: Simple language detection
```bash
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language -v -s
```

### Test 2: Main analyze workflow
```bash
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success -v -s
```

### Test 3: With debugger
```bash
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language --pdb -v -s
```

---

## 🐛 **Using the Debugger**

### When debugger pauses (Pdb), try these:

| Command | What it does |
|---------|-------------|
| `l` | Show code |
| `n` | Next line |
| `s` | Step into function |
| `c` | Continue |
| `p variable` | Print variable value |
| `pp variable` | Pretty-print variable |
| `ll` | Show entire function |
| `q` | Quit debugger |

### Example session:
```
(Pdb) l                     # Show code
(Pdb) p filename            # Print filename
'test.py'
(Pdb) p self.agent_name     # Print agent name
'change_analyzer'
(Pdb) n                     # Next line
(Pdb) c                     # Continue to end
```

---

## 🚨 **Troubleshooting**

### Issue: "No module named src"
**Solution**: Use one of the methods above. The issue is PYTHONPATH.

### Issue: Tests run but breakpoints not hit in Cursor
**Solution**: 
1. Make sure you selected the right debug configuration
2. Try adding `breakpoint()` in code instead
3. Check that `.vscode/launch.json` exists

### Issue: "debugpy" not found
**Solution**:
```bash
source venv/bin/activate
pip install debugpy
```

---

## ✨ **Recommended Workflow**

1. **Add breakpoint()** in the code where you want to pause
2. **Run from terminal**:
   ```bash
   ./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language -v -s
   ```
3. **Use Pdb commands** to inspect variables
4. **Remove breakpoint()** when done

**OR** use Cursor's GUI debugger with the launch configurations!

---

## 📚 **Additional Resources**

- **DEBUG_GUIDE.md** - Comprehensive debugging guide
- **PDB_CHEATSHEET.md** - Quick PDB command reference
- **debug_test_example.py** - Example with breakpoints

---

## 🎓 **Summary**

**To debug tests in Cursor:**

1. **Option A (GUI)**: Use Run & Debug panel (Ctrl+Shift+D) with the pre-configured setups
2. **Option B (Terminal)**: Run `./run_tests.sh tests/test_change_analyzer.py --pdb -v -s`
3. **Option C (Code)**: Add `breakpoint()` in code and run test normally

All methods now work because I fixed the PYTHONPATH issue! 🎉

---

**Happy debugging! 🐛✨**

