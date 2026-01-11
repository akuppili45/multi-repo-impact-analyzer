# 🐛 PDB Debugger Cheatsheet

## Quick Start
```python
# Add this line where you want to pause:
breakpoint()

# Or use the old way:
import pdb; pdb.set_trace()
```

---

## 🎯 Most Important Commands (You'll use these 90% of the time)

| Command | What it does | Example |
|---------|-------------|---------|
| `n` | **Next** - Execute current line, move to next | `n` |
| `s` | **Step** - Step INTO function calls | `s` |
| `c` | **Continue** - Run until next breakpoint | `c` |
| `p var` | **Print** - Show value of variable | `p state.pr_url` |
| `l` | **List** - Show code around current line | `l` |
| `q` | **Quit** - Exit debugger | `q` |

---

## 📋 Navigation Commands

| Command | Full Name | What it does |
|---------|-----------|-------------|
| `n` | next | Execute current line, go to next |
| `s` | step | Step into function call |
| `c` | continue | Continue until next breakpoint |
| `r` | return | Continue until current function returns |
| `unt 50` | until | Continue until line 50 |
| `j 50` | jump | Jump to line 50 (dangerous!) |

---

## 🔍 Inspection Commands

| Command | What it does | Example |
|---------|-------------|---------|
| `p variable` | Print variable | `p pr_metadata` |
| `pp variable` | Pretty-print variable | `pp state.__dict__` |
| `type(var)` | Show type | `p type(state)` |
| `dir(obj)` | List object attributes | `p dir(analyzer)` |
| `vars(obj)` | Show object's __dict__ | `p vars(state)` |

---

## 📖 Code Display Commands

| Command | What it does |
|---------|-------------|
| `l` | List 11 lines around current line |
| `ll` | List entire current function |
| `l 10, 20` | List lines 10-20 |
| `w` | Where am I? (show stack trace) |
| `a` | Show function arguments |

---

## 🔧 Breakpoint Management

| Command | What it does | Example |
|---------|-------------|---------|
| `b` | List all breakpoints | `b` |
| `b 50` | Set breakpoint at line 50 | `b 50` |
| `b function` | Break at function | `b analyze` |
| `b file.py:50` | Break at line in file | `b change_analyzer.py:65` |
| `cl` | Clear all breakpoints | `cl` |
| `cl 1` | Clear breakpoint #1 | `cl 1` |
| `disable 1` | Disable breakpoint #1 | `disable 1` |
| `enable 1` | Enable breakpoint #1 | `enable 1` |

---

## 🎮 Advanced Commands

| Command | What it does | Example |
|---------|-------------|---------|
| `!code` | Execute Python code | `!x = 5` |
| `interact` | Start interactive Python shell | `interact` |
| `run` | Restart program | `run` |
| `h` | Help | `h` |
| `h command` | Help for specific command | `h break` |

---

## 💡 Common Debugging Patterns

### Pattern 1: Inspect All Variables
```
(Pdb) locals()    # See all local variables
(Pdb) globals()   # See all global variables
(Pdb) vars(self)  # See all instance variables
```

### Pattern 2: Check Object Attributes
```
(Pdb) p state
<AnalysisState object at 0x...>

(Pdb) pp vars(state)
{'pr_url': 'https://github.com/...', 
 'pr_number': 123,
 'repo_owner': 'owner',
 ...}

(Pdb) p state.pr_url
'https://github.com/owner/repo/pull/123'
```

### Pattern 3: Test Code On-The-Fly
```
(Pdb) !new_value = process_data(state)
(Pdb) p new_value
{'result': 'success'}
```

### Pattern 4: Conditional Breakpoint
```python
# In your code:
if state.pr_number == 123:
    breakpoint()  # Only break for PR #123
```

### Pattern 5: Navigate Through Loop
```
(Pdb) n              # Next iteration
(Pdb) p i            # Check loop variable
(Pdb) c              # Skip to end of loop
```

---

## 🚀 Real Example Session

```python
# Code with breakpoint:
def analyze(self, state: AnalysisState) -> AnalysisState:
    logger.info(f"Starting analysis for PR: {state.pr_url}")
    breakpoint()  # 🐛 Debugger will pause here
    
    pr_metadata = self.github.get_pr_metadata(state.pr_url)
    return state
```

### Debugging session:
```
> /path/to/change_analyzer.py(63)analyze()
-> pr_metadata = self.github.get_pr_metadata(state.pr_url)

(Pdb) l                          # Show code
 61         logger.info(f"Starting...")
 62         breakpoint()
 63  ->     pr_metadata = self.github.get_pr_metadata(state.pr_url)
 64         return state

(Pdb) p state.pr_url             # Check PR URL
'https://github.com/owner/repo/pull/123'

(Pdb) p self.agent_name          # Check agent name
'change_analyzer'

(Pdb) n                          # Execute current line

(Pdb) pp pr_metadata             # Pretty-print result
{'pr_number': 123,
 'repo_owner': 'owner',
 'pr_title': 'Add authentication',
 ...}

(Pdb) c                          # Continue execution
```

---

## ⚡ Pro Tips

1. **Use `pp` for complex objects** - It's much more readable than `p`
2. **Use `ll` to see the whole function** - Better context than `l`
3. **Use `w` when lost** - Shows you the call stack
4. **Use `!` to test code** - Try things before modifying files
5. **Use `interact` for complex debugging** - Full Python REPL!

---

## 🎯 Common Workflows

### Workflow 1: Find where something breaks
```bash
pytest test_file.py::test_name --pdb
# Automatically drops into debugger at failure point
```

### Workflow 2: Step through function
```bash
# Add breakpoint() before function
(Pdb) s    # Step into function
(Pdb) l    # See code
(Pdb) n    # Next line
(Pdb) n    # Next line
(Pdb) r    # Return from function
```

### Workflow 3: Debug loop iteration
```bash
(Pdb) b 100          # Set breakpoint in loop
(Pdb) c              # Continue to breakpoint
(Pdb) p loop_var     # Check variable
(Pdb) c              # Next iteration
(Pdb) cl 100         # Remove breakpoint when done
(Pdb) c              # Continue
```

---

## 📚 Resources

- Full PDB documentation: https://docs.python.org/3/library/pdb.html
- Type `h` in PDB for built-in help
- Type `h <command>` for help on specific command

---

## 🎓 Remember

- `n` = Next line (don't go into functions)
- `s` = Step into functions
- `c` = Continue running
- `p var` = Print variable
- `l` = List code
- `q` = Quit

**You're ready to debug! 🐛✨**

