# 🚀 Quick Start: Debugging Tests

## ✅ **SOLUTION - The "No module named src" error is NOW FIXED!**

I created several files to fix the Python path issue:
- ✅ `pytest.ini` - Auto-sets PYTHONPATH
- ✅ `.vscode/launch.json` - Cursor debug configs
- ✅ `.vscode/settings.json` - Workspace settings
- ✅ `run_tests.sh` - Helper script
- ✅ `setup.py` - Package configuration

---

## 🎯 **3 Ways to Debug (Pick One)**

### **Option 1: Use Cursor's GUI Debugger** 

1. Open `tests/test_change_analyzer.py`
2. Click left of line numbers to add breakpoints (🔴)
3. Press **Ctrl+Shift+D** (Run & Debug panel)
4. Select: **"Python: Debug test_change_analyzer.py"**
5. Press **F5** to start debugging

The breakpoint will pause execution and you can inspect variables!

---

### **Option 2: Run from Terminal (Simplest!)**

```bash
# Quick test (no debugging)
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language -v

# With debugger (drops into Pdb)
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language --pdb -v -s
```

When it pauses at breakpoint:
- Type `l` to see code
- Type `n` to go to next line
- Type `p variable_name` to print variable
- Type `c` to continue
- Type `q` to quit

---

### **Option 3: Add breakpoint() in Code**

Edit any source file and add `breakpoint()`:

```python
# In src/agents/change_analyzer.py
def _detect_language(self, filename: str) -> str:
    """Detect programming language from filename"""
    breakpoint()  # 🐛 Pause execution here!
    extension_map = {...}
```

Then run:
```bash
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language -v -s
```

---

## 📋 **All Test Commands**

```bash
# Test 1: Initialization
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_initialization -v

# Test 2: Main workflow
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_success -v

# Test 3: Language detection
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language -v

# Test 4: File parsing
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_parse_file_changes -v

# Test 5: Feature classification
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_classify_changes_feature -v

# Test 6: Bugfix classification
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_classify_changes_bugfix -v

# Test 7: Breaking changes
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_classify_changes_breaking -v

# Test 8: Fallback detection
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_fallback_component_detection -v

# Test 9: Summary generation
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_generate_summary -v

# Test 10: Error handling
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_analyze_with_error -v

# Test 11: LLM parsing
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_parse_llm_response -v

# Test 12: LLM with extra text
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_parse_llm_response_with_extra_text -v

# Test 13: Invalid JSON
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_parse_llm_response_invalid_json -v

# Test 14: Factory function
./run_tests.sh tests/test_change_analyzer.py::TestCreateChangeAnalyzer::test_create_change_analyzer -v

# Run ALL tests
./run_tests.sh tests/test_change_analyzer.py -v
```

---

## 🐛 **PDB Commands (When Debugger Pauses)**

| Command | What it does |
|---------|-------------|
| `l` | List code around current line |
| `n` | Next line |
| `s` | Step into function |
| `c` | Continue execution |
| `p var` | Print variable |
| `pp var` | Pretty-print variable |
| `ll` | Show entire function |
| `w` | Where am I? (stack trace) |
| `q` | Quit |

---

## 📚 **More Help**

- **CURSOR_DEBUG_GUIDE.md** - Complete Cursor debugging guide
- **DEBUG_GUIDE.md** - General debugging guide  
- **PDB_CHEATSHEET.md** - PDB commands reference

---

## 🎓 **Example: Debug a Test**

```bash
# 1. Run test with debugger
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language --pdb -v -s

# 2. Test runs and pauses at failure (or add breakpoint() in code)

# 3. When you see (Pdb), type:
(Pdb) l                    # See the code
(Pdb) p filename           # Print filename variable
(Pdb) n                    # Go to next line
(Pdb) c                    # Continue

# 4. Test completes!
```

---

## ✨ **You're All Set!**

The import error is fixed. You can now:
- ✅ Debug tests in Cursor's GUI (Ctrl+Shift+D)
- ✅ Debug from terminal with `./run_tests.sh`
- ✅ Add `breakpoint()` anywhere in code
- ✅ Run all 14 tests to understand `change_analyzer.py`

**Start with this command:**
```bash
./run_tests.sh tests/test_change_analyzer.py::TestChangeAnalyzer::test_detect_language -v -s
```

Happy debugging! 🐛✨

