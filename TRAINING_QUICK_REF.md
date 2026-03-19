# Training Module - Quick Reference

## 📍 Location
```
/Users/narith/Desktop/drone-rl/training/
```

## 📦 Files Created

| File | Lines | Purpose |
|------|-------|---------|
| `train.py` | 400+ | Training pipeline + metrics |
| `__init__.py` | 10 | Module exports |
| `test_training.py` | 300+ | Test suite |

## 🚀 Quick Start

### Basic Training
```python
from training import train_agent

results = train_agent(num_episodes=1000)
print(f"Avg reward: {results['avg_reward']:.2f}")
```

### Custom Configuration
```python
from env import DroneEnv
from policy import PPOAgent
from training import train_agent

env = DroneEnv(max_steps=500)
agent = PPOAgent(hidden_dim=256)

results = train_agent(
    num_episodes=1000,
    env=env,
    agent=agent,
    checkpoint_dir="./my_checkpoints",
    save_freq=50,
    log_freq=10
)
```

### Evaluation
```python
from training.train import evaluate_agent
from policy import PPOAgent
from env import DroneEnv

agent = PPOAgent()
agent.load("checkpoints/agent_final.pt")

env = DroneEnv()
results = evaluate_agent(agent, env, num_episodes=10)
print(f"Mean: {results['mean_reward']:.2f} ± {results['std_reward']:.2f}")
```

## 📊 Full Training Loop Example

```python
import logging
from training import train_agent
from training.train import evaluate_agent
from env import DroneEnv
from policy import PPOAgent

logging.basicConfig(level=logging.INFO)

# Train
results = train_agent(
    num_episodes=1000,
    checkpoint_dir="checkpoints",
    save_freq=50,
    log_freq=10
)

# Evaluate
agent = PPOAgent()
agent.load("checkpoints/agent_final.pt")
env = DroneEnv()
eval_results = evaluate_agent(agent, env, num_episodes=20)

print(f"Training reward: {results['avg_reward']:.2f}")
print(f"Eval reward: {eval_results['mean_reward']:.2f}")
```

## 🔧 Classes & Functions

### TrainingMetrics
```python
from training.train import TrainingMetrics

metrics = TrainingMetrics(window_size=100)
metrics.add_episode(reward=50.0, length=250)
metrics.add_training_metrics({
    'policy_loss': 0.5,
    'value_loss': 0.3,
    'entropy': 2.0
})

summary = metrics.get_summary()
# Keys: episode_count, total_steps, avg_reward, max_reward,
#       min_reward, avg_episode_length, elapsed_time,
#       avg_policy_loss, avg_value_loss, avg_entropy
```

### train_agent()
```python
results = train_agent(
    num_episodes=1000,           # Total episodes
    env=env,                     # Environment (auto-created)
    agent=agent,                 # Agent (auto-created)
    controller=None,             # For async mode
    checkpoint_dir="checkpoints", # Checkpoint directory
    save_freq=50,                # Save every N episodes
    log_freq=10,                 # Log every N episodes
    num_epochs=4,                # PPO epochs per update
    batch_size=64,               # Batch size
    use_async=False              # Async operations
)

# Returns dict with:
# episode_count, total_steps, avg_reward, max_reward,
# min_reward, avg_episode_length, elapsed_time, etc.
```

### evaluate_agent()
```python
results = evaluate_agent(
    agent=agent,              # Trained agent
    env=env,                  # Environment
    num_episodes=10,          # Number to evaluate
    render=False              # Render episodes
)

# Returns dict with:
# num_episodes, mean_reward, std_reward,
# max_reward, min_reward, mean_length,
# rewards (list), lengths (list)
```

## 📈 Training Loop Flow

```
Initialize:
  ├─ Create environment
  ├─ Create agent
  └─ Create metrics tracker

For each episode:
  1. Reset environment
  2. Collect experience:
     ├─ Select action
     ├─ Step environment
     └─ Store transition
  3. Track metrics
  4. Every 10 episodes:
     └─ Update agent with PPO
  5. Every 50 episodes:
     └─ Save checkpoint
  6. Every 10 episodes:
     └─ Log progress

Save final:
  ├─ Final checkpoint
  └─ Training history
```

