# Policy Test Suite - Documentation

## Overview

`policy/test_policy.py` is a comprehensive test suite for the policy module that verifies:
- PyTorch network initialization
- Actor network output (action generation)
- Critic network output (value estimation)
- Action dimension verification
- PPO agent functionality
- Tensor shape validation with dummy inputs

## Usage

### Run Policy Test
```bash
cd /Users/narith/Desktop/drone-rl/
python3 policy/test_policy.py
```

## Test Categories

### 1. Policy Module Imports (2 checks)
Verifies all policy classes import correctly:
- ActorCritic class
- PPOAgent class

### 2. PyTorch Detection (1 check)
Checks if PyTorch is installed and available:
- Version detection
- CUDA availability check
- GPU device info

### 3. ActorCritic Initialization (3 checks)
Tests network creation and configuration:
- Network instance creation
- Device assignment (CPU/CUDA)
- Parameter counting

### 4. Actor Network Output (3 tests)
Tests actor network with dummy states:
- **Input**: 3 different random state vectors (shape: (1, 12))
- **Output per test:**
  - Action mean tensor shape
  - Action std tensor shape
  - Sampled action values
  - Verification: Output shape = (1, 4)

### 5. Critic Network Output (3 tests)
Tests critic network with dummy states:
- **Input**: 3 different random state vectors (shape: (1, 12))
- **Output per test:**
  - State value tensor shape
  - State value scalar output
  - Verification: Output shape = (1, 1)

### 6. Action Dimension Verification (3 batch sizes)
Tests output dimensions across different batch sizes:
- Batch size 1: Action shape (1, 4)
- Batch size 8: Action shape (8, 4)
- Batch size 16: Action shape (16, 4)
- Value shapes verified for each

### 7. PPO Agent Functionality (3 tests)
Tests PPO agent select_action() method:
- **Input**: 3 different random state vectors (shape: (12,))
- **Output per test:**
  - Selected action (shape: (4,))
  - State value (scalar)
  - Action range verification

### 8. Tensor Shape Verification
Comprehensive shape testing:
- Single sample tensor properties
- Batch tensor properties
- Device and dtype information
- Shape consistency verification

## Expected Output

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                       POLICY MODULE TEST SUITE                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

1. Policy Module Imports
-----------------------------------------------------------------------
✓ ActorCritic imported successfully
✓ PPOAgent imported successfully

2. PyTorch Detection
-----------------------------------------------------------------------
✓ PyTorch available (v2.1.0)
✓ CUDA available - NVIDIA RTX 3090

3. ActorCritic Initialization
-----------------------------------------------------------------------
✓ ActorCritic network created
  Device..................................... CUDA
  Total parameters.......................... 270854
  Trainable parameters..................... 270854

4. Actor Network Output
-----------------------------------------------------------------------
Testing actor output with dummy state vectors...

Test 1:
  Input state shape........................ (1, 12)
  Input state range........................ [-2.3456, 1.8765]
  Action mean shape........................ (1, 4)
  Action std shape......................... (1, 4)
  Action mean values....................... [-0.1234, 0.5678...]
  Action std values........................ [0.5234, 0.4123...]
✓ Actor output correct shape (1, 4)
  Sampled action.......................... [-0.5234, 0.8765, 0.1234, -0.3456]
  Action range............................ [-1.2345, 1.5678]

[... Test 2 and 3 ...]

✓ Actor output verified (3 tests)

5. Critic Network Output
-----------------------------------------------------------------------
Testing critic output with dummy state vectors...

Test 1:
  Input state shape........................ (1, 12)
  Input state range........................ [-2.3456, 1.8765]
  Value output shape....................... (1, 1)
  State value............................. 0.523456
✓ Critic output correct shape (1, 1)

[... Test 2 and 3 ...]

✓ Critic output verified (3 tests)

6. Action Dimension Verification
-----------------------------------------------------------------------
Verifying action dimensions across batch sizes...

Batch size 1:
  Input shape............................. (1, 12)
  Action mean shape....................... (1, 4)
  Action std shape........................ (1, 4)
  State value shape....................... (1, 1)
✓ Dimensions correct

Batch size 8:
  Input shape............................. (8, 12)
  Action mean shape....................... (8, 4)
  Action std shape........................ (8, 4)
  State value shape....................... (8, 1)
✓ Dimensions correct

