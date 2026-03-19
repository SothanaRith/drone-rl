# Training Module - Implementation Guide

## Overview

The training module implements a complete PPO training pipeline for autonomous drone control. It handles episode collection, agent updates, checkpoint management, and metrics tracking.

## Components

### 1. **TrainingMetrics** (`train.py`)
Tracks and aggregates training metrics.

**Features:**
- Rolling average window for smoothing
- Episode reward and length tracking
- Policy/value loss tracking
- Elapsed time measurement
- Summary statistics

**Usage:**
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
print(f"Avg reward: {summary['avg_reward']:.2f}")
```

### 2. **train_agent()** (`train.py`)
Main training function implementing complete PPO loop.

**Features:**
- Episode collection
- Experience buffering
- Policy updates with PPO
- Checkpoint saving
- Metrics tracking
- Progress logging

**Arguments:**
- `num_episodes`: Total episodes to train (default 1000)
- `env`: Gymnasium environment (auto-created if None)
- `agent`: PPO agent (auto-created if None)
- `controller`: Flight controller (optional, for async mode)
- `checkpoint_dir`: Directory for saving checkpoints (default "checkpoints")
- `save_freq`: Save every N episodes (default 50)
- `log_freq`: Log every N episodes (default 10)
- `num_epochs`: Training epochs per update (default 4)
- `batch_size`: Mini-batch size (default 64)
- `use_async`: Use async operations (default False)

**Returns:**
Dictionary with training metrics

**Usage:**
```python
from training import train_agent

results = train_agent(
    num_episodes=1000,
    checkpoint_dir="./checkpoints",
    save_freq=50,
    log_freq=10
)

print(f"Training complete!")
print(f"Final avg reward: {results['avg_reward']:.2f}")
```

### 3. **evaluate_agent()** (`train.py`)
Evaluate trained agent on test episodes.

**Features:**
- Episode-based evaluation
- Reward statistics
- Episode length tracking
- Deterministic policy (no exploration)

**Usage:**
```python
from training.train import evaluate_agent
from policy import PPOAgent
from env import DroneEnv

agent = PPOAgent()
agent.load("checkpoints/agent_final.pt")

env = DroneEnv(max_steps=500)
eval_results = evaluate_agent(agent, env, num_episodes=10)

print(f"Mean reward: {eval_results['mean_reward']:.2f}")
print(f"Std reward: {eval_results['std_reward']:.2f}")
```

---

## Testing the Training Module

### Run All Tests
```bash
python3 test_training.py
```

### Test Output
```
TEST SUMMARY
============================================================
Metrics Tracking.......................................... ✅ PASSED
Episode Collection........................................ ✅ PASSED
Checkpoint Saving......................................... ✅ PASSED
Training Loop Integration.................................. ✅ PASSED
Agent Evaluation.......................................... ✅ PASSED
────────────────────────────────────────────────────────
Total: 5/5 tests passed

🎉 ALL TESTS PASSED!
```

---

## Complete Training Example

```python
import logging
from training import train_agent
from training.train import evaluate_agent
from env import DroneEnv
from policy import PPOAgent

# Setup logging
logging.basicConfig(level=logging.INFO)

# Training
print("Starting training...")
results = train_agent(
    num_episodes=1000,
    checkpoint_dir="./checkpoints",
    save_freq=50,
    log_freq=10
)

print(f"\nTraining Results:")
print(f"  Episodes: {results['episode_count']}")
print(f"  Avg Reward: {results['avg_reward']:.2f}")
print(f"  Max Reward: {results['max_reward']:.2f}")
print(f"  Total Steps: {results['total_steps']}")

# Evaluation
print("\nEvaluating trained agent...")
agent = PPOAgent()
agent.load("./checkpoints/agent_final.pt")

env = DroneEnv(max_steps=500)
eval_results = evaluate_agent(agent, env, num_episodes=20)

print(f"\nEvaluation Results:")
print(f"  Mean Reward: {eval_results['mean_reward']:.2f} ± {eval_results['std_reward']:.2f}")
print(f"  Max Reward: {eval_results['max_reward']:.2f}")
```

---

## Training Flow

### Episode Loop
```
1. Reset environment
2. For each step:
   a. Select action from policy
   b. Step environment
   c. Store experience (state, action, reward, etc.)
   d. Check done condition
