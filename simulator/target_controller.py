"""
Target Controller
=================
Manages moving targets for drone training tasks.

Responsible for:
    - Creating moving target models
    - Updating target position over time
    - Providing target state information
    - Managing target trajectories
"""

import logging
import math
import time
from typing import Dict, List, Tuple, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class TrajectoryType(Enum):
    """Types of target trajectories."""
    STATIONARY = "stationary"           # No movement
    CIRCULAR = "circular"               # Circular path
    SINUSOIDAL = "sinusoidal"          # Sine wave path
    LINEAR = "linear"                   # Linear path
    FIGURE_EIGHT = "figure_eight"      # Figure-8 path
    RANDOM_WALK = "random_walk"        # Random walk


class TargetController:
    """Manages moving targets in the simulation."""

    def __init__(self, name: str = "target_1", 
                 initial_position: Tuple[float, float, float] = (10, 0, 5)):
        """
        Initialize target controller.
        
        Args:
            name: Name of the target
            initial_position: Initial (x, y, z) position
        """
        self.name = name
        self.initial_position = initial_position
        self.current_position = list(initial_position)
        
        # Trajectory settings
        self.trajectory_type = TrajectoryType.STATIONARY
        self.trajectory_speed = 1.0  # m/s
        self.trajectory_radius = 10.0  # meters
        self.trajectory_height = initial_position[2]
        
        # State tracking
        self.start_time = time.time()
        self.elapsed_time = 0
        self.is_active = True
        
        logger.info(f"Initialized TargetController '{name}' at position {initial_position}")

    def set_trajectory(self, trajectory_type: TrajectoryType, 
                      speed: float = 1.0, radius: float = 10.0):
        """
        Set target trajectory.
        
        Args:
            trajectory_type: Type of trajectory
            speed: Movement speed in m/s
            radius: Radius for circular paths
        """
        self.trajectory_type = trajectory_type
        self.trajectory_speed = speed
        self.trajectory_radius = radius
        
        logger.info(f"Target '{self.name}' trajectory: {trajectory_type.value} "
                   f"(speed={speed} m/s, radius={radius} m)")

    def update(self, dt: float = 0.016):
        """
        Update target position based on trajectory.
        
        Args:
            dt: Time step in seconds (default ~60Hz)
        """
        if not self.is_active:
            return
        
        self.elapsed_time += dt
        
        # Calculate new position based on trajectory type
        if self.trajectory_type == TrajectoryType.STATIONARY:
            # No movement
            pass
        
        elif self.trajectory_type == TrajectoryType.CIRCULAR:
            self._update_circular_trajectory()
        
        elif self.trajectory_type == TrajectoryType.SINUSOIDAL:
            self._update_sinusoidal_trajectory()
        
        elif self.trajectory_type == TrajectoryType.LINEAR:
            self._update_linear_trajectory()
        
        elif self.trajectory_type == TrajectoryType.FIGURE_EIGHT:
            self._update_figure_eight_trajectory()
        
        elif self.trajectory_type == TrajectoryType.RANDOM_WALK:
            self._update_random_walk()

    def get_position(self) -> Tuple[float, float, float]:
        """Get current target position."""
        return tuple(self.current_position)

    def get_velocity(self) -> Tuple[float, float, float]:
        """
        Get current target velocity.
        
        Returns:
            Velocity vector (vx, vy, vz) in m/s
        """
        # Calculate velocity based on trajectory speed
        speed = self.trajectory_speed
        
        if self.trajectory_type == TrajectoryType.STATIONARY:
            return (0, 0, 0)
        elif self.trajectory_type == TrajectoryType.CIRCULAR:
            # Velocity tangent to circle
            angle = (self.elapsed_time * speed) / self.trajectory_radius
            vx = -speed * math.sin(angle)
            vy = speed * math.cos(angle)
            return (vx, vy, 0)
        elif self.trajectory_type == TrajectoryType.SINUSOIDAL:
            return (speed, 0, 0)
        elif self.trajectory_type == TrajectoryType.LINEAR:
            return (speed, 0, 0)
        else:
            return (0, 0, 0)

    def get_state(self) -> Dict:
        """Get complete target state."""
        return {
            'name': self.name,
            'position': self.get_position(),
            'velocity': self.get_velocity(),
            'trajectory': self.trajectory_type.value,
            'timestamp': time.time()
        }

    def activate(self):
        """Activate target movement."""
        self.is_active = True
        logger.info(f"Target '{self.name}' activated")

    def deactivate(self):
        """Deactivate target movement."""
        self.is_active = False
        logger.info(f"Target '{self.name}' deactivated")

    def reset(self):
        """Reset target to initial position."""
        self.current_position = list(self.initial_position)
        self.elapsed_time = 0
        self.start_time = time.time()
        logger.info(f"Target '{self.name}' reset to initial position")

    # Private trajectory update methods
    
    def _update_circular_trajectory(self):
        """Update position for circular trajectory."""
        angle = (self.elapsed_time * self.trajectory_speed) / self.trajectory_radius
        
        self.current_position[0] = (self.initial_position[0] + 
                                   self.trajectory_radius * math.cos(angle))
        self.current_position[1] = (self.initial_position[1] + 
                                   self.trajectory_radius * math.sin(angle))
        self.current_position[2] = self.trajectory_height

    def _update_sinusoidal_trajectory(self):
        """Update position for sinusoidal trajectory."""
        distance = self.elapsed_time * self.trajectory_speed
        amplitude = self.trajectory_radius / 2
        
        self.current_position[0] = self.initial_position[0] + distance
        self.current_position[1] = (self.initial_position[1] + 
                                   amplitude * math.sin(distance / self.trajectory_radius))
        self.current_position[2] = self.trajectory_height

    def _update_linear_trajectory(self):
        """Update position for linear trajectory."""
        distance = self.elapsed_time * self.trajectory_speed
        
        # Move along x-axis
        self.current_position[0] = self.initial_position[0] + distance
        self.current_position[1] = self.initial_position[1]
        self.current_position[2] = self.trajectory_height

    def _update_figure_eight_trajectory(self):
        """Update position for figure-8 trajectory."""
        t = (self.elapsed_time * self.trajectory_speed) / self.trajectory_radius
        
        # Lissajous curve for figure-8
        self.current_position[0] = (self.initial_position[0] + 
                                   self.trajectory_radius * math.sin(t))
        self.current_position[1] = (self.initial_position[1] + 
                                   self.trajectory_radius * math.sin(t) * math.cos(t))
        self.current_position[2] = self.trajectory_height

    def _update_random_walk(self):
        """Update position for random walk."""
        import random
        
        # Simple random walk
        if int(self.elapsed_time * 10) % 5 == 0:  # Update every 0.5 seconds
            dx = random.uniform(-1, 1) * self.trajectory_speed * 0.1
            dy = random.uniform(-1, 1) * self.trajectory_speed * 0.1
            
            self.current_position[0] += dx
            self.current_position[1] += dy