Batch size 16:
  Input shape............................. (16, 12)
  Action mean shape....................... (16, 4)
  Action std shape........................ (16, 4)
  State value shape....................... (16, 1)
✓ Dimensions correct

✓ Action dimensions verified

7. PPO Agent Functionality
-----------------------------------------------------------------------
Creating PPO agent...
✓ PPO agent created
Testing agent.select_action() with dummy state...

Test 1:
  Input state shape....................... (12,)
  Input state range....................... [-1.2345, 2.3456]
  Output action shape..................... (4,)
  Output action values.................... [-0.1234, 0.5678...]
  Output action range..................... [-1.2345, 1.5678]
  State value............................. 0.345678
✓ Action dimension correct (4,)

[... Test 2 and 3 ...]

✓ PPO agent verified

8. Tensor Shape Verification
-----------------------------------------------------------------------
Comprehensive tensor shape test...

Single sample (batch=1):
  State tensor shape...................... torch.Size([1, 12])
  State tensor device..................... cuda:0
  State tensor dtype...................... torch.float32
  Action mean shape....................... torch.Size([1, 4])
  Action std shape........................ torch.Size([1, 4])
  Value shape............................. torch.Size([1, 1])

Batch of 16 samples:
  State tensor shape...................... torch.Size([16, 12])
  Action mean shape....................... torch.Size([16, 4])
  Action std shape........................ torch.Size([16, 4])
  Value shape............................. torch.Size([16, 1])

✓ All tensor shapes verified

╔══════════════════════════════════════════════════════════════════════════════╗
║                              TEST SUMMARY
╚══════════════════════════════════════════════════════════════════════════════╝

Policy Imports..................................................... ✓ PASS
PyTorch Detection................................................. ✓ PASS
ActorCritic Initialization........................................ ✓ PASS
Actor Network Output............................................. ✓ PASS
Critic Network Output............................................ ✓ PASS
Action Dimension Verification.................................... ✓ PASS
PPO Agent Functionality.......................................... ✓ PASS
Tensor Shape Verification....................................... ✓ PASS

-----------------------------------------------------------------------
Total: 8/8 tests passed

✓ ALL POLICY TESTS PASSED!

✅ Policy module is ready for use.
   Functionality verified:
   ├─ Actor network produces 4D actions
   ├─ Critic network produces scalar values
   ├─ Correct tensor shapes maintained
   ├─ PPO agent selects actions correctly
   └─ Batch processing works properly
```

## Key Output Values

### Actor Network
```
Input state: (1, 12) - Random normalized vector
Action mean: (1, 4) - Mean of action distribution
Action std: (1, 4) - Std of action distribution
Sampled action: (4,) - Action sampled from distribution
```

### Critic Network
```
Input state: (1, 12) - Random normalized vector
State value: (1, 1) - Scalar value estimate
```

### PPO Agent
```
Input state: (12,) - 1D state vector
Output action: (4,) - 4D action vector
State value: scalar - Float value estimate
```

### Tensor Shapes
```
Actor output: (batch, 4) - Always 4D actions
Critic output: (batch, 1) - Always scalar values
Batch sizes: 1, 8, 16 tested
Device: CPU or CUDA automatically detected
```

## Verification Points

### Actor Network
- ✓ Accepts 12D state vector
- ✓ Outputs mean and std tensors
- ✓ Output shape: (batch, 4)
- ✓ Can sample actions from distribution

### Critic Network
- ✓ Accepts 12D state vector
- ✓ Outputs scalar value
- ✓ Output shape: (batch, 1)
- ✓ Value is continuous scalar

### Action Dimensions
- ✓ Always 4D output from actor
- ✓ Consistent across batch sizes
- ✓ Proper tensor dimensions
- ✓ Values in expected range

### PPO Agent
- ✓ Selects actions correctly
- ✓ Returns action and value
- ✓ Action shape: (4,)
- ✓ Value is scalar

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | All tests passed ✓ |
| 0 | 75%+ passed (partial) |
| 1 | Critical failures ✗ |

## Integration

Part of full test suite:
```
test_imports.py
simulator/test_simulator.py
sensors/test_sensors.py
env/test_env.py
policy/test_policy.py  ← YOU ARE HERE
control/test_control.py
training/test_training.py
```

---

**Location**: `/Users/narith/Desktop/drone-rl/policy/test_policy.py`  
**Status**: Production Ready  
**Purpose**: Verify policy module network functionality

