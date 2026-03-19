"""
Control Module
==============
Converts RL agent outputs to MAVSDK flight commands.

Components:
    - Flight controller for velocity commands
    - Speed clamping and safety limits
    - Emergency stop functionality
    - Yaw rate control
"""

from control.flight_controller import DroneController

__all__ = [
    'DroneController',
]
