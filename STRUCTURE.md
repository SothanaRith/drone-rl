# Project Structure Documentation

## 📊 Complete Folder Architecture

```
drone-rl/
├── simulator/                    # Gazebo & ArduPilot SITL Integration
│   ├── __init__.py              # Module initialization
│   ├── gazebo_sim.py            # Gazebo world and physics management
│   └── ardupilot_sitl.py        # ArduPilot SITL server control
│
├── sensors/                      # Sensor Data Acquisition & Processing
│   ├── __init__.py              # Module initialization
│   └── sensor_manager.py        # Unified MAVSDK sensor interface
│
├── env/                          # Gymnasium RL Environment
│   ├── __init__.py              # Module initialization
│   └── drone_env.py             # DroneEnv Gymnasium custom environment
│
├── policy/                       # PyTorch Neural Network Policies
│   ├── __init__.py              # Module initialization
│   └── networks.py              # Actor, Critic, and Policy networks
│
├── control/                      # Low-level Flight Control via MAVSDK
│   ├── __init__.py              # Module initialization
│   └── flight_controller.py     # DroneController flight interface
│
├── training/                     # RL Training Orchestration
│   ├── __init__.py              # Module initialization
│   └── trainer.py               # BaseTrainer training loop framework
│
├── config/                       # Centralized Configuration
│   ├── __init__.py              # Module initialization
│   └── default_config.py        # All system parameters and settings
│
├── utils/                        # Shared Utility Functions
│   ├── __init__.py              # Module initialization
│   ├── logger.py                # Logging and metrics tracking
│   └── data_utils.py            # Data normalization and processing
│
├── main.py                       # Main entry point and demonstration
├── requirements.txt              # Python package dependencies
├── README.md                     # Project overview and usage guide
├── STRUCTURE.md                  # This file - detailed architecture
└── .gitignore                    # Git ignore patterns
```

## 🔍 Module-by-Module Breakdown

### 1. **simulator/** - Simulation Environment Bridge
**Purpose:** Connects to Gazebo physics engine and ArduPilot flight controller

**Files:**
- `gazebo_sim.py`: 
  - `GazeboSimulator` class for world management
  - Methods: `connect()`, `spawn_drone()`, `get_drone_state()`, `pause_simulation()`, `reset_world()`
  - Handles Gazebo ROS topics and service calls

- `ardupilot_sitl.py`:
  - `ArduPilotSITL` class for SITL server management
  - Methods: `start_server()`, `stop_server()`, `is_running()`, `get_connection_string()`
  - Manages ArduPilot subprocess and port configuration

**Integration Points:**
- Output: Connection strings to MAVSDK
- Input: Gazebo world state, physics parameters

---

### 2. **sensors/** - Sensor Data Abstraction Layer
**Purpose:** Provides unified interface to drone sensors via MAVSDK

**Files:**
- `sensor_manager.py`:
  - `SensorManager` class for all sensor I/O
  - Methods: `read_imu()`, `read_gps()`, `read_barometer()`, `read_battery()`, `get_telemetry()`
  - Async MAVSDK connections
  - Data buffering and synchronization

**Integration Points:**
- Input: MAVSDK drone connection
- Output: Sensor data dictionaries for environment

---

### 3. **env/** - Gymnasium RL Environment
**Purpose:** Defines the RL problem interface (observations, actions, rewards)

**Files:**
- `drone_env.py`:
  - `DroneEnv` class extending `gymnasium.Env`
  - Observation space: Box(12,) - position, velocity, attitude (6+3+3 dims)
  - Action space: Box(4,) - velocity commands + yaw rate
  - Methods: `reset()`, `step()`, `compute_reward()`, `render()`, `close()`
  - Interfaces with `SensorManager` and `DroneController`

**Integration Points:**
- Input: Sensor data from `sensors/`
- Input: Actions from policy
- Output: Observations, rewards, done flags

---

### 4. **policy/** - Neural Network Policies
**Purpose:** PyTorch implementations of actor-critic networks

**Files:**
- `networks.py`:
  - `Actor` class: Maps observation → action mean (Tanh output)
  - `Critic` class: Maps observation → scalar value estimate
  - `GaussianPolicy` class: Wraps actor with learnable variance for exploration
  - Network architecture: 256-256 hidden layers with ReLU activation

