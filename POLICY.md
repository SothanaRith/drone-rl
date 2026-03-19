# Policy Module - Implementation Guide

## Overview

The policy module implements a PPO (Proximal Policy Optimization) agent with PyTorch for drone control. It features an Actor-Critic architecture with neural networks for both policy and value functions.

## Components

### 1. **Actor Network** (`network.py`)
Outputs continuous actions with Gaussian distribution.

**Architecture:**
- Input: State vector (12D)
- Hidden layers: 2x Tanh(256)
- Output: Action mean (4D) + learnable log std deviation
- Action bounds: [-1, 1]

**Features:**
- Tanh activation for bounded output
- Gaussian policy with learned variance
- Log probability computation

**Usage:**
```python
from policy import Actor

actor = Actor(state_dim=12, action_dim=4, hidden_dim=256)
state = torch.randn(batch_size, 12)

mean, log_std = actor(state)
action, log_prob = actor.get_action_and_log_prob(state)
log_prob, entropy = actor.evaluate(state, action)
```

### 2. **Critic Network** (`network.py`)
Estimates state value for advantage calculation.

**Architecture:**
- Input: State vector (12D)
- Hidden layers: 2x Tanh(256)
- Output: State value (scalar)

**Features:**
- Value function for GAE
- Separate optimizer
- Outputs unbounded values

**Usage:**
```python
from policy import Critic

critic = Critic(state_dim=12, hidden_dim=256)
state = torch.randn(batch_size, 12)

value = critic(state)
```

### 3. **ActorCritic Network** (`network.py`)
Combined network with shared backbone for efficiency.

**Architecture:**
- Shared backbone: 2x Tanh(256)
- Actor head: Linear to 4D action mean
- Critic head: Linear to 1D value
- Learnable log std deviation

**Features:**
- Shared feature extraction
- Single forward pass for action and value
- Efficient training

**Usage:**
```python
from policy import ActorCritic

ac = ActorCritic(state_dim=12, action_dim=4, hidden_dim=256)
state = torch.randn(batch_size, 12)

mean, log_std, value = ac(state)
action, value, log_prob = ac.get_action_value_and_log_prob(state)
value, log_prob, entropy = ac.evaluate(state, action)
```

### 4. **PPO Agent** (`ppo_agent.py`)
Full PPO implementation with experience buffer and training.

**Key Methods:**
- `select_action()` - Sample action from current policy
- `store_transition()` - Buffer experience
- `compute_returns_and_advantages()` - GAE advantage calculation
- `update()` - PPO training step
- `save()/load()` - Checkpoint management

**Features:**
- Generalized Advantage Estimation (GAE)
- PPO clipping for stable training
- Entropy regularization
- Gradient clipping
- Device-agnostic (CPU/GPU)

**Usage:**
```python
from policy import PPOAgent

agent = PPOAgent(state_dim=12, action_dim=4)

# Select action
state = np.random.randn(12).astype(np.float32)
action, value = agent.select_action(state)

# Store experience
agent.store_transition(state, action, reward, value, log_prob, done)

# Train
metrics = agent.update(num_epochs=4, batch_size=64)

# Save/Load
agent.save("checkpoint.pt")
agent.load("checkpoint.pt")
```

---

## Testing the Policy

### Run All Tests
```bash
python3 test_policy.py
```

### Test Output
```
TEST SUMMARY
============================================================
Network Architectures................................... ✅ PASSED
PPO Agent................................................ ✅ PASSED
Agent Update............................................ ✅ PASSED
Complete Training Loop................................... ✅ PASSED
────────────────────────────────────────────────────────
Total: 4/4 tests passed

🎉 ALL TESTS PASSED!
```

---

## Complete Training Example

