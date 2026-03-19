# Foundation Test - Quick Reference

## 📍 Location
```
/Users/narith/Desktop/drone-rl/test_imports.py
```

## 🚀 Quick Start

### Run Test
```bash
cd /Users/narith/Desktop/drone-rl/
python3 test_imports.py
```

### Expected Output
```
PROJECT FOUNDATION TEST SUITE
===============================================================================
                         PROJECT FOUNDATION TEST SUITE
===============================================================================

1. System Dependencies
-----------------------------------------------------------------------
✓ Python sys module
✓ Python pathlib module
✓ Python logging module
✓ Python json module
✓ Python subprocess module

[... more tests ...]

TEST SUMMARY
✓ ALL TESTS PASSED!
📋 Project foundation is ready for development.
```

## 📊 What Gets Tested

| Test | Purpose | Pass Condition |
|------|---------|---|
| System Dependencies | Core Python modules | All imports work |
| Required Packages | NumPy, PyTorch, Gymnasium | All installed |
| Optional Packages | MAVSDK, Matplotlib | Graceful fallback |
| Directory Structure | 8 folders + __init__.py | All exist |
| Module Imports | All project modules | No errors |
| Configuration | config/default_config.py | Loads successfully |
| Logger Setup | utils/logger.py | Functions work |
| Metrics Tracker | MetricsTracker class | Methods functional |
| Main.py Execution | main.py subprocess | Runs without errors |
| File Structure | Required files | All exist |
| Requirements File | requirements.txt | Valid format |

## ✅ Interpretation

### All Green (11/11 PASS)
```
✓ Foundation ready
✓ Can proceed immediately
```

### 80%+ Green (9+/11 PASS)
```
⚠ Some optional features missing
✓ Can still proceed
  → Install missing: pip install -r requirements.txt
```

### Less than 80% Green
```
✗ Critical issues
✗ Cannot proceed
  → Fix errors shown in output
  → Run test again
```

## 🔍 Test Details

### 1. System Dependencies (5 tests)
```
Python built-in modules: sys, pathlib, logging, json, subprocess
```

### 2. Required Packages (3 tests)
```
- numpy (numerical computing)
- torch (deep learning)
- gymnasium (RL environments)
```

### 3. Optional Packages (2 tests)
```
- mavsdk (drone communication) - can be installed later
- matplotlib (visualization) - can be installed later
```

### 4. Project Directories (8 tests)
```
simulator/     sensors/      env/          policy/
control/       training/     config/       utils/
```

### 5. Module Imports (8 tests)
```
from config import ...
from utils import ...
from simulator import ...
from sensors import ...
from env import ...
from policy import ...
from control import ...
from training import ...
```

### 6. Configuration
```
from config.default_config import get_config
config = get_config()  # Should load successfully
```

### 7. Logger
```
from utils.logger import setup_logger
logger = setup_logger("test")  # Should initialize
```

### 8. Metrics
```
from utils.logger import MetricsTracker
tracker = MetricsTracker()  # Should work
```

### 9. Main.py
```
Runs: python3 main.py
Checks for:
  - "Autonomous Drone Reinforcement Learning System"
  - "System initialized successfully"
```

### 10. File Structure
```
main.py
requirements.txt
config/default_config.py
utils/logger.py
```

### 11. Requirements File
```
Format: requirements.txt with dependencies
Shows: Total lines, valid dependencies, examples
```

## 🎨 Color Codes

```
✓ GREEN   = Success / Pass
✗ RED     = Failure / Error
⚠ YELLOW  = Warning / Optional missing
```

## 🔧 Common Issues & Fixes

### "Module not found"
```bash
# Fix: Ensure __init__.py exists in module folder
touch simulator/__init__.py
touch sensors/__init__.py
# ... etc for all folders
```

### "Package not found"
```bash
# Fix: Install dependencies
pip install -r requirements.txt
```

### "main.py execution failed"
```bash
# Check: Direct execution
python3 main.py

# Debug: Check logs
cat logs/training.log
```

### "Configuration error"
```bash
# Verify: config/default_config.py exists
# Check: get_config() function returns dict
```

## 📋 Exit Codes

| Code | Meaning |
|------|---------|
| 0 | All tests passed ✓ |
| 1 | Tests failed ✗ |

## 🚀 Usage Workflow

1. **Run Test**
   ```bash
   python3 test_imports.py
   ```

2. **Check Results**
   - If ✓ PASS: Proceed to development
   - If ✗ FAIL: Fix issues, run again

3. **Fix Issues** (if needed)
   ```bash
   pip install -r requirements.txt
   # ... or fix directory structure
   python3 test_imports.py  # Run again
   ```

4. **Proceed**
   ```bash
   # Once all tests pass:
   python3 main.py
   ```

## 📊 Test Statistics

- **Total Tests**: 11 categories
- **Total Assertions**: 40+ individual checks
- **Typical Runtime**: < 5 seconds
- **Timeout Protection**: 10 seconds for main.py
- **Error Recovery**: All tests handle exceptions

## ✨ Features

✓ Color-coded output (easy to read)  
✓ Clear pass/fail indicators  
✓ Detailed error messages  
✓ Version detection  
✓ Dependency listing  
✓ File size reporting  
✓ Exception handling  
✓ Summary statistics  

## 🎯 Foundation Checklist

- [ ] Run: `python3 test_imports.py`
- [ ] All tests show ✓
- [ ] Exit code: 0
- [ ] No error messages
- [ ] Ready to proceed

## 📚 Related Files

- **main.py** - Entry point to verify
- **requirements.txt** - Tested and parsed
- **config/default_config.py** - Configuration tested
- **utils/logger.py** - Logging tested

## 🔗 Next Steps

Once foundation test passes:

1. Implement simulator module
2. Implement sensors module
3. Implement environment module
4. Implement policy module
5. Implement control module
6. Implement training module

---

**Run Test**: `python3 test_imports.py`  
**Status**: Foundation Test Ready  
**Purpose**: Verify project foundation before development

