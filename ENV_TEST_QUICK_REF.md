# Environment Test - Quick Reference

## 📍 Location
```
/Users/narith/Desktop/drone-rl/env/test_env.py
```

## 🚀 Quick Start

### Run Test
```bash
python3 env/test_env.py
```

### Expected Output (All Pass)
```
✓ Environment Imports..................... PASS
✓ Gymnasium Compatibility............... PASS
✓ Environment Initialization............ PASS
✓ Environment Reset..................... PASS
✓ Environment Step...................... PASS
✓ State Update Verification............ PASS
✓ Reward Variation..................... PASS
✓ Full Episode Execution............... PASS

Total: 8/8 tests passed

✅ Environment verified:
  ├─ reset() works
  ├─ step() updates state
  ├─ Rewards vary
  ├─ Done flag triggers
  └─ Full episodes run
```

## 📊 What Gets Tested

| Test | Purpose | Output |
|------|---------|--------|
| Imports | Load all classes | Success/failure |
| Gymnasium | Check library | Version info |
| Initialization | Create env | Config summary |
| Reset | Initialize episode | Observation shape |
| Step (10x) | Run steps | Obs, reward, done |
| State Update | Verify changes | Diff statistics |
| Reward Variation | Check rewards | Mean, std, min/max |
| Full Episode | Run to done | Steps, total reward |

## 🔍 Live Output Values

### reset() Output
```
Observation shape: (12,)
Data type: float32
Range: [-1.0, 1.0]
Normalized: YES
```

### step() Output (each step)
```
Action: [-0.45, 0.23, ...] shape=(4,)
Observation shape: (12,)
Observation range: [-0.99, 0.88]
Reward: 0.1234
Done: False
Terminated: False
Truncated: False
```

### State Update Output
```
Step 1: State CHANGED
  Max difference: 0.2345
  Mean difference: 0.1234
Step 2: State CHANGED
  Max difference: 0.1876
  Mean difference: 0.0987
```

### Reward Output
```
Step  1: Reward = 0.1234
Step  2: Reward = 0.0987
Step  3: Reward = 0.1567
...

Mean reward: 0.1023
Std reward: 0.0456
Min reward: -0.0123
Max reward: 0.2345
```

### Episode Output
```
Episode steps: 100
Total episode reward: 9.8765
Average reward/step: 0.0988
Termination: Max steps exceeded
```

## 🎨 Output Format

### Success (Green ✓)
```
✓ State updates verified (5 changes)
```

### Failure (Red ✗)
```
✗ Environment step error: Invalid action
```

### Warning (Yellow ⚠)
```
⚠ Observation not in [-1, 1] range
```

### Info (Cyan)
```
  Observation shape.................... (12,)
  Reward............................. 0.1234
```

## 📋 Test Sequence

1. **Import Check** - Load environment classes
2. **Gymnasium Check** - Verify library available
3. **Initialization** - Create environment instance
4. **Reset** - Call env.reset(), check output
5. **Step (10 steps)** - Run steps, display values
6. **State Update** - Verify observation changes
7. **Reward Variation** - Sample 20 rewards, verify variation
8. **Full Episode** - Run until done or max steps

## ✅ Verification Points

### reset()
- [ ] Returns observation
- [ ] Observation shape = (12,)
- [ ] Normalized to [-1, 1]
- [ ] Returns info dict

### step()
- [ ] Accepts 4D action
- [ ] Returns 5 values (obs, reward, term, trunc, info)
- [ ] Observation shape maintained
- [ ] Reward is float
- [ ] Done flags are boolean

### State Updates
- [ ] State changes after step()
- [ ] Differences calculated
- [ ] Not all zeros

### Rewards
- [ ] Vary across steps
- [ ] Have std deviation > 0
- [ ] Min/max different
- [ ] Cumulative tracked

## 🔧 Common Issues

### ImportError
```
✗ DroneEnv import failed
Fix: Check env/__init__.py exports
```

### Shape Mismatch
```
✗ Observation shape error
Fix: Verify observation_dim=12
```

### Reward Constant
```
⚠ Rewards appear constant
Status: OK in mock mode
```

### Done Never Triggers
```
⚠ Episode didn't terminate
Status: Max steps reached first
```

## 📊 Sample Output

### Successful Test Run
```
1. Environment Imports..................... ✓ PASS
2. Gymnasium Compatibility............... ✓ PASS
3. Environment Initialization............ ✓ PASS
4. Environment Reset..................... ✓ PASS
5. Environment Step...................... ✓ PASS
   Total steps: 10
   Cumulative reward: 0.9876
6. State Update Verification............ ✓ PASS
   Steps with changes: 5/5
7. Reward Variation..................... ✓ PASS
   Std: 0.0456
8. Full Episode Execution............... ✓ PASS
   Steps: 100
   Reward: 9.8765

Total: 8/8 tests passed
```

## 📈 Test Cycle Duration

- **Import check**: < 1 second
- **Initialization**: < 1 second
- **Reset**: < 1 second
- **10 steps**: ~1-2 seconds
- **State check**: ~1 second
- **Reward sampling**: ~2 seconds
- **Full episode**: ~3-5 seconds
- **Total**: ~10-15 seconds

## 🚀 Typical Workflow

1. Run test:
   ```bash
   python3 env/test_env.py
   ```

2. Check results:
   - ✓ All pass → Ready
   - ⚠ Some warnings → Review
   - ✗ Failures → Troubleshoot

3. Review output:
   - Check observation shapes
   - Verify rewards change
   - Confirm done flag works

4. Proceed to next test

## ✨ Features

✓ 8 test categories  
✓ 10 steps demonstrated  
✓ 20 reward samples  
✓ Full episode run  
✓ State verification  
✓ Live value output  
✓ Clear error messages  
✓ Comprehensive summary  

## 📞 Need Help?

- **Read**: ENV_TEST_GUIDE.md
- **Check**: Output messages
- **Verify**: Shapes are (12,) and (4,)
- **Review**: Reward variation

---

**Status**: Production Ready  
**Purpose**: Verify environment module  
**Requirement**: Python 3.7+

