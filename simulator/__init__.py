"""
Simulator Module
================
Handles Gazebo simulation environment and ArduPilot SITL integration.

Components:
    - Gazebo interface for drone physics simulation
    - ArduPilot SITL server setup and management
    - World loading and configuration
    - Obstacle management
    - Target controllers for training
"""

from simulator.gazebo_sim import GazeboSimulator
from simulator.ardupilot_sitl import ArduPilotSITL
from simulator.world_loader import WorldLoader
from simulator.target_controller import TargetController, TargetManager, TrajectoryType
from simulator.obstacle_manager import ObstacleManager, Obstacle, ObstacleType

__all__ = [
    'GazeboSimulator',
    'ArduPilotSITL',
    'WorldLoader',
    'TargetController',
    'TargetManager',
    'TrajectoryType',
    'ObstacleManager',
    'Obstacle',
    'ObstacleType',
]
