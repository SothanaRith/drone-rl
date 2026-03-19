# Autonomous Drone Reinforcement Learning System

A modular Python framework for training autonomous drone control policies using reinforcement learning, integrated with Gazebo simulation and ArduPilot SITL.

## 📋 Project Overview

This project provides a complete architecture for developing reinforcement learning agents for autonomous drone control, bridging the gap between high-level ML algorithms and low-level flight controller hardware.

**Tech Stack:**
- 🤖 **RL Framework**: Gymnasium
- 🧠 **Deep Learning**: PyTorch
- 🛸 **Flight Control**: MAVSDK (ArduPilot)
- 🌐 **Simulator**: Gazebo + ArduPilot SITL
- 📊 **Monitoring**: TensorBoard

## 📁 Project Structure

```
drone-rl/
├── simulator/              # Gazebo and ArduPilot SITL integration
│   ├── __init__.py
│   ├── gazebo_sim.py      # Gazebo interface
│   └── ardupilot_sitl.py  # ArduPilot SITL server
│
├── sensors/               # Sensor data collection and processing
│   ├── __init__.py
│   └── sensor_manager.py  # Unified sensor interface via MAVSDK
│
├── env/                   # Gymnasium environment definition
│   ├── __init__.py
│   └── drone_env.py       # Custom environment for drone control
│
├── policy/                # PyTorch neural network policies
│   ├── __init__.py
│   └── networks.py        # Actor, Critic, Policy networks
│
├── control/               # Low-level drone control
│   ├── __init__.py
│   └── flight_controller.py  # MAVSDK-based flight controller
│
├── training/              # RL training orchestration
│   ├── __init__.py
│   └── trainer.py         # Base trainer class
│
├── config/                # Configuration management
│   ├── __init__.py
│   └── default_config.py  # Default parameters and settings
│
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── logger.py          # Logging utilities
│   └── data_utils.py      # Data processing utilities
│
├── main.py                # Entry point and training script
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 📖 Folder Descriptions

### `simulator/`
Handles the simulation environment integration.
- **gazebo_sim.py**: Manages Gazebo world, physics, and drone model spawning
- **ardupilot_sitl.py**: Controls ArduPilot SITL server startup and management

### `sensors/`
Abstracts sensor data acquisition from the drone/simulator.
- **sensor_manager.py**: Unified interface for reading IMU, GPS, battery, and other sensor data via MAVSDK

### `env/`
Gymnasium-compliant environment for RL training.
- **drone_env.py**: Defines observation/action spaces, reward functions, and episode mechanics

### `policy/`
PyTorch implementations of neural network policies.
- **networks.py**: Actor network (action generation), Critic network (value estimation), Gaussian policy

### `control/`
Low-level drone control interface.
- **flight_controller.py**: MAVSDK wrapper for arm/disarm, mode changes, velocity commands, emergency procedures

### `training/`
Reinforcement learning training orchestration.
- **trainer.py**: Base trainer class with training loops, checkpointing, and metrics logging

### `config/`
Centralized configuration management.
- **default_config.py**: System-wide parameters (hyperparameters, network architecture, simulator settings)

### `utils/`
Shared utility functions across the project.
- **logger.py**: Structured logging and metrics tracking
- **data_utils.py**: State normalization, action denormalization, data processing

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Gazebo 11+ (optional, for simulation)
- ArduPilot SITL (optional, for flight controller simulation)

### Installation

1. **Clone/navigate to project directory:**
   ```bash
   cd drone-rl
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Project

```bash
python main.py
```

This will initialize the system and demonstrate the modular architecture.

## 🔧 Configuration

Modify `config/default_config.py` to change:
- **Simulator settings**: Gazebo enabled, ArduPilot port
- **Environment parameters**: Episode length, observation/action dimensions
- **Network architecture**: Hidden layer sizes, activation functions
- **Training hyperparameters**: Learning rate, batch size, discount factor
- **Reward parameters**: Weighting of different reward components

## 📚 Usage Examples

### 1. Creating a Custom Task
Modify `env/drone_env.py` to define custom reward functions and observation/action spaces.

### 2. Training an Agent
Implement a specific RL algorithm in `training/trainer.py` (e.g., PPO, SAC, A3C).

### 3. Deploying to Real Drone
Use `control/flight_controller.py` with MAVSDK connection string for real hardware.

## 🔄 Architecture Highlights

**Modular Design:**
- Each component (simulator, sensors, control, policy, training) can be developed and tested independently
- Clear interfaces between modules for easy integration

**Simulation-First:**
- Develop and test in Gazebo + ArduPilot SITL before deploying to real hardware
- Identical MAVSDK interface for both simulated and real drones

**PyTorch Integration:**
- Modern deep learning framework for policy networks
- Easy GPU acceleration with CUDA

**Gymnasium Compliance:**
- Standard RL environment API for compatibility with existing algorithms
- Easy integration with other RL libraries (Stable Baselines3, RLlib, etc.)

## 📝 Development Roadmap

- [ ] Implement specific RL algorithms (PPO, SAC, A3C)
- [ ] Add experience replay buffer
- [ ] Implement reward shaping functions
- [ ] Add visualization and debugging tools
- [ ] Create example tasks (hover, navigation, trajectory following)
- [ ] Add distributed training support
- [ ] Write comprehensive tests

## 🤝 Contributing

When adding new features:
1. Keep modules independent and loosely coupled
2. Add docstrings to all public functions/classes
3. Update configuration files for new parameters
4. Test changes before committing

## 📄 License

This project is provided as-is for research and development purposes.

## 🆘 Troubleshooting

**Issue: MAVSDK connection fails**
- Ensure ArduPilot SITL is running on the specified port
- Check connection string in `config/default_config.py`

**Issue: Gazebo simulator not found**
- Install Gazebo: `sudo apt-get install gazebo-sim`
- Verify GAZEBO_MODEL_PATH includes your models

**Issue: PyTorch GPU not detected**
- Install CUDA-compatible PyTorch: `pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118`

## 📞 Support

For issues, questions, or improvements, please refer to the configuration files and module docstrings for detailed usage information.

