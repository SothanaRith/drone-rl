# Main Entry Point - Complete Integration Guide

## Overview

`main.py` is the complete entry point for the autonomous drone RL system. It orchestrates all modules in a clean startup sequence and runs the full training pipeline.

## Pipeline Flow

```
main.py
  ├─ [1/6] Simulator (Gazebo + SITL or Real)
  ├─ [2/6] Sensors (Telemetry + Camera + Depth)
  ├─ [3/6] Environment (Gymnasium)
  ├─ [4/6] Policy (PPO Agent)
  ├─ [5/6] Controller (MAVSDK)
  └─ [6/6] Training Loop

Output:
  └─ checkpoints/
       ├─ agent_final.pt
       ├─ training_history.json
       └─ drone_rl.log
```

## Usage

### Basic (Simulation)
```bash
python3 main.py
# Uses default: simulation mode, 1000 episodes
```

### With Arguments
```bash
# SITL mode with 500 episodes
python3 main.py --mode sitl --episodes 500

# Real drone with async control
python3 main.py --mode real --episodes 1000 --async

# Custom checkpoint directory
python3 main.py --checkpoint my_checkpoints --max-steps 1000
```

### Full Example
```bash
python3 main.py \
  --mode simulation \
  --episodes 1000 \
  --checkpoint checkpoints \
  --max-steps 500
```

## Architecture

### SystemConfig
Configuration class handling all parameters:
- `mode`: simulation, sitl, or real
- `num_episodes`: Training episodes
- `checkpoint_dir`: Where to save checkpoints
- `max_steps`: Max steps per episode
- `use_async`: Enable async operations

### DroneRLSystem
Main system orchestrator with:
- `startup()` - Initialize all 6 phases
- `run_training_loop()` - Execute training
- `shutdown()` - Clean teardown

## Startup Sequence

### Phase 1: Simulator
```
Mode: simulation  →  Mock Gazebo
Mode: sitl        →  Launch ArduPilot SITL
Mode: real        →  Connect real hardware
```

### Phase 2: Sensors
```
Initialize:
  ├─ TelemetryManager (GPS, velocity, attitude, IMU)
  ├─ CameraManager (RGB images)
  └─ DepthSensorManager (LiDAR/depth)
```

### Phase 3: Environment
```
Create:
  ├─ observation_space: Box(12,)
  ├─ action_space: Box(4,)
  └─ reward_function: Multi-component
```

### Phase 4: Policy
```
Initialize:
  ├─ Actor network (policy)
  ├─ Critic network (value)
  ├─ PPO optimizer
  └─ Replay buffer
```

### Phase 5: Controller
```
Setup:
  ├─ FlightController instance
  ├─ Connect (if async + not simulation)
  ├─ Arm drone (if connected)
  └─ Ready for commands
```

### Phase 6: Training
```
Run:
  ├─ Collect episodes
  ├─ Update policy every 10 episodes
  ├─ Save checkpoint every 50 episodes
  └─ Log metrics every 10 episodes
```

## Output Files

### Checkpoints Directory
```
checkpoints/
├─ agent_ep50.pt       # Periodic checkpoints
├─ agent_ep100.pt
├─ agent_ep500.pt
├─ agent_final.pt      # Final trained agent
└─ training_history.json  # Reward history
```

### Log Files
```
drone_rl.log           # Complete training log
```

## Error Handling

### Graceful Fallback
```
Real drone connection fails
  → Fall back to simulation mode
  → Warning logged
  → Training continues
```

### Partial Failures
```
Sensor manager fails
  → Switch to mock sensor mode
  → Log warning
  → Continue with environment only
```

### Keyboard Interrupt
```
Ctrl+C during training
  → Graceful shutdown
  → Save current state
  → Exit code 130
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Error (check logs) |
| 130 | Keyboard interrupt |

## Logging

### Console Output
```
2026-03-19 10:15:23,456 - __main__ - INFO - [1/6] Starting Simulator...
2026-03-19 10:15:23,789 - __main__ - INFO - ✓ Simulation mode - using mock simulator
...
```

### Log File (drone_rl.log)
```
Complete training history
Full startup sequence
All warnings and errors
Training progress
```

## Monitoring Training

### Real-time
```bash
tail -f drone_rl.log
```

### After Training
```bash
# Check final metrics
tail -20 drone_rl.log

# Load training history
python3 -c "
import json
with open('checkpoints/training_history.json') as f:
    history = json.load(f)
print(f'Episodes: {len(history)}')
print(f'Avg reward: {sum(history)/len(history):.2f}')
"
```

## Common Scenarios

### Scenario 1: Development
```bash
python3 main.py --mode simulation --episodes 100 --max-steps 100
# Quick testing, only 100 episodes, 100 steps each
```

### Scenario 2: Validation
```bash
python3 main.py --mode simulation --episodes 1000 --checkpoint checkpoints_v1
# Full training, separate checkpoint directory
```

### Scenario 3: SITL Testing
```bash
# Start SITL separately, then:
python3 main.py --mode sitl --episodes 500 --async
# Async mode for real-time SITL interaction
```

### Scenario 4: Real Drone
```bash
# After connecting to drone:
python3 main.py --mode real --episodes 100 --async
# 100 episodes on real drone with async control
```

## Troubleshooting

### Issue: Import errors
**Solution:** Install required packages
```bash
pip install gymnasium numpy torch mavsdk
```

### Issue: Connection failed
**Solution:** Check logs
```bash
tail -50 drone_rl.log | grep -i error
```

### Issue: Training slow
**Solution:** Check device
```bash
python3 -c "from policy import PPOAgent; agent = PPOAgent(); print(agent.device)"
# Should show cuda if GPU available
```

### Issue: Out of memory
**Solution:** Reduce batch size
```bash
# Edit train.py: batch_size = 32  # was 64
```

## Advanced Usage

### Resume Training
```bash
python3 -c "
from policy import PPOAgent
from env import DroneEnv
from training import train_agent

agent = PPOAgent()
agent.load('checkpoints/agent_ep500.pt')

env = DroneEnv()
results = train_agent(num_episodes=1000, env=env, agent=agent)
"
```

### Custom Configuration
```bash
python3 -c "
from main import DroneRLSystem, SystemConfig

config = SystemConfig(
    mode='simulation',
    num_episodes=2000,
    max_steps=1000
)

system = DroneRLSystem(config)
# ... manually run
"
```

### Evaluate Checkpoint
```bash
python3 -c "
from training.train import evaluate_agent
from policy import PPOAgent
from env import DroneEnv

agent = PPOAgent()
agent.load('checkpoints/agent_final.pt')

env = DroneEnv()
results = evaluate_agent(agent, env, num_episodes=20)
print(f'Mean: {results[\"mean_reward\"]:.2f}')
"
```

## Performance Tips

1. **Use GPU** - Automatically detected, 10x faster
2. **Reduce steps** - Fewer per-episode steps = faster training
3. **Batch size** - Larger batches (128) = faster, more memory
4. **Simulation mode** - No hardware bottleneck

## Cleanup

After training:
```bash
# Archive results
mkdir archive_`date +%Y%m%d`
mv checkpoints drone_rl.log archive_*/

# Start fresh
rm -rf checkpoints drone_rl.log
```

---

**Usage**: `python3 main.py [options]`  
**Status**: ✅ Production Ready  
**Location**: `/Users/narith/Desktop/drone-rl/main.py`