**Integration Points:**
- Input: Observations from environment
- Output: Actions and log probabilities for training

---

### 5. **control/** - Flight Controller Interface
**Purpose:** Low-level drone commands via MAVSDK

**Files:**
- `flight_controller.py`:
  - `FlightMode` enum: STABILIZE, ACRO, ALT_HOLD, AUTO, GUIDED, LOITER, RTH, etc.
  - `DroneController` class for flight control
  - Async methods: `arm()`, `disarm()`, `set_velocity_body()`, `takeoff()`, `land()`, `return_to_home()`
  - Mode management and emergency procedures

**Integration Points:**
- Input: Control actions from environment
- Output: Executes commands on flight controller
- Feedback: Status checks (armed, flight mode)

---

### 6. **training/** - RL Training Framework
**Purpose:** Orchestrates the training loop and model updates

**Files:**
- `trainer.py`:
  - `BaseTrainer` class: Abstract base for RL algorithms
  - Methods: `train()`, `collect_episode()`, `update_policy()`, `save_checkpoint()`, `load_checkpoint()`
  - Episode management and metrics logging
  - Extensible for different algorithms (PPO, SAC, A2C, etc.)

**Integration Points:**
- Input: Environments, policies, configurations
- Output: Trained model checkpoints, training logs

---

### 7. **config/** - Centralized Configuration Management
**Purpose:** Single source of truth for all system parameters

**Files:**
- `default_config.py`:
  - `SIMULATOR_CONFIG`: Gazebo and ArduPilot settings
  - `ENV_CONFIG`: Environment parameters
  - `NETWORK_CONFIG`: Neural network architecture
  - `TRAINING_CONFIG`: RL hyperparameters
  - `REWARD_CONFIG`: Reward function weights
  - `LOG_CONFIG`: Logging and checkpointing paths
  - `get_config()`: Returns complete configuration dictionary

**Integration Points:**
- Imported by: All modules for parameter access
- Modifiable: Update here to customize entire system

---

### 8. **utils/** - Utility Functions
**Purpose:** Common functionality used across modules

**Files:**
- `logger.py`:
  - `setup_logger()`: Configure logging with file and console handlers
  - `MetricsTracker` class: Track and aggregate training metrics
  - Usage: `logger.info()`, `metrics.update()`, `metrics.get_mean()`

- `data_utils.py`:
  - `StateNormalizer` class: Normalize observations to zero mean, unit variance
  - `ActionDenormalizer` class: Convert normalized actions [-1, 1] to physical commands
  - Essential for stable training and policy transfer

**Integration Points:**
- Input: Raw sensor data, normalized actions
- Output: Normalized observations, physical control commands

---

## 🔄 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    TRAINING LOOP                             │
│                 (training/trainer.py)                        │
└─────────────────────────────────────────────────────────────┘
                         │
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
    ┌──────────┐  ┌──────────┐  ┌──────────┐
    │ POLICY   │  │ REWARD   │  │ COLLECT  │
    │ UPDATE   │  │ CALC     │  │ EPISODE  │
    └──────────┘  └──────────┘  └──────────┘
          ▲              ▲              │
          │              │              ▼
    ┌─────────────────────────────────────────┐
    │     ENVIRONMENT (env/drone_env.py)      │
    │  - Observation space: 12D state         │
    │  - Action space: 4D control             │
    └─────────────────────────────────────────┘
          ▲                              │
          │                              ▼
    ┌──────────────┐         ┌──────────────────────┐
    │ SENSORS      │         │ CONTROL              │
    │ (via MAVSDK) │         │ (via MAVSDK)         │
    └──────────────┘         └──────────────────────┘
          ▲                              │
          │                              ▼
    ┌──────────────────────────────────────────┐
    │   FLIGHT CONTROLLER / SIMULATOR          │
    │   - ArduPilot SITL (simulation)           │
    │   - Real Flight Controller (deployment)  │
    └──────────────────────────────────────────┘
          ▲                              │
          │                              ▼
    ┌──────────────────────────────────────────┐
    │  DRONE PHYSICS                           │
    │  - Gazebo (simulation)                   │
    │  - Real World (deployment)               │
    └──────────────────────────────────────────┘
