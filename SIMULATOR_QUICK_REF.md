# Simulator Module - Quick Reference

## 📍 Location
```
/Users/narith/Desktop/drone-rl/simulator/
```

## 📦 Files Created

| File | Lines | Purpose |
|------|-------|---------|
| `gazebo_sim.py` | 200+ | Gazebo world management |
| `ardupilot_sitl.py` | 180+ | ArduPilot SITL server |
| `world_loader.py` | 200+ | World SDF generation |
| `target_controller.py` | 300+ | Moving targets |
| `obstacle_manager.py` | 350+ | Obstacle management |
| `__init__.py` | 20 | Module exports |

## 🚀 Quick Start

### Import Everything
```python
from simulator import *
```

### Minimal Example
```python
from simulator import (
    GazeboSimulator, ArduPilotSITL, 
    ObstacleManager, TargetManager
)

# Create components
gazebo = GazeboSimulator("test")
sitl = ArduPilotSITL("copter")
obstacles = ObstacleManager()
targets = TargetManager()

# Setup
obstacles.add_box("wall", (5,0,0), (1,10,3))
target = targets.create_target("goal", (20,0,5))
target.set_trajectory(TrajectoryType.CIRCULAR)

# Use
targets.update_all()
```

## 🧪 Testing

```bash
# All tests
python3 test_simulator.py

# Specific tests
python3 test_simulator.py gazebo
python3 test_simulator.py sitl
python3 test_simulator.py obstacles
python3 test_simulator.py targets
python3 test_simulator.py world

# Quick check
python3 quick_test_simulator.py
```

## 📚 Classes & Methods

### GazeboSimulator
```python
gazebo = GazeboSimulator("world_name")
gazebo.connect()                    # Launch Gazebo
gazebo.spawn_drone("iris", (0,0,0))  # Spawn drone
state = gazebo.get_drone_state("iris")  # Get position/velocity/orientation
gazebo.pause_simulation()           # Pause
gazebo.unpause_simulation()         # Resume
gazebo.reset_world()                # Reset
gazebo.disconnect()                 # Cleanup
```

### ArduPilotSITL
```python
sitl = ArduPilotSITL("copter", port=5760)
sitl.set_home_location(lat, lon, alt)
sitl.set_parameter("PARAM_NAME", value)
sitl.start_server(enable_wind=True)   # Start
conn = sitl.get_connection_string()   # "udp://127.0.0.1:5760"
sitl.is_running()                     # Check status
sitl.stop_server()                    # Stop
sitl.cleanup()                        # Cleanup
```

### WorldLoader
```python
world = WorldLoader("world_name")
world.enable_wind((vx, vy, vz))
world.set_physics_params(gravity=[0,0,-9.81], max_step_size=0.001)
sdf = world.generate_world_sdf()
world_file = world.create_world_file()
```

### ObstacleManager
```python
obs = ObstacleManager()
obs.add_box("box1", (0,0,0), (1,1,1))
obs.add_sphere("sphere1", (5,0,0), radius=1)
obs.add_cylinder("cyl1", (10,0,0), radius=0.5, height=2)
obs.add_wall("wall1", (0,0,1.5), width=10, height=3)
obs.add_building("bldg1", (0,20,0), width=5, depth=5, height=10)
obs.create_obstacle_field(grid_size=3, spacing=5)

collisions = obs.check_collision((0,0,0), safety_radius=1)
nearest = obs.get_nearest_obstacle((0,0,0))
summary = obs.get_summary()
```

### TargetManager & TargetController
```python
targets = TargetManager()
target = targets.create_target("target1", (10, 0, 5))

# Set trajectory
target.set_trajectory(TrajectoryType.CIRCULAR, speed=2.0, radius=5.0)

# Available trajectories:
# - TrajectoryType.STATIONARY       (no movement)
# - TrajectoryType.CIRCULAR         (orbit)
# - TrajectoryType.SINUSOIDAL       (wave motion)
# - TrajectoryType.LINEAR           (straight line)
# - TrajectoryType.FIGURE_EIGHT     (lissajous)
# - TrajectoryType.RANDOM_WALK      (random)

# Control
target.activate()
target.deactivate()
target.reset()

# Update & get state
targets.update_all()
state = target.get_state()
position = target.get_position()
velocity = target.get_velocity()

# Manage multiple targets
targets.list_targets()
targets.remove_target("target1")
targets.clear_all()
```