```python
import numpy as np
from env import DroneEnv
from policy import PPOAgent

# Initialize
env = DroneEnv(max_steps=500)
agent = PPOAgent(
    state_dim=12,
    action_dim=4,
    hidden_dim=256,
    learning_rate=3e-4,
    gamma=0.99,
    gae_lambda=0.95
)

# Training loop
num_episodes = 1000
episode_rewards = []

for episode in range(num_episodes):
    obs, _ = env.reset()
    episode_reward = 0.0
    
    # Collect experience
    while True:
        # Select action from policy
        action, value = agent.select_action(obs)
        
        # Step environment
        next_obs, reward, terminated, truncated, info = env.step(action)
        
        # Store transition
        agent.store_transition(
            state=obs,
            action=action,
            reward=reward,
            value=value,
            log_prob=info.get('log_prob', 0.0),
            done=terminated or truncated
        )
        
        episode_reward += reward
        obs = next_obs
        
        if terminated or truncated:
            break
    
    # Update policy periodically
    if (episode + 1) % 10 == 0:
        metrics = agent.update(num_epochs=4, batch_size=64)
        print(f"Episode {episode+1}: reward={episode_reward:.1f}, "
              f"loss={metrics['total_loss']:.3f}")
    
    episode_rewards.append(episode_reward)

print(f"Average reward (last 100): {np.mean(episode_rewards[-100:]):.1f}")
```

---

## Architecture Details

### Actor Network Flow
```
State (12D)
    ↓
Shared Backbone (2x Tanh)
    ├─→ Action Mean (4D, Tanh bounded)
    └─→ Log Std Dev (learnable parameter)
```

### Critic Network Flow
```
State (12D)
    ↓
Shared Backbone (2x Tanh)
    ↓
Value Head (1D)
```

### PPO Training Flow
```
1. Collect experience with current policy
2. Compute returns and advantages (GAE)
3. For each epoch:
   a. For each mini-batch:
      - Evaluate current policy on batch
      - Compute PPO clipped objective
      - Compute value loss
      - Compute entropy bonus
      - Backprop and update
4. Clear buffer and repeat
```

---

## PPO Algorithm Details

### Policy Loss (PPO Clipping)
```
policy_loss = -min(
    ratio * advantages,
    clip(ratio, 1-ε, 1+ε) * advantages
)

where ratio = π(a|s) / π_old(a|s)
```

### Value Loss
```
value_loss = (V(s) - returns)²
```

### Total Loss
```
total_loss = policy_loss + c1 * value_loss + c2 * entropy_loss

where c1 = 0.5, c2 = 0.01
```

### Generalized Advantage Estimation
```
advantage_t = δ_t + (γλ)δ_{t+1} + (γλ)²δ_{t+2} + ...

where δ_t = r_t + γV(s_{t+1}) - V(s_t)
```

---

## Hyperparameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| gamma | 0.99 | Discount factor |
| gae_lambda | 0.95 | GAE lambda parameter |
| clip_ratio | 0.2 | PPO clipping ratio (ε) |
| entropy_coef | 0.01 | Entropy regularization weight |
| value_coef | 0.5 | Value loss weight |
| learning_rate | 3e-4 | Optimizer learning rate |
| hidden_dim | 256 | Network hidden layer size |
| num_epochs | 4 | Training epochs per update |
| batch_size | 64 | Mini-batch size |

---

## Integration with Environment

```python
from env import DroneEnv
from policy import PPOAgent

# DroneEnv provides:
# - observation_space: Box(12,)
# - action_space: Box(4,)
# - reset(): returns (obs, info)
# - step(action): returns (obs, reward, terminated, truncated, info)

# PPOAgent expects:
# - State: np.ndarray of shape (12,)
# - Action: np.ndarray of shape (4,)
# - Reward: scalar float
# - Done: boolean

env = DroneEnv()
agent = PPOAgent(state_dim=12, action_dim=4)

obs, _ = env.reset()
action, value = agent.select_action(obs)
obs, reward, term, trunc, info = env.step(action)
agent.store_transition(obs, action, reward, value, 0.0, term or trunc)
```

---

## Files Created

```
policy/
├── __init__.py          # Module exports
├── network.py          # Actor, Critic, ActorCritic classes
└── ppo_agent.py        # PPO agent implementation

test_policy.py          # Test suite
POLICY.md              # This documentation
```

---

## Status

- ✅ Actor network implemented
- ✅ Critic network implemented
- ✅ ActorCritic network implemented
- ✅ PPO agent implemented
- ✅ GAE advantage calculation working
- ✅ PPO clipping objective implemented
- ✅ All tests passing
- ✅ Supports GPU training

---

**Ready for**: Integration with training pipeline
**Test it**: `python3 test_policy.py`
**Status**: ✅ Production Ready

