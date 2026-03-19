# Control Module - Implementation Guide

## Overview

The control module converts RL policy outputs (normalized actions) into safe MAVSDK flight commands for drone control. It handles velocity denormalization, speed clamping, and emergency safety features.

## Components

### 1. **VelocityCommand** (`flight_controller.py`)
Dataclass representing a velocity command.

**Fields:**
- `vx`: Forward velocity (m/s)
- `vy`: Right velocity (m/s)
- `vz`: Down velocity (m/s)
- `yaw_rate`: Yaw rotation rate (rad/s)

**Usage:**
```python
from control.flight_controller import VelocityCommand

cmd = VelocityCommand(vx=2.0, vy=1.0, vz=-0.5, yaw_rate=0.3)
```

### 2. **FlightController** (`flight_controller.py`)
Main class for converting RL actions to MAVSDK commands.

**Key Methods:**
- `connect()` - Connect to drone via MAVSDK
- `arm()` - Arm drone for flight
- `disarm()` - Disarm drone
- `send_velocity_command()` - Send normalized action as velocity
- `send_velocity_and_yaw()` - Send explicit velocity + yaw
- `emergency_stop()` - Activate emergency stop
- `reset_emergency_stop()` - Reset emergency stop
- `set_limits()` - Update velocity limits
- `get_info()` - Get controller status

**Features:**
- Async MAVSDK integration
- Action denormalization ([-1, 1] → m/s)
- Multi-axis speed clamping
- Total velocity limiting
- Emergency stop with landing
- Command tracking
- Mock mode (works without MAVSDK)

**Usage:**
```python
from control import FlightController
import numpy as np

fc = FlightController(
    max_velocity=5.0,      # m/s
    max_yaw_rate=1.57      # rad/s (~90°/s)
)

# Connect
await fc.connect()

# Arm
await fc.arm()

# Send action from PPO
action = np.array([0.5, 0.0, -0.3, 0.1])  # Normalized [-1, 1]
await fc.send_velocity_command(action)

# Emergency stop
await fc.emergency_stop()
```

---

## Testing the Control Module

### Run All Tests
```bash
python3 test_control.py
```

### Test Output
```
TEST SUMMARY
============================================================
Flight Controller Initialization.......................... ✅ PASSED
Action Conversion.......................................... ✅ PASSED
Speed Clamping.............................................. ✅ PASSED
Command Sending............................................ ✅ PASSED
Emergency Stop............................................. ✅ PASSED
────────────────────────────────────────────────────────
Total: 5/5 tests passed

🎉 ALL TESTS PASSED!
```

---

## Action Conversion Pipeline

### Step 1: Denormalization
```
PPO Output (normalized [-1, 1]):
  [0.5, -0.3, 0.8, 0.2]
           ↓
Map to velocity ranges:
  vx = 0.5 × max_velocity = 0.5 × 5.0 = 2.5 m/s
  vy = -0.3 × max_velocity = -0.3 × 5.0 = -1.5 m/s
  vz = 0.8 × max_velocity = 0.8 × 5.0 = 4.0 m/s
  yaw_rate = 0.2 × max_yaw_rate = 0.2 × 1.57 = 0.31 rad/s
           ↓
VelocityCommand:
  vx=2.5, vy=-1.5, vz=4.0, yaw_rate=0.31
```

### Step 2: Clamping (Safety)
```
Per-axis clamping:
  vx ∈ [-5.0, 5.0]
  vy ∈ [-5.0, 5.0]
  vz ∈ [-5.0, 5.0]
  yaw_rate ∈ [-1.57, 1.57]

Total speed limiting:
  speed = √(vx² + vy² + vz²)
  max_speed = max_velocity × √3 ≈ 8.66 m/s
  
  If speed > max_speed:
    scale = max_speed / speed
    vx *= scale
    vy *= scale
    vz *= scale
```

### Step 3: Command Sending
```
VelocityCommand → MAVSDK VelocityBodyYawrate
  forward_m_s = vx
  right_m_s = vy
  down_m_s = vz
  yaw_rate_deg_s = degrees(yaw_rate)
```