```

---

## 📝 Key Design Patterns

### 1. **Modular Architecture**
- Each module has single responsibility
- Interfaces clearly defined via docstrings
- Easy to test components independently

### 2. **Configuration-Driven Design**
- All parameters in `config/default_config.py`
- Change behavior without modifying code
- Easy to manage different experiment configurations

### 3. **Async/Await for I/O**
- Sensor reading and control commands use async MAVSDK
- Non-blocking communication with flight controller
- Enables real-time performance

### 4. **Template Classes**
- Base classes with clear method signatures
- Extensible for different RL algorithms
- Consistent API across all modules

### 5. **Data Normalization**
- Sensor data normalized before policy processing
- Policy outputs denormalized for physical commands
- Improves training stability and convergence

---

## 🚀 Implementation Roadmap

**Phase 1: Simulator Integration (Foundation)**
- [ ] Complete `gazebo_sim.py` - Gazebo world management
- [ ] Complete `ardupilot_sitl.py` - ArduPilot SITL server
- [ ] Test simulator connection and state feedback

**Phase 2: Sensor & Control Layer (Hardware Bridge)**
- [ ] Complete `sensor_manager.py` - Real-time sensor reading
- [ ] Complete `flight_controller.py` - MAVSDK commands
- [ ] Test end-to-end control loop (simulate arm → takeoff → move → land)

**Phase 3: Environment & Policy (RL Core)**
- [ ] Complete `drone_env.py` - Gymnasium interface
- [ ] Implement reward functions for tasks (hover, navigate, etc.)
- [ ] Complete `networks.py` - Actor/Critic networks

**Phase 4: Training Pipeline (Learning Engine)**
- [ ] Implement `trainer.py` with PPO algorithm
- [ ] Add experience collection and batch processing
- [ ] Implement model checkpointing and loading
- [ ] Add training metrics and TensorBoard logging

**Phase 5: Advanced Features (Optimization)**
- [ ] Multi-agent training
- [ ] Curriculum learning
- [ ] Domain randomization for sim-to-real transfer
- [ ] Policy distillation for deployment

---

## 🔧 Configuration Reference

**Common Customizations:**

```python
# Hyperparameters (config/default_config.py)
TRAINING_CONFIG = {
    "algorithm": "ppo",           # Change RL algorithm
    "num_episodes": 1000,         # Training duration
    "learning_rate": 3e-4,        # Optimization rate
    "batch_size": 64,             # Batch size
}

# Network Architecture
NETWORK_CONFIG = {
    "actor_hidden_dim": 256,      # Actor network width
    "critic_hidden_dim": 256,     # Critic network width
}

# Reward Tuning
REWARD_CONFIG = {
    "position_reward_weight": 1.0,    # Goal reaching reward
    "velocity_reward_weight": 0.5,    # Smooth motion reward
    "action_penalty_weight": 0.1,     # Control efficiency penalty
}
```

---

## ✅ Verification Checklist

- [x] 8 main modules created (simulator, sensors, env, policy, control, training, config, utils)
- [x] 16 Python files with template classes and methods
- [x] Complete module docstrings explaining purpose
- [x] Class-level docstrings for all components
- [x] Method signatures with parameter documentation
- [x] Configuration file with all system parameters
- [x] Logging and metrics utilities ready
- [x] Main entry point for system initialization
- [x] Comprehensive README with usage guide
- [x] requirements.txt with all dependencies
- [x] .gitignore for common Python patterns
- [x] This architecture documentation

---

## 🎯 Next Steps

1. **Review**: Read through all module docstrings to understand architecture
2. **Environment Setup**: `pip install -r requirements.txt`
3. **Test**: `python main.py` to verify system initialization
4. **Implement**: Start with Phase 1 simulator integration
5. **Iterate**: Complete each phase, testing as you go

---

**Status**: ✅ **Foundation Complete** - Ready for implementation
**Minimal Working Version**: Created with template structure
**Modular Architecture**: Fully designed and documented

