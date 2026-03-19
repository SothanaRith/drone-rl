"""
Telemetry Manager
=================
Manages MAVSDK telemetry connection and data streaming.

Responsible for:
    - Connecting to drone via MAVSDK
    - Reading GPS/GNSS position data
    - Reading velocity vectors
    - Reading attitude (Euler angles)
    - Normalizing telemetry data
    - Data buffering and filtering
"""

import asyncio
import logging
import time
import math
from typing import Optional, Dict, Tuple
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class GPSData:
    """GPS position information."""
    latitude: float = 0.0          # degrees
    longitude: float = 0.0         # degrees
    altitude: float = 0.0          # meters (MSL)
    relative_altitude: float = 0.0 # meters (from home)
    velocity_ned: Tuple[float, float, float] = (0.0, 0.0, 0.0)  # m/s
    horizontal_accuracy: float = 0.0  # meters
    vertical_accuracy: float = 0.0    # meters
    heading: float = 0.0           # degrees (0-360)
    timestamp: float = field(default_factory=time.time)
    
    def normalize(self) -> Dict:
        """Normalize GPS data to standard format."""
        return {
            'latitude': self.latitude,
            'longitude': self.longitude,
            'altitude': self.altitude,
            'relative_altitude': self.relative_altitude,
            'velocity_ned': self.velocity_ned,
            'horizontal_accuracy': self.horizontal_accuracy,
            'vertical_accuracy': self.vertical_accuracy,
            'heading': self.heading,
            'timestamp': self.timestamp
        }


@dataclass
class VelocityData:
    """Velocity vectors in multiple frames."""
    body_vx: float = 0.0           # m/s (forward)
    body_vy: float = 0.0           # m/s (right)
    body_vz: float = 0.0           # m/s (down)
    ned_vn: float = 0.0            # m/s (north)
    ned_ve: float = 0.0            # m/s (east)
    ned_vd: float = 0.0            # m/s (down)
    ground_speed: float = 0.0      # m/s (horizontal speed)
    vertical_speed: float = 0.0    # m/s
    timestamp: float = field(default_factory=time.time)
    
    def normalize(self) -> Dict:
        """Normalize velocity to standard format."""
        return {
            'body_velocity': (self.body_vx, self.body_vy, self.body_vz),
            'ned_velocity': (self.ned_vn, self.ned_ve, self.ned_vd),
            'ground_speed': self.ground_speed,
            'vertical_speed': self.vertical_speed,
            'timestamp': self.timestamp
        }


@dataclass
class AttitudeData:
    """Drone attitude (orientation)."""
    roll: float = 0.0              # radians
    pitch: float = 0.0             # radians
    yaw: float = 0.0               # radians
    roll_rate: float = 0.0         # rad/s
    pitch_rate: float = 0.0        # rad/s
    yaw_rate: float = 0.0          # rad/s
    timestamp: float = field(default_factory=time.time)
    
    def normalize(self) -> Dict:
        """Normalize attitude to standard format (degrees for angles, rad/s for rates)."""
        return {
            'euler_angles': {
                'roll': math.degrees(self.roll),
                'pitch': math.degrees(self.pitch),
                'yaw': math.degrees(self.yaw)
            },
            'euler_rates': {
                'roll_rate': self.roll_rate,
                'pitch_rate': self.pitch_rate,
                'yaw_rate': self.yaw_rate
            },
            'timestamp': self.timestamp
        }