## 💾 Checkpoint Management

### Save
```python
agent.save("checkpoints/agent.pt")
```

### Load
```python
agent.load("checkpoints/agent.pt")
```

### List
```bash
ls -la checkpoints/
# agent_ep50.pt
# agent_ep100.pt
# agent_final.pt
# training_history.json
```

### History
```python
import json
with open("checkpoints/training_history.json") as f:
    rewards = json.load(f)
print(f"Avg: {sum(rewards)/len(rewards):.2f}")
```

## 🧪 Testing

```bash
# Run tests
python3 test_training.py

# Expected:
# ✅ Metrics Tracking
# ✅ Episode Collection
# ✅ Checkpoint Saving
# ✅ Training Loop Integration
# ✅ Agent Evaluation
```

## 📊 Key Metrics

| Metric | Description |
|--------|-------------|
| **avg_reward** | Average episode reward (rolling window) |
| **max_reward** | Maximum reward seen |
| **episode_length** | Average steps per episode |
| **total_steps** | Sum of all episode steps |
| **policy_loss** | PPO objective value |
| **value_loss** | Value prediction MSE |
| **entropy** | Policy entropy (higher = explore more) |
| **elapsed_time** | Training duration in seconds |

## ⚙️ Configuration Examples

### Quick Training (Debug)
```python
train_agent(
    num_episodes=50,
    save_freq=10,
    log_freq=5
)
```

### Balanced (Standard)
```python
train_agent(
    num_episodes=1000,
    save_freq=50,
    log_freq=10,
    num_epochs=4,
    batch_size=64
)
```

### Long Training (Production)
```python
train_agent(
    num_episodes=5000,
    save_freq=100,
    log_freq=20,
    num_epochs=4,
    batch_size=128
)
```

## 📋 Training Output Format

```
Starting training: 1000 episodes
Checkpoint dir: checkpoints

Episode 10/1000 | Avg Reward: 10.25 | Max: 45.30 | Steps: 1250
Episode 20/1000 | Avg Reward: 12.50 | Max: 52.10 | Steps: 2500
✓ Checkpoint saved: checkpoints/agent_ep50.pt
Episode 50/1000 | Avg Reward: 15.75 | Max: 65.20 | Steps: 6250
...

============================================================
TRAINING COMPLETE
============================================================
Episodes: 1000
Total Steps: 125000
Avg Reward: 50.32
Max Reward: 95.75
Elapsed Time: 1234.5s
============================================================
```

## 🔌 Integration

### With Simulator
```python
results = train_agent(num_episodes=1000)
# Uses DroneEnv by default
```

### With SITL
```python
import asyncio
results = train_agent(
    num_episodes=1000,
    use_async=True,
    checkpoint_dir="sitl_checkpoints"
)
```

### With Real Drone
```python
from control import FlightController
fc = FlightController()
results = train_agent(
    num_episodes=1000,
    controller=fc,
    use_async=True
)
```

## ✅ Checklist Before Training

- [ ] Environment created and tested
- [ ] Policy agent initialized
- [ ] Checkpoint directory exists
- [ ] No other training running
- [ ] GPU available (if using CUDA)
- [ ] Logs will be in correct location

## 🎯 Common Patterns

### Train and Save
```python
results = train_agent(num_episodes=1000)
print(f"Final reward: {results['avg_reward']:.2f}")
```

### Load and Evaluate
```python
agent = PPOAgent()
agent.load("checkpoints/agent_final.pt")
eval = evaluate_agent(agent, env, num_episodes=20)
```

### Continue Training
```python
agent = PPOAgent()
agent.load("checkpoints/agent_ep500.pt")
results = train_agent(num_episodes=1000, agent=agent)
```

## 📈 Monitoring Training

### Live Logging
```bash
tail -f training.log  # Watch output
```

### Check Rewards
```python
import json
with open("checkpoints/training_history.json") as f:
    history = json.load(f)

import matplotlib.pyplot as plt
plt.plot(history)
plt.title("Training Rewards")
plt.show()
```

---

**Run Tests**: `python3 test_training.py`  
**Read Docs**: `TRAINING.md`  
**Status**: ✅ Ready for Training