class TargetManager:
    """Manages multiple moving targets."""

    def __init__(self):
        """Initialize target manager."""
        self.targets: Dict[str, TargetController] = {}
        self.last_update_time = time.time()
        
        logger.info("Initialized TargetManager")

    def create_target(self, name: str, 
                     position: Tuple[float, float, float] = (10, 0, 5)) -> TargetController:
        """
        Create a new target.
        
        Args:
            name: Target name (must be unique)
            position: Initial position (x, y, z)
            
        Returns:
            TargetController instance
        """
        if name in self.targets:
            logger.warning(f"Target '{name}' already exists, returning existing target")
            return self.targets[name]
        
        target = TargetController(name, position)
        self.targets[name] = target
        logger.info(f"✓ Created target '{name}'")
        
        return target

    def get_target(self, name: str) -> Optional[TargetController]:
        """Get target by name."""
        return self.targets.get(name)

    def list_targets(self) -> List[str]:
        """List all target names."""
        return list(self.targets.keys())

    def update_all(self):
        """Update all targets."""
        current_time = time.time()
        dt = current_time - self.last_update_time
        self.last_update_time = current_time
        
        for target in self.targets.values():
            target.update(dt)

    def get_all_states(self) -> Dict[str, Dict]:
        """Get state of all targets."""
        return {name: target.get_state() 
                for name, target in self.targets.items()}

    def remove_target(self, name: str):
        """Remove a target."""
        if name in self.targets:
            del self.targets[name]
            logger.info(f"Removed target '{name}'")

    def clear_all(self):
        """Remove all targets."""
        self.targets.clear()
        logger.info("Cleared all targets")