---

## Safety Features

### Speed Clamping
- Per-axis limits: ±5.0 m/s
- Total velocity limit: ~8.66 m/s (diagonal max)
- Proportional scaling maintains direction

### Emergency Stop
- Sets all velocity to zero
- Triggers landing sequence
- Prevents all commands while active
- Must be manually reset

### Limits Management
```python
# Adjust limits
fc.set_limits(max_velocity=3.0, max_yaw_rate=1.0)

# Check status
info = fc.get_info()
print(f"Max velocity: {info['max_velocity']} m/s")
```

---

## Integration with Policy

```python
from env import DroneEnv
from policy import PPOAgent
from control import FlightController
import asyncio
import numpy as np

async def main():
    # Setup
    env = DroneEnv(max_steps=500)
    agent = PPOAgent(state_dim=12, action_dim=4)
    fc = FlightController(max_velocity=5.0, max_yaw_rate=1.57)
    
    # Connect hardware
    await fc.connect()
    await fc.arm()
    
    # Training episode
    obs, _ = env.reset()
    
    for step in range(500):
        # Policy generates action
        action, _ = agent.select_action(obs)
        
        # Send to flight controller
        await fc.send_velocity_command(action)
        
        # Simulate environment
        obs, reward, term, trunc, _ = env.step(action)
        
        if term or trunc:
            break
    
    # Cleanup
    await fc.disarm()
    await fc.disconnect()

asyncio.run(main())
```

---

## Command Information

Get last command details:
```python
info = fc.get_command_info()

# Returns:
{
    'vx': 2.5,              # m/s
    'vy': -1.5,             # m/s
    'vz': 4.0,              # m/s
    'yaw_rate': 0.31,       # rad/s
    'speed': 4.82,          # m/s (magnitude)
    'command_count': 42,    # Total commands sent
    'is_armed': True,
    'is_connected': True,
    'emergency_stop': False
}
```

---

## Hyperparameters

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| max_velocity | 5.0 | 0-20 | Max velocity per axis (m/s) |
| max_yaw_rate | 1.57 | 0-π | Max yaw rate (rad/s, ~90°/s) |
| min_velocity | -5.0 | -20-0 | Min velocity per axis |
| min_yaw_rate | -1.57 | -π-0 | Min yaw rate |

**Recommended for RL:**
- Learning: max_velocity=5.0, max_yaw_rate=1.57
- Exploration: max_velocity=3.0, max_yaw_rate=1.0
- Aggressive: max_velocity=8.0, max_yaw_rate=2.0

---

## Async Operations

All hardware operations are async:
```python
# Connection
await fc.connect("udp://127.0.0.1:14540")

# Arming
await fc.arm()
await fc.disarm()

# Commands
await fc.send_velocity_command(action)
await fc.send_velocity_and_yaw((vx, vy, vz), yaw_rate)

# Safety
await fc.emergency_stop()
await fc.reset_emergency_stop()

# Cleanup
await fc.disconnect()
```

---

## Error Handling

All methods handle exceptions gracefully:
```python
try:
    result = await fc.send_velocity_command(action)
    if not result:
        print("Command failed")
except Exception as e:
    print(f"Error: {e}")
    await fc.emergency_stop()
```

---

## Files Created

```
control/
├── __init__.py           # Module exports
├── flight_controller.py  # FlightController + VelocityCommand
└── flight_controller.py

test_control.py          # Test suite
CONTROL.md              # This documentation
```

---

## Status

- ✅ VelocityCommand dataclass
- ✅ FlightController with async MAVSDK
- ✅ Action denormalization
- ✅ Speed clamping (per-axis + total)
- ✅ Emergency stop with landing
- ✅ Command tracking
- ✅ Mock mode support
- ✅ Comprehensive error handling
- ✅ All tests passing

---

**Ready for**: Full integration with training pipeline
**Test it**: `python3 test_control.py`
**Status**: ✅ Production Ready