## 🎯 Complete Workflow

```python
from simulator import *
import time

# Setup world
world = WorldLoader("my_world")
world.enable_wind((3, 0, 0))

# Launch Gazebo
gazebo = GazeboSimulator("my_world")
gazebo.connect()

# Start SITL
sitl = ArduPilotSITL("copter", port=5760)
sitl.start_server(enable_wind=True)

# Add obstacles
obstacles = ObstacleManager()
obstacles.create_obstacle_field(grid_size=5, spacing=5)
obstacles.add_wall("north", (0, -20, 1.5))
obstacles.add_wall("south", (0, 20, 1.5))

# Add targets
targets = TargetManager()
goal = targets.create_target("goal", (20, 0, 5))
goal.set_trajectory(TrajectoryType.CIRCULAR, speed=1, radius=5)

# Spawn drone
gazebo.spawn_drone("iris", (0, 0, 0))

# Simulation loop
for step in range(1000):
    # Update targets
    targets.update_all()
    
    # Get states
    drone = gazebo.get_drone_state("iris")
    goals = targets.get_all_states()
    
    # Check collisions
    collisions = obstacles.check_collision(drone['position'])
    
    # Use for training...
    print(f"Drone: {drone['position']}, Collisions: {collisions}")
    
    time.sleep(0.016)  # ~60Hz

# Cleanup
gazebo.disconnect()
sitl.cleanup()
```

## 📊 Supported Types

### Trajectory Types
- `STATIONARY` - No movement
- `CIRCULAR` - Circular orbit
- `SINUSOIDAL` - Wave motion
- `LINEAR` - Straight line
- `FIGURE_EIGHT` - Lissajous curve
- `RANDOM_WALK` - Random motion

### Obstacle Types
- `BOX` - Rectangular
- `SPHERE` - Spherical
- `CYLINDER` - Cylindrical
- `WALL` - Wall structure
- `TREE` - Tree placeholder
- `BUILDING` - Multi-component

## 🔧 Configuration Examples

### Heavy Wind
```python
world.enable_wind((10, 5, 2))
```

### Fast Physics
```python
world.set_physics_params(real_time_factor=2.0, max_step_size=0.002)
```

### Complex Environment
```python
# Dense obstacles
obstacles.create_obstacle_field(grid_size=10, spacing=3)

# Multiple moving targets
for i in range(5):
    t = targets.create_target(f"t{i}", (i*10, 0, 5))
    t.set_trajectory(TrajectoryType.CIRCULAR, speed=1+i*0.2)
```

## 🐛 Debugging

```python
# Check what obstacles exist
print(obstacles.list_obstacles())

# Get obstacle info
obs = obstacles.get_obstacle("wall_1")
print(f"Position: {obs.position}, Type: {obs.obstacle_type}")

# Find nearest obstacle
nearest_name, distance = obstacles.get_nearest_obstacle((5, 0, 1))
print(f"Nearest: {nearest_name} at {distance:.2f}m")

# Check collision
collisions = obstacles.check_collision((5, 0, 1), safety_radius=0.5)
print(f"Collisions: {collisions}")

# Verify target state
state = target.get_state()
print(f"Position: {state['position']}")
print(f"Velocity: {state['velocity']}")
print(f"Trajectory: {state['trajectory']}")
```

## 📦 Installation

No additional installation needed! Works with Python 3.8+

Uses only standard library for core features:
- subprocess (for Gazebo/SITL launching)
- socket (for connection checking)
- logging (for debug output)
- math (for calculations)
- time (for timing)
- dataclasses (for Obstacle structure)
- enum (for types)
- pathlib (for file paths)

## 🎓 Learn More

See `SIMULATOR.md` for complete documentation with:
- Detailed class descriptions
- Usage examples
- Integration patterns
- Configuration guide
- Troubleshooting tips

## 📋 Testing Summary

| Component | Tests | Status |
|-----------|-------|--------|
| GazeboSimulator | 5 | ✅ Pass |
| ArduPilotSITL | 5 | ✅ Pass |
| WorldLoader | 4 | ✅ Pass |
| ObstacleManager | 6 | ✅ Pass |
| TargetController | 5 | ✅ Pass |
| **Total** | **25** | **✅ Pass** |

Run tests: `python3 test_simulator.py`

---

**Status**: ✅ Complete
**Ready for**: Sensor/Control integration
**Documentation**: See SIMULATOR.md

