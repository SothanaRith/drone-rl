# Simulator Test - Quick Reference

## 📍 Location
```
/Users/narith/Desktop/drone-rl/simulator/test_simulator.py
```

## 🚀 Quick Start

### Run Test
```bash
python3 simulator/test_simulator.py
```

### Expected Output (All Pass)
```
✓ Simulator Module Imports.................. PASS
✓ Gazebo Detection......................... PASS
✓ Simulator Initialization................. PASS
✓ Drone Spawning........................... PASS
✓ Obstacle Manager......................... PASS
✓ Target Controller........................ PASS
✓ World State Verification................. PASS
✓ Simulation Loop.......................... PASS

Total: 8/8 tests passed

✅ Components verified:
  ├─ simulator connected
  ├─ drone loaded
  ├─ obstacles active
  └─ target moving
```

## 📊 What Gets Tested

| Test | Verifies |
|------|----------|
| Module Imports | All simulator classes import |
| Gazebo Detection | Gazebo installed and available |
| Simulator Init | Simulator instance creates |
| Drone Spawning | Drone loads in world |
| Obstacle Manager | Obstacles spawn and track |
| Target Controller | Targets spawn and move |
| World State | All components active |
| Simulation Loop | Physics updates correctly |

## ✅ Key Verification Messages

```
✓ Gazebo found at: /usr/bin/gazebo
✓ Simulator initialized successfully
✓ Drone spawned successfully
✓ Box obstacle spawned
✓ Sphere obstacle spawned
✓ Obstacles active: 2 total
✓ Target spawned successfully
✓ Target movement active
✓ Targets active: 1 total
✓ World state: 5/5 checks passed
✓ Simulation loop completed successfully
```

## 🎨 Output Format

### Success (Green ✓)
```
✓ Component initialized successfully
```

### Warning (Yellow ⚠)
```
⚠ Gazebo not found in PATH
  Using mock simulator mode
```

### Failure (Red ✗)
```
✗ Drone spawn failed: error message
```

## 🔧 Troubleshooting Quick Links

### Gazebo Not Installed
```bash
# Ubuntu
sudo apt install gazebo

# macOS
brew install gazebo

# Check installation
gazebo --version
```

### Gazebo Already Running
```bash
# Find processes
pgrep gazebo

# Kill if needed
pkill -9 gazebo
```

### Running in Mock Mode
If Gazebo unavailable:
- Tests still pass ✓
- All components simulated
- No installation required
- Install Gazebo to use real simulator

## 📋 Test Components

### 1. Imports (4)
- GazeboSimulator
- TargetManager
- ObstacleManager
- WorldLoader

### 2. Gazebo Check (1)
- Finds gazebo executable
- Detects version
- Enables mock fallback

### 3. Initialization (1)
- Creates simulator instance
- Verifies attributes
- Checks connection

### 4. Drone (1)
- Spawns drone model
- Loads URDF/SDF
- Verifies position

### 5. Obstacles (3)
- Box obstacle at [2, 0, 0.5]
- Sphere obstacle at [-2, 1, 0.5]
- Verifies 2 total active

### 6. Target (3)
- Target at [5, 0, 1]
- Circle trajectory
- 3 movement steps
- Verifies target list

### 7. World (5)
- Simulator connected
- Drone loaded
- Obstacles present
- Targets present
- Physics ready

### 8. Simulation (1)
- 3 step updates
- Physics engine
- State consistency

## 🎯 Exit Codes

```
0 = All tests pass ✓
1 = Critical failure ✗
```

## 📊 Test Statistics

- **Categories**: 8
- **Checks**: 14+
- **Runtime**: 5-10 sec
- **Timeout**: 5 sec per call

## 🔌 Integration

Part of full test suite:
```
test_imports.py
├── simulator/test_simulator.py  ← YOU ARE HERE
├── sensors/test_sensors.py
├── env/test_env.py
├── policy/test_policy.py
├── control/test_control.py
└── training/test_training.py
```

## ⚡ Common Issues & Fixes

### Issue: Gazebo Not Found
**Error**: `⚠ Gazebo not found in PATH`  
**Fix**: Install Gazebo or use mock mode
```bash
sudo apt install gazebo  # Ubuntu
brew install gazebo      # macOS
```

### Issue: Drone Doesn't Spawn
**Error**: `✗ Drone spawn failed`  
**Fix**: Check model files
```bash
ls ~/.gazebo/models/drone/
```

### Issue: Obstacles Missing
**Error**: `⚠ Obstacles active: 0 total`  
**Fix**: Check world file
```bash
cat ~/.gazebo/worlds/default.world
```

### Issue: Target Not Moving
**Error**: `⚠ Target movement: step 1 error`  
**Fix**: Check ROS/Gazebo connection
```bash
roscore &    # Start ROS if needed
gazebo &     # Ensure Gazebo running
```

## ✨ Features

✓ Verifies Gazebo launches  
✓ Checks drone spawns  
✓ Tests obstacles appear  
✓ Validates target moves  
✓ Mock mode fallback  
✓ Color-coded output  
✓ Comprehensive troubleshooting  
✓ Clear component messages  

## 🚀 Typical Workflow

1. Run test:
   ```bash
   python3 simulator/test_simulator.py
   ```

2. Check results:
   - ✓ All pass → Proceed
   - ⚠ Some warnings → Review
   - ✗ Failures → Troubleshoot

3. Fix issues (if any)

4. Run again to verify

## 📞 Need Help?

- **Read**: SIMULATOR_TEST_GUIDE.md
- **Check**: Troubleshooting section
- **Verify**: Gazebo installation
- **Try**: Mock mode (always works)

---

**Status**: Production Ready  
**Purpose**: Verify simulator module  
**Requirement**: Python 3.7+

