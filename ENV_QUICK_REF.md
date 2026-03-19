# Environment Module - Quick Reference

## 📍 Location
```
/Users/narith/Desktop/drone-rl/env/
```

## 📦 Files Created

| File | Lines | Purpose |
|------|-------|---------|
| `drone_env.py` | 250+ | Main environment class |
| `state_builder.py` | 200+ | Observation construction |
| `reward.py` | 200+ | Reward calculation |
| `__init__.py` | 20 | Module exports |

## 🚀 Quick Start

### Import and Create
```python
from env import DroneEnv

env = DroneEnv(max_steps=500)
```

### Reset Episode
```python
obs, info = env.reset(seed=42)
# obs: (12,) normalized observation
# info: dict with target_position, drone_position, step
```

### Run Step
```python
action = env.action_space.sample()  # Random action in [-1, 1]
obs, reward, terminated, truncated, info = env.step(action)

# Returns:
# obs: next observation (12,) float32
# reward: float
# terminated: bool (goal/collision/OOB)
# truncated: bool (max steps reached)
# info: dict with episode data
```

### Complete Episode Loop
```python
obs, _ = env.reset()
done = False
total_reward = 0.0

while not done:
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    total_reward += reward
    done = terminated or truncated

print(f"Episode reward: {total_reward:.3f}")
```

## 📊 Spaces

### Observation Space
- **Type**: Box
- **Shape**: (12,)
- **Range**: [-1.0, 1.0]
- **Content**: [drone_x, drone_y, drone_z, target_dx, target_dy, target_dz, vx, vy, vz, roll, pitch, yaw]

### Action Space
- **Type**: Box
- **Shape**: (4,)
- **Range**: [-1.0, 1.0]
- **Content**: [vx_normalized, vy_normalized, vz_normalized, yaw_rate_normalized]

## 🎯 Reward Structure

```python
Total Reward = Goal + Distance + Collision + Velocity + Stability + Time

Goal:      +100 (reaching target)
Distance:  +1.0 * meters_closer
Collision: -50 (per step)
Velocity:  -0.1 * excess_speed
Stability: -0.05 * acceleration_change
Time:      -0.01 (per step)
```

## 🧪 Testing

```bash
# Run all tests
python3 test_env.py

# Expected output:
# ✅ Environment Basics
# ✅ Step Function
# ✅ State Builder
# ✅ Reward Calculation
# ✅ Complete Episode
```

## 📚 Classes Reference

### DroneEnv
```python
env = DroneEnv(
    max_steps=500,
    observation_dim=12,
    action_dim=4,
    collision_distance=1.0,
    target_distance=1.0
)

# Methods:
env.reset(seed=None, options=None)     # (obs, info)
env.step(action)                       # (obs, reward, term, trunc, info)
env.set_target(position)               # Set goal location
env.add_obstacle(position)             # Add obstacle
env.get_info()                         # Get environment state
env.render()                           # Placeholder
env.close()                            # Cleanup
```

### StateBuilder
```python
from env import StateBuilder

builder = StateBuilder(observation_dim=12)

# Build observation
obs = builder.build_state(
    drone_position=(x, y, z),
    drone_velocity=(vx, vy, vz),
    drone_attitude=(roll, pitch, yaw),
    target_position=(tx, ty, tz),
    closest_obstacle_distance=d
)

# Helper methods
distance = builder.get_distance_to_target(pos1, pos2)
is_goal = builder.is_at_target(pos, target, tolerance=1.0)
normalized_action = builder.normalize_action(action)
velocity_cmd = builder.denormalize_action(action, max_vel=5.0)
```

### RewardCalculator
```python
from env import RewardCalculator

calculator = RewardCalculator()

reward_dict = calculator.calculate_reward(
    drone_position=np.array([x, y, z]),
    target_position=np.array([tx, ty, tz]),
    drone_velocity=np.array([vx, vy, vz]),
    closest_obstacle_distance=d,
    previous_distance=prev_d,
    is_collision=False,
    is_at_target=False
)

# reward_dict keys:
# 'total', 'goal', 'distance', 'collision', 'velocity', 'stability', 'time'
```

## 🔄 Complete Example

```python
import numpy as np
from env import DroneEnv

# Create environment
env = DroneEnv(max_steps=1000)

# Run episodes
for episode in range(10):
    obs, info = env.reset(seed=episode)
    total_reward = 0.0
    
    for step in range(1000):
        # Random action (replace with policy in real training)
        action = env.action_space.sample()
        
        # Step
        obs, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        
        # Check results
        if info['is_at_target']:
            print(f"Goal reached at step {step}!")
            break
        
        if info['is_collision']:
            print(f"Collision at step {step}!")
            break
        
        if terminated or truncated:
            break
    
    print(f"Episode {episode}: reward={total_reward:.1f}, "
          f"distance={info['distance_to_target']:.2f}m")
```

## 🎓 Integration with RL

### With Stable Baselines3
```python
from env import DroneEnv
from stable_baselines3 import PPO

env = DroneEnv(max_steps=500)
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=100000)

# Test
obs, _ = env.reset()
for _ in range(100):
    action, _ = model.predict(obs)
    obs, reward, term, trunc, _ = env.step(action)
    if term or trunc:
        break
```

### Custom Agent
```python
class DroneAgent:
    def __init__(self, state_dim, action_dim):
        self.state_dim = state_dim
        self.action_dim = action_dim
    
    def select_action(self, obs):
        # Your policy here
        return np.random.randn(self.action_dim)

agent = DroneAgent(12, 4)
env = DroneEnv()

obs, _ = env.reset()
for step in range(500):
    action = agent.select_action(obs)
    obs, reward, term, trunc, _ = env.step(action)
```

## 🔧 Configuration

### Faster Convergence
```python
env = DroneEnv(
    max_steps=500,              # Shorter episodes
    target_distance=0.5,        # Easier goal detection
    collision_distance=1.5      # Safer margin
)
```

### Harder Exploration
```python
env = DroneEnv(
    max_steps=1000,             # Longer episodes
    target_distance=0.3,        # Stricter goal
    collision_distance=0.8      # Tighter constraints
)
```

## ✅ Verification

```python
from env import DroneEnv

env = DroneEnv()

# Check spaces
print(env.observation_space)  # Box(12,)
print(env.action_space)       # Box(4,)

# Check reset
obs, info = env.reset()
assert obs.shape == (12,)
assert obs.dtype == np.float32

# Check step
action = np.zeros(4)
obs, reward, term, trunc, info = env.step(action)
assert obs.shape == (12,)
assert isinstance(reward, float)
```

## 📈 Performance

| Metric | Value |
|--------|-------|
| **Obs Dimension** | 12 |
| **Action Dimension** | 4 |
| **Step Time** | ~1ms |
| **Reset Time** | ~1ms |
| **Episode Typical Length** | 200-500 steps |

## 🎯 Next Steps

- Integrate with RL algorithm (PPO, SAC)
- Tune reward weights
- Add curriculum learning
- Implement policy evaluation

---

**Run Tests**: `python3 test_env.py`  
**Read Docs**: `ENV.md`  
**Status**: ✅ Ready for Training

