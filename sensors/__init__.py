"""
Sensors Module
==============
Interfaces with drone sensors via MAVSDK.

Components:
    - IMU (accelerometer, gyroscope, magnetometer)
    - GPS/GNSS receiver
    - Barometer (altitude)
    - Optical flow
    - Lidar/Depth sensors (if available)
    - Camera

Provides unified sensor data collection and filtering.
"""

from sensors.telemetry import TelemetryManager, TelemetryData
from sensors.camera import CameraManager, RGBImage
from sensors.depth import DepthSensorManager, DepthFrame

__all__ = [
    'TelemetryManager',
    'TelemetryData',
    'CameraManager',
    'RGBImage',
    'DepthSensorManager',
    'DepthFrame',
]