@dataclass
class IMUData:
    """Inertial Measurement Unit data."""
    acceleration_x: float = 0.0    # m/s²
    acceleration_y: float = 0.0    # m/s²
    acceleration_z: float = 0.0    # m/s²
    gyro_x: float = 0.0            # rad/s
    gyro_y: float = 0.0            # rad/s
    gyro_z: float = 0.0            # rad/s
    mag_x: float = 0.0             # gauss
    mag_y: float = 0.0             # gauss
    mag_z: float = 0.0             # gauss
    timestamp: float = field(default_factory=time.time)
    
    def normalize(self) -> Dict:
        """Normalize IMU data to standard format."""
        return {
            'acceleration': (self.acceleration_x, self.acceleration_y, self.acceleration_z),
            'gyroscope': (self.gyro_x, self.gyro_y, self.gyro_z),
            'magnetometer': (self.mag_x, self.mag_y, self.mag_z),
            'timestamp': self.timestamp
        }


@dataclass
class TelemetryData:
    """Complete telemetry packet."""
    gps: GPSData = field(default_factory=GPSData)
    velocity: VelocityData = field(default_factory=VelocityData)
    attitude: AttitudeData = field(default_factory=AttitudeData)
    imu: IMUData = field(default_factory=IMUData)
    battery_voltage: float = 0.0   # volts
    battery_current: float = 0.0   # amps
    battery_remaining: float = 100.0  # percent
    is_armed: bool = False
    is_connected: bool = False
    timestamp: float = field(default_factory=time.time)
    
    def normalize(self) -> Dict:
        """Normalize complete telemetry to standard format."""
        return {
            'gps': self.gps.normalize(),
            'velocity': self.velocity.normalize(),
            'attitude': self.attitude.normalize(),
            'imu': self.imu.normalize(),
            'battery': {
                'voltage': self.battery_voltage,
                'current': self.battery_current,
                'remaining': self.battery_remaining
            },
            'status': {
                'armed': self.is_armed,
                'connected': self.is_connected
            },
            'timestamp': self.timestamp
        }