3. Collect metrics (reward, length)
4. Repeat until max steps or goal reached
```

### Training Update (Every 10 Episodes)
```
1. Compute returns using GAE
2. Normalize advantages
3. Create mini-batches
4. For each epoch:
   a. For each mini-batch:
      - Forward pass through network
      - Compute PPO loss
      - Compute value loss
      - Compute entropy
      - Backward pass
      - Update parameters
5. Log training metrics
```

### Checkpointing (Every 50 Episodes)
```
1. Save agent weights
2. Save training history
3. Log checkpoint location
```

---

## Checkpoint Management

### Directory Structure
```
checkpoints/
├── agent_ep50.pt       # Checkpoint at episode 50
├── agent_ep100.pt      # Checkpoint at episode 100
├── agent_ep150.pt      # Checkpoint at episode 150
├── ...
├── agent_final.pt      # Final trained agent
└── training_history.json  # All episode rewards
```

### Loading Checkpoints
```python
from policy import PPOAgent

# Load from specific checkpoint
agent = PPOAgent(state_dim=12, action_dim=4)
agent.load("checkpoints/agent_ep500.pt")

# Load final trained agent
agent_final = PPOAgent(state_dim=12, action_dim=4)
agent_final.load("checkpoints/agent_final.pt")
```

### Training History
```python
import json

# Load reward history
with open("checkpoints/training_history.json") as f:
    rewards = json.load(f)

print(f"Total episodes: {len(rewards)}")
print(f"Avg reward: {sum(rewards)/len(rewards):.2f}")
print(f"Max reward: {max(rewards):.2f}")
```

---

## Training Metrics

### Per-Episode Metrics
- **Episode Reward**: Sum of rewards in episode
- **Episode Length**: Number of steps taken
- **Done Reason**: Why episode ended (goal, collision, max steps, OOB)

### Running Averages (Window = 100 episodes)
- **Avg Reward**: Moving average of rewards
- **Min Reward**: Minimum in window
- **Max Reward**: Maximum in window
- **Avg Length**: Average episode length

### Training Update Metrics (Per Update)
- **Policy Loss**: PPO clipping objective value
- **Value Loss**: MSE of value predictions
- **Entropy**: Policy entropy (higher = more exploration)

### Overall Statistics
- **Total Steps**: Sum of all episode lengths
- **Elapsed Time**: Training time in seconds
- **Episode Count**: Total episodes completed

---

## Hyperparameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| num_episodes | 1000 | Total episodes to train |
| save_freq | 50 | Save checkpoint every N episodes |
| log_freq | 10 | Log metrics every N episodes |
| num_epochs | 4 | PPO training epochs per update |
| batch_size | 64 | Mini-batch size for training |

---

## Integration with Full System

```python
from env import DroneEnv
from policy import PPOAgent
from control import FlightController
from training import train_agent
import asyncio

async def full_pipeline():
    # Train in simulation
    results = train_agent(
        num_episodes=1000,
        checkpoint_dir="./sim_checkpoints"
    )
    
    # Load trained policy
    agent = PPOAgent()
    agent.load("./sim_checkpoints/agent_final.pt")
    
    # Deploy to real drone
    fc = FlightController()
    await fc.connect("udp://DRONE_IP:14540")
    await fc.arm()
    
    env = DroneEnv()
    obs, _ = env.reset()
    
    while True:
        action, _ = agent.select_action(obs)
        await fc.send_velocity_command(action)
        obs, _, term, trunc, _ = env.step(action)
        if term or trunc:
            break
    
    await fc.disarm()

asyncio.run(full_pipeline())
```

---

## Files Created

```
training/
├── __init__.py         # Module exports
└── train.py            # Training pipeline

test_training.py        # Test suite
TRAINING.md            # This documentation
```

---

## Status

- ✅ TrainingMetrics class
- ✅ train_agent() function
- ✅ evaluate_agent() function
- ✅ Checkpoint saving/loading
- ✅ Training history logging
- ✅ Metrics tracking
- ✅ Async support
- ✅ All tests passing

---

**Ready for**: Full training pipeline
**Test it**: `python3 test_training.py`
**Status**: ✅ Production Ready

