# Environment Module - Implementation Guide

## Overview

The environment module provides a custom Gymnasium environment for autonomous drone RL training. It implements the standard Gymnasium interface with drone-specific state representation, reward calculation, and dynamics.

## Components

### 1. **DroneEnv** (`drone_env.py`)
Main Gymnasium environment class.

**Key Features:**
- Gymnasium-compliant interface (reset, step, spaces)
- 12D normalized observation space
- 4D continuous action space
- Episode management with configurable max steps
- Random target and obstacle generation
- Collision detection and bounds checking

**Observation Space:**
- Drone position (x, y, z) - normalized [-1, 1]
- Relative position to target (dx, dy, dz) - normalized
- Velocity (vx, vy, vz) - normalized
- Attitude (roll, pitch, yaw) - normalized

**Action Space:**
- 4D continuous [-1, 1]
- Interpreted as: (vx, vy, vz, yaw_rate)
- Denormalized to physical commands

**Usage:**
```python
from env import DroneEnv

env = DroneEnv(max_steps=500)
obs, info = env.reset(seed=42)

for step in range(500):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        obs, info = env.reset()
```

### 2. **StateBuilder** (`state_builder.py`)
Constructs normalized observation vectors from drone state.

**Key Features:**
- Normalizes position to [-1, 1] range
- Normalizes velocity to [-1, 1] range
- Converts Euler angles to degrees
- Packages data into 12D observation vector
- Helper methods for distance/target checks

**Methods:**
- `build_state()` - Create observation from state
- `get_distance_to_target()` - Calculate distance
- `is_at_target()` - Check if drone reached goal
- `normalize_action()` - Clip action to [-1, 1]
- `denormalize_action()` - Convert to physical commands

**Usage:**
```python
from env import StateBuilder
import numpy as np

builder = StateBuilder(observation_dim=12)

obs = builder.build_state(
    drone_position=(0, 0, 0),
    drone_velocity=(1, 0, 0),
    drone_attitude=(0, 0, 0),
    target_position=(10, 10, 5),
    closest_obstacle_distance=20.0
)

# Check if at target
if builder.is_at_target((10, 10, 5), (10, 10, 5), tolerance=1.0):
    print("Goal reached!")

# Convert action to velocity command
action = np.array([0.5, 0.0, 0.2, 0.0])
velocity_cmd = builder.denormalize_action(action, max_velocity=5.0)
# Result: [2.5, 0.0, 1.0, 0.0] m/s
```

### 3. **RewardCalculator** (`reward.py`)
Computes reward for each environment step.

**Reward Components:**
1. **Goal Reward** (+100) - Reaching target
2. **Distance Reward** - Positive for approaching, negative for moving away
3. **Collision Penalty** (-50) - Heavy penalty for collision
4. **Velocity Penalty** - Penalize excessive speed
5. **Stability Penalty** - Penalize jerky movement
6. **Time Penalty** (-0.01) - Encourage efficiency

**Configuration:**
```python
from env.reward import RewardConfig, RewardCalculator

config = RewardConfig(
    goal_reached_reward=100.0,
    collision_penalty=-50.0,
    target_approach_scale=1.0,
    max_velocity_threshold=20.0,
    time_penalty=-0.01
)

calculator = RewardCalculator(config)
```

**Usage:**
```python
reward_dict = calculator.calculate_reward(
    drone_position=np.array([1, 1, 1]),
    target_position=np.array([10, 10, 5]),
    drone_velocity=np.array([2, 2, 1]),
    closest_obstacle_distance=15.0,
    previous_distance=12.0,
    is_collision=False,
    is_at_target=False
)

print(f"Total reward: {reward_dict['total']}")
print(f"Reward breakdown: {reward_dict}")
```

---

## Testing the Environment

### Run All Tests
```bash
python3 test_env.py
```

### Test Output
```
TEST SUMMARY
============================================================
Environment Basics....................................... ✅ PASSED
Step Function............................................ ✅ PASSED
State Builder............................................ ✅ PASSED
Reward Calculation....................................... ✅ PASSED
Complete Episode......................................... ✅ PASSED
────────────────────────────────────────────────────────
Total: 5/5 tests passed

🎉 ALL TESTS PASSED!
```

### Individual Components Test

```python
from env import DroneEnv, StateBuilder, RewardCalculator
import numpy as np

# Test environment
env = DroneEnv(max_steps=100)
obs, info = env.reset(seed=42)
print(f"Initial obs shape: {obs.shape}")

# Test step
action = np.array([0.5, 0.0, 0.2, 0.1])
obs, reward, term, trunc, info = env.step(action)
print(f"Reward: {reward}, At target: {info['is_at_target']}")

# Test state builder
builder = StateBuilder()
distance = builder.get_distance_to_target((0, 0, 0), (3, 4, 0))
print(f"Distance: {distance:.2f}m")

# Test reward
calculator = RewardCalculator()
reward_dict = calculator.calculate_reward(
    drone_position=np.array([0, 0, 0]),
    target_position=np.array([10, 10, 5]),
    drone_velocity=np.array([1, 1, 0]),
    closest_obstacle_distance=20.0,
    previous_distance=15.0,
    is_collision=False,
    is_at_target=False
)
print(f"Reward: {reward_dict['total']:.3f}")
```