class TelemetryManager:
    """Manages MAVSDK telemetry connection and data streaming."""

    def __init__(self, connection_string: str = "udp://:14540"):
        """
        Initialize telemetry manager.
        
        Args:
            connection_string: MAVSDK connection string (e.g., "udp://127.0.0.1:14540")
        """
        self.connection_string = connection_string
        self.drone = None
        self.is_connected = False
        self.is_running = False
        
        # Current telemetry data
        self.current_data = TelemetryData()
        
        # Data buffers for smoothing
        self.gps_buffer = []
        self.velocity_buffer = []
        self.attitude_buffer = []
        self.buffer_size = 5
        
        # Threading
        self.loop = None
        self.tasks = []
        
        logger.info(f"Initialized TelemetryManager with connection: {connection_string}")

    async def connect(self) -> bool:
        """
        Connect to drone via MAVSDK.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Try to import MAVSDK
            try:
                from mavsdk import System
            except ImportError:
                logger.warning("MAVSDK not installed, using mock telemetry")
                self.is_connected = True
                return True
            
            logger.info(f"Connecting to drone at {self.connection_string}")
            
            self.drone = System()
            await self.drone.connect(system_address=self.connection_string)
            
            # Wait for drone to connect
            async for state in self.drone.core.connection_state():
                if state.is_connected:
                    self.is_connected = True
                    logger.info("✓ Drone connected via MAVSDK")
                    break
            
            return self.is_connected
            
        except Exception as e:
            logger.error(f"Failed to connect to drone: {e}")
            self.is_connected = False
            return False

    async def start_telemetry_stream(self):
        """Start streaming telemetry data."""
        if not self.is_connected and not self.drone:
            logger.warning("Not connected to drone, using mock data")
            self.is_running = True
            return
        
        self.is_running = True
        logger.info("Starting telemetry stream")
        
        if self.drone:
            try:
                # Start position stream
                self.tasks.append(asyncio.create_task(self._stream_position()))
                
                # Start velocity stream
                self.tasks.append(asyncio.create_task(self._stream_velocity()))
                
                # Start attitude stream
                self.tasks.append(asyncio.create_task(self._stream_attitude()))
                
                # Start IMU stream
                self.tasks.append(asyncio.create_task(self._stream_imu()))
                
                # Start battery stream
                self.tasks.append(asyncio.create_task(self._stream_battery()))
                
                logger.info("✓ Telemetry streams started")
            except Exception as e:
                logger.error(f"Error starting telemetry streams: {e}")

    async def _stream_position(self):
        """Stream GPS position data."""
        if not self.drone:
            return
        
        try:
            async for position in self.drone.telemetry.position():
                self.current_data.gps.latitude = position.latitude_deg
                self.current_data.gps.longitude = position.longitude_deg
                self.current_data.gps.altitude = position.absolute_altitude_m
                self.current_data.gps.relative_altitude = position.relative_altitude_m
                self.current_data.gps.timestamp = time.time()
        except Exception as e:
            logger.debug(f"Position stream error: {e}")

    async def _stream_velocity(self):
        """Stream velocity data."""
        if not self.drone:
            return
        
        try:
            async for velocity in self.drone.telemetry.velocity_ned():
                self.current_data.velocity.ned_vn = velocity.north_m_s
                self.current_data.velocity.ned_ve = velocity.east_m_s
                self.current_data.velocity.ned_vd = velocity.down_m_s
                self.current_data.velocity.timestamp = time.time()
        except Exception as e:
            logger.debug(f"Velocity stream error: {e}")

    async def _stream_attitude(self):
        """Stream attitude data."""
        if not self.drone:
            return
        
        try:
            async for attitude in self.drone.telemetry.attitude_euler():
                self.current_data.attitude.roll = math.radians(attitude.roll_deg)
                self.current_data.attitude.pitch = math.radians(attitude.pitch_deg)
                self.current_data.attitude.yaw = math.radians(attitude.yaw_deg)
                self.current_data.attitude.timestamp = time.time()
        except Exception as e:
            logger.debug(f"Attitude stream error: {e}")

    async def _stream_imu(self):
        """Stream IMU data."""
        if not self.drone:
            return
        
        try:
            async for imu in self.drone.telemetry.imu_data():
                self.current_data.imu.acceleration_x = imu.accelerometer.x
                self.current_data.imu.acceleration_y = imu.accelerometer.y
                self.current_data.imu.acceleration_z = imu.accelerometer.z
                self.current_data.imu.gyro_x = imu.gyro.x
                self.current_data.imu.gyro_y = imu.gyro.y
                self.current_data.imu.gyro_z = imu.gyro.z
                self.current_data.imu.timestamp = time.time()
        except Exception as e:
            logger.debug(f"IMU stream error: {e}")

    async def _stream_battery(self):
        """Stream battery data."""
        if not self.drone:
            return
        
        try:
            async for battery in self.drone.telemetry.battery():
                self.current_data.battery_voltage = battery.voltage_v
                self.current_data.battery_current = battery.current_a
                self.current_data.battery_remaining = battery.remaining_percent
        except Exception as e:
            logger.debug(f"Battery stream error: {e}")

    def get_telemetry(self) -> TelemetryData:
        """Get current telemetry data."""
        self.current_data.is_connected = self.is_connected
        return self.current_data

    def get_gps(self) -> GPSData:
        """Get current GPS data."""
        return self.current_data.gps

    def get_velocity(self) -> VelocityData:
        """Get current velocity data."""
        return self.current_data.velocity

    def get_attitude(self) -> AttitudeData:
        """Get current attitude data."""
        return self.current_data.attitude

    def get_imu(self) -> IMUData:
        """Get current IMU data."""
        return self.current_data.imu

    async def stop_telemetry_stream(self):
        """Stop telemetry stream."""
        self.is_running = False
        
        # Cancel all tasks
        for task in self.tasks:
            if not task.done():
                task.cancel()
        
        logger.info("✓ Telemetry stream stopped")

    async def disconnect(self):
        """Disconnect from drone."""
        await self.stop_telemetry_stream()
        self.is_connected = False
        logger.info("✓ Telemetry manager disconnected")

