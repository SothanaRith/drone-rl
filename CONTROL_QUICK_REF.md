# Control Module - Quick Reference

## 📍 Location
```
/Users/narith/Desktop/drone-rl/control/
```

## 📦 Files Created

| File | Purpose |
|------|---------|
| `flight_controller.py` | FlightController + VelocityCommand |
| `__init__.py` | Module exports |
| `test_control.py` | Test suite |

## 🚀 Quick Start

### Import
```python
from control import FlightController
import numpy as np
import asyncio
```

### Create Controller
```python
fc = FlightController(
    max_velocity=5.0,      # m/s per axis
    max_yaw_rate=1.57      # rad/s (~90°/s)
)
```

### Connect & Arm
```python
async def main():
    await fc.connect("udp://127.0.0.1:14540")
    await fc.arm()
    
    # Use...
    
    await fc.disarm()
    await fc.disconnect()

asyncio.run(main())
```

### Send Command
```python
# From PPO action [-1, 1]
action = np.array([0.5, 0.0, -0.3, 0.1])
await fc.send_velocity_command(action)

# Or explicit velocity
await fc.send_velocity_and_yaw(
    velocity=(2.5, -1.5, 4.0),  # m/s
    yaw_rate=0.31               # rad/s
)
```

### Emergency Stop
```python
await fc.emergency_stop()   # Activate
await fc.reset_emergency_stop()  # Reset
```

## 📊 Complete Integration Example

```python
from env import DroneEnv
from policy import PPOAgent
from control import FlightController
import asyncio
import numpy as np

async def train():
    env = DroneEnv(max_steps=500)
    agent = PPOAgent(state_dim=12, action_dim=4)
    fc = FlightController()
    
    # Connect
    await fc.connect()
    await fc.arm()
    
    # Run episodes
    for episode in range(100):
        obs, _ = env.reset()
        
        while True:
            # Policy
            action, _ = agent.select_action(obs)
            
            # Send to drone
            await fc.send_velocity_command(action)
            
            # Step env
            obs, reward, term, trunc, _ = env.step(action)
            agent.store_transition(obs, action, reward, 0.0, 0.0, term or trunc)
            
            if term or trunc:
                break
        
        # Train
        if (episode + 1) % 10 == 0:
            agent.update()
    
    # Cleanup
    await fc.disarm()
    await fc.disconnect()

asyncio.run(train())
```

## 🔧 Methods Reference

### Connection
```python
await fc.connect(connection_string)  # Connect to drone
await fc.disconnect()                 # Disconnect
```

### Arming
```python
await fc.arm()                        # Arm drone
await fc.disarm()                     # Disarm drone
```

### Commands
```python
await fc.send_velocity_command(action)        # From PPO action
await fc.send_velocity_and_yaw(velocity, yaw) # Direct velocity

# Get info
info = fc.get_command_info()
print(f"Speed: {info['speed']:.2f} m/s")
print(f"Commands sent: {info['command_count']}")
```

### Safety
```python
await fc.emergency_stop()           # Activate emergency stop
await fc.reset_emergency_stop()     # Reset
```

### Configuration
```python
fc.set_limits(max_velocity=3.0, max_yaw_rate=1.0)
info = fc.get_info()                # Get all info
```

## 📈 Action Conversion

| PPO Output | → | Velocity Command |
|-----------|---|-----------------|
| [0.5, 0, -0.3, 0.1] | Denormalize | [2.5, 0, -1.5, 0.157] m/s, rad/s |
| | Clamp | [2.5, 0, -1.5, 0.157] m/s, rad/s |
| | Send | MAVSDK VelocityBodyYawrate |

## 🛡️ Safety Features

### Speed Clamping
- Per-axis: ±5.0 m/s (default)
- Total: √3 × max_velocity ≈ 8.66 m/s
- Proportional scaling preserves direction

### Emergency Stop
- Sends zero velocity
- Triggers landing
- Blocks all commands
- Manual reset required

### Limits
```python
# Check
max_v = fc.max_velocity
max_y = fc.max_yaw_rate

# Update
fc.set_limits(max_velocity=3.0)
```

## 🧪 Testing

```bash
# Run tests
python3 test_control.py

# Expected output:
# ✅ Initialization
# ✅ Action Conversion
# ✅ Speed Clamping
# ✅ Command Sending
# ✅ Emergency Stop
```

## 📋 Command Structure

### Input: PPO Action
```
Array of 4 values [-1, 1]:
  [0] = velocity X (forward)
  [1] = velocity Y (right)
  [2] = velocity Z (down)
  [3] = yaw rate (rotation)
```

### Process: Denormalization + Clamping
```
action → vx = action[0] × 5.0 ∈ [-5, 5]
         vy = action[1] × 5.0 ∈ [-5, 5]
         vz = action[2] × 5.0 ∈ [-5, 5]
         yaw = action[3] × 1.57 ∈ [-1.57, 1.57]

Check: √(vx² + vy² + vz²) ≤ 8.66
```

### Output: MAVSDK Command
```
VelocityBodyYawrate:
  forward_m_s = vx
  right_m_s = vy
  down_m_s = vz
  yaw_rate_deg_s = degrees(yaw)
```

## 💾 Status Information

```python
info = fc.get_info()

# Keys:
#  'max_velocity': 5.0
#  'max_yaw_rate': 1.57
#  'is_armed': True/False
#  'is_connected': True/False
#  'emergency_stop': True/False
#  'command_count': N
#  'last_command': {vx, vy, vz, yaw_rate, speed}
```

## ⚙️ Configuration Examples

### Conservative (Safe Exploration)
```python
fc = FlightController(
    max_velocity=2.0,
    max_yaw_rate=0.5
)
```

### Balanced (Default)
```python
fc = FlightController(
    max_velocity=5.0,
    max_yaw_rate=1.57
)
```

### Aggressive (Fast Learning)
```python
fc = FlightController(
    max_velocity=8.0,
    max_yaw_rate=2.0
)
```

## 🔌 With Different Environments

### Simulation (Mock Mode)
```python
# Works without MAVSDK/SITL
fc = FlightController()
# All methods work with mock data
```

### Simulator (SITL)
```python
fc = FlightController()
await fc.connect("udp://127.0.0.1:14540")
```

### Real Drone
```python
fc = FlightController()
await fc.connect("udp://192.168.1.100:14540")
# or
await fc.connect("/dev/ttyUSB0:57600")
```

## 🎯 Common Patterns

### Simple Command Loop
```python
async for step in range(max_steps):
    action = policy.get_action(state)
    await fc.send_velocity_command(action)
```

### With Safety Check
```python
if collision_detected:
    await fc.emergency_stop()
else:
    await fc.send_velocity_command(action)
```

### Limit Adjustments
```python
# Start conservative
fc.set_limits(max_velocity=2.0)

# Increase as confidence grows
if episode > 50:
    fc.set_limits(max_velocity=5.0)
```

## ✅ Verification

```python
from control import FlightController

fc = FlightController()

# Check denormalization
cmd = fc._denormalize_action(np.array([0.5, 0.5, 0.5, 0.5]))
assert cmd.vx == 2.5  # 0.5 × 5.0

# Check clamping
cmd2 = fc._clamp_velocity(cmd)
# Verify bounds: |vx|, |vy|, |vz| ≤ 5.0
```

---

**Run Tests**: `python3 test_control.py`  
**Read Docs**: `CONTROL.md`  
**Status**: ✅ Ready for Integration