---

## Observation Space Details

**12D Normalized Observation:**
```
Index  | Field                    | Range    | Description
-------|--------------------------|----------|------------------
0-2    | Drone Position (x,y,z)   | [-1, 1]  | Current drone location (normalized)
3-5    | Relative Position (dx,dy,dz) | [-1, 1] | Vector to target (normalized)
6-8    | Velocity (vx,vy,vz)      | [-1, 1]  | Current velocity (normalized)
9-11   | Attitude (roll,pitch,yaw) | [-1, 1] | Euler angles (normalized)
```

**Normalization:**
- Position: divided by `max_distance` (100m default)
- Velocity: divided by `max_velocity` (20 m/s default)
- Attitude: divided by π (radians)
- All values clipped to [-1, 1]

---

## Action Space Details

**4D Continuous Action:**
```
Index | Field         | Range    | Mapping
------|---------------|----------|------------------
0     | Velocity X    | [-1, 1]  | -5 to +5 m/s
1     | Velocity Y    | [-1, 1]  | -5 to +5 m/s
2     | Velocity Z    | [-1, 1]  | -5 to +5 m/s
3     | Yaw Rate      | [-1, 1]  | -1.57 to 1.57 rad/s
```

**Default Denormalization:**
- Velocities: [-1, 1] → [-5, 5] m/s
- Yaw rate: [-1, 1] → [-1.57, 1.57] rad/s (±90°/s)

---

## Reward Structure

### Goal Reaching
- **+100** for reaching target (distance < 1m)
- **+distance_change × 1.0** for moving closer each step

### Penalties
- **-50** for collision with obstacle
- **-0.1 × excess_velocity** for moving too fast
- **-0.05 × jerk** for unstable movement changes
- **-0.01** per timestep (encourages efficiency)

### Reward Shaping
```python
# Potential-based shaping for better learning
potential = -distance_to_target / max_distance
shaped_reward = reward + potential
```

---

## Environment Configuration

### Default Parameters
```python
env = DroneEnv(
    max_steps=500,              # Max steps per episode
    observation_dim=12,         # State vector size
    action_dim=4,               # Action vector size
    max_distance=100.0,         # Normalization range (m)
    collision_distance=1.0,     # Collision threshold (m)
    target_distance=1.0         # Goal threshold (m)
)
```

### Custom Configuration
```python
# Create environment with custom settings
env = DroneEnv(
    max_steps=1000,            # Longer episodes
    collision_distance=2.0,    # Larger safety margin
    target_distance=0.5        # Tighter tolerance
)

# Manually set target
env.set_target(np.array([20, 15, 8]))

# Add obstacles
env.add_obstacle(np.array([5, 5, 3]))
env.add_obstacle(np.array([10, 10, 7]))
```

---

## Integration with RL Algorithms

### PPO (Proximal Policy Optimization)
```python
from stable_baselines3 import PPO

env = DroneEnv(max_steps=500)
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=100000)
```

### SAC (Soft Actor-Critic)
```python
from stable_baselines3 import SAC

env = DroneEnv(max_steps=500)
model = SAC("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=100000)
```

### Custom Training Loop
```python
env = DroneEnv(max_steps=500)
agent = YourAgent(state_dim=12, action_dim=4)

for episode in range(1000):
    obs, _ = env.reset()
    done = False
    
    while not done:
        action = agent.select_action(obs)
        obs, reward, terminated, truncated, info = env.step(action)
        agent.store_transition(obs, action, reward)
        done = terminated or truncated
    
    agent.train()
```

---

## Files Created

```
env/
├── __init__.py              # Module exports
├── drone_env.py            # DroneEnv class (~250 lines)
├── reward.py               # RewardCalculator (~200 lines)
└── state_builder.py        # StateBuilder (~200 lines)

test_env.py                 # Test suite (~300 lines)
ENV.md                      # This documentation
```

---

## Status

- ✅ DroneEnv fully implemented
- ✅ Observation space defined (12D)
- ✅ Action space defined (4D)
- ✅ reset() method implemented
- ✅ step() method implemented
- ✅ Reward calculation implemented
- ✅ State normalization working
- ✅ All tests passing

---

**Ready for**: RL algorithm integration
**Test it**: `python3 test_env.py`
**Status**: ✅ Production Ready

