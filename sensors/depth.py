"""
Depth Sensor Manager
====================
Captures depth/LiDAR data from drone sensors.

Responsible for:
    - Connecting to depth sensor systems
    - Capturing depth frames
    - Normalizing depth data
    - Converting to point clouds
    - Distance measurements
"""

import logging
import time
import numpy as np
from typing import Optional, Dict, Tuple
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class DepthFrame:
    """Depth sensor frame with metadata."""
    data: Optional[np.ndarray] = None  # Shape: (height, width), dtype: float32, meters
    height: int = 0
    width: int = 0
    min_distance: float = 0.1      # meters
    max_distance: float = 50.0     # meters
    timestamp: float = field(default_factory=time.time)
    frame_id: int = 0
    sensor_name: str = "lidar"
    fov_horizontal: float = 90.0   # degrees
    fov_vertical: float = 60.0     # degrees
    
    def is_valid(self) -> bool:
        """Check if depth data is valid."""
        return self.data is not None and self.data.size > 0
    
    def normalize(self) -> Dict:
        """
        Normalize depth data to standard format.
        
        Returns:
            Dictionary with normalized depth data
        """
        if not self.is_valid():
            return {
                'data': None,
                'height': self.height,
                'width': self.width,
                'min_distance': self.min_distance,
                'max_distance': self.max_distance,
                'timestamp': self.timestamp
            }
        
        # Normalize depth to [0, 1] range
        depth_range = self.max_distance - self.min_distance
        normalized_depth = (self.data - self.min_distance) / depth_range
        normalized_depth = np.clip(normalized_depth, 0, 1).astype(np.float32)
        
        return {
            'data': normalized_depth,              # Normalized [0, 1]
            'data_meters': self.data,              # Raw meters
            'height': self.height,
            'width': self.width,
            'min_distance': self.min_distance,
            'max_distance': self.max_distance,
            'timestamp': self.timestamp,
            'frame_id': self.frame_id,
            'sensor': self.sensor_name,
            'fov': {
                'horizontal': self.fov_horizontal,
                'vertical': self.fov_vertical
            }
        }
    
    def get_point_cloud(self) -> Optional[np.ndarray]:
        """
        Convert depth frame to 3D point cloud.
        
        Returns:
            Array of shape (N, 3) with (x, y, z) coordinates in meters, or None
        """
        if not self.is_valid():
            return None
        
        height, width = self.data.shape
        
        # Create coordinate grids
        u = np.linspace(-1, 1, width) * np.tan(np.radians(self.fov_horizontal / 2))
        v = np.linspace(-1, 1, height) * np.tan(np.radians(self.fov_vertical / 2))
        u_grid, v_grid = np.meshgrid(u, v)
        
        # Convert to 3D
        depth = self.data
        x = u_grid * depth
        y = v_grid * depth
        z = depth
        
        # Stack into point cloud
        points = np.stack([x, y, z], axis=-1)
        points = points.reshape(-1, 3)
        
        # Remove invalid points
        valid = ~np.isnan(points).any(axis=1) & (points[:, 2] > 0)
        points = points[valid]
        
        return points


class DepthSensorManager:
    """Manages depth/LiDAR sensor and depth frame capture."""

    def __init__(self, sensor_name: str = "lidar", width: int = 640, height: int = 480,
                 min_distance: float = 0.1, max_distance: float = 50.0):
        """
        Initialize depth sensor manager.
        
        Args:
            sensor_name: Name of the depth sensor
            width: Frame width in pixels
            height: Frame height in pixels
            min_distance: Minimum sensing distance in meters
            max_distance: Maximum sensing distance in meters
        """
        self.sensor_name = sensor_name
        self.width = width
        self.height = height
        self.min_distance = min_distance
        self.max_distance = max_distance
        self.is_connected = False
        self.is_capturing = False
        self.frame_count = 0
        
        # Current frame
        self.current_frame = DepthFrame(
            height=height,
            width=width,
            min_distance=min_distance,
            max_distance=max_distance,
            sensor_name=sensor_name
        )
        
        # Mock mode
        self.use_mock_data = True
        
        logger.info(f"Initialized DepthSensorManager '{sensor_name}' ({width}x{height})")

    def connect(self) -> bool:
        """
        Connect to depth sensor.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Try to connect to real depth sensor
            try:
                from mavsdk import System
                logger.info("MAVSDK available, attempting real depth sensor connection")
                self.use_mock_data = True  # Use mock for now
            except ImportError:
                logger.warning("MAVSDK not available, using mock depth data")
                self.use_mock_data = True
            
            self.is_connected = True
            logger.info(f"✓ Depth sensor '{self.sensor_name}' connected (mock mode)")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to depth sensor: {e}")
            return False

    def start_capture(self) -> bool:
        """
        Start capturing depth frames.
        
        Returns:
            True if successful, False otherwise
        """
        if not self.is_connected:
            logger.error("Depth sensor not connected")
            return False
        
        self.is_capturing = True
        logger.info(f"✓ Depth sensor capture started")
        return True

    def capture_frame(self) -> Optional[DepthFrame]:
        """
        Capture a single depth frame.
        
        Returns:
            DepthFrame with depth data or None if capture failed
        """
        if not self.is_capturing:
            logger.warning("Capture not started")
            return None
        
        try:
            if self.use_mock_data:
                frame_data = self._generate_mock_frame()
            else:
                frame_data = self._capture_real_frame()
            
            if frame_data is not None:
                self.current_frame.data = frame_data
                self.current_frame.timestamp = time.time()
                self.current_frame.frame_id = self.frame_count
                self.frame_count += 1
                return self.current_frame
            
            return None
            
        except Exception as e:
            logger.error(f"Depth frame capture error: {e}")
            return None

    def get_frame(self) -> Optional[DepthFrame]:
        """Get most recently captured frame."""
        if self.current_frame.is_valid():
            return self.current_frame
        return None

    def _generate_mock_frame(self) -> Optional[np.ndarray]:
        """
        Generate a mock depth frame for testing.
        
        Returns:
            Numpy array with shape (height, width), dtype float32, values in meters
        """
        # Create a depth frame with varying distance
        frame = np.zeros((self.height, self.width), dtype=np.float32)
        
        # Create a synthetic scene with varying distances
        center_y, center_x = self.height // 2, self.width // 2
        
        # Background distance
        frame[:, :] = self.max_distance * 0.8
        
        # Center object closer
        y_indices = np.arange(self.height)
        x_indices = np.arange(self.width)
        y_grid, x_grid = np.meshgrid(y_indices, x_indices, indexing='ij')
        
        # Distance from center
        distance_from_center = np.sqrt(
            ((x_grid - center_x) ** 2 + (y_grid - center_y) ** 2) ** 0.5
        )
        
        # Inverse square law for depth
        max_radius = np.sqrt(center_x**2 + center_y**2)
        normalized_distance = distance_from_center / max_radius
        
        # Create depth map
        frame = self.max_distance * (0.2 + 0.8 * normalized_distance)
        
        # Add some noise
        noise = np.random.normal(0, 0.1, (self.height, self.width))
        frame = np.clip(frame + noise, self.min_distance, self.max_distance).astype(np.float32)
        
        return frame

    def _capture_real_frame(self) -> Optional[np.ndarray]:
        """
        Capture a real depth frame (placeholder).
        
        Returns:
            Numpy array or None
        """
        logger.warning("Real depth sensor capture not implemented")
        return None

    def stop_capture(self):
        """Stop capturing frames."""
        self.is_capturing = False
        logger.info("✓ Depth sensor capture stopped")

    def disconnect(self):
        """Disconnect from depth sensor."""
        self.stop_capture()
        self.is_connected = False
        logger.info(f"✓ Depth sensor '{self.sensor_name}' disconnected")

    def measure_distance(self, u: float, v: float) -> Optional[float]:
        """
        Measure distance at specific image coordinates.
        
        Args:
            u: X coordinate (0 to width-1)
            v: Y coordinate (0 to height-1)
            
        Returns:
            Distance in meters or None if invalid
        """
        if not self.current_frame.is_valid():
            return None
        
        u_int = int(np.clip(u, 0, self.width - 1))
        v_int = int(np.clip(v, 0, self.height - 1))
        
        distance = self.current_frame.data[v_int, u_int]
        
        if distance > 0 and not np.isnan(distance):
            return float(distance)
        return None

    def get_closest_distance(self) -> Optional[float]:
        """Get closest obstacle distance."""
        if not self.current_frame.is_valid():
            return None
        
        # Ignore max_distance values (no obstacle detected)
        valid_data = self.current_frame.data[
            self.current_frame.data < self.max_distance * 0.99
        ]
        
        if len(valid_data) > 0:
            return float(np.min(valid_data))
        return None

    def get_sensor_info(self) -> Dict:
        """Get sensor information."""
        return {
            'name': self.sensor_name,
            'width': self.width,
            'height': self.height,
            'min_distance': self.min_distance,
            'max_distance': self.max_distance,
            'connected': self.is_connected,
            'capturing': self.is_capturing,
            'frame_count': self.frame_count
        }


class LidarScanProcessor:
    """Process LiDAR/depth scans for obstacle detection."""
    
    def __init__(self):
        """Initialize LiDAR processor."""
        logger.info("Initialized LidarScanProcessor")
    
    @staticmethod
    def get_obstacles(depth_frame: DepthFrame, 
                     obstacle_threshold: float = 0.5) -> Dict:
        """
        Detect obstacles from depth frame.
        
        Args:
            depth_frame: Depth frame to analyze
            obstacle_threshold: Distance threshold for obstacle detection (meters)
            
        Returns:
            Dictionary with obstacle information
        """
        if not depth_frame.is_valid():
            return {'obstacles': [], 'obstacle_count': 0}
        
        # Find pixels closer than threshold
        obstacle_mask = depth_frame.data < obstacle_threshold
        
        # Find contiguous regions
        from scipy import ndimage
        labeled, num_features = ndimage.label(obstacle_mask)
        
        obstacles = []
        for i in range(1, num_features + 1):
            region = labeled == i
            coords = np.where(region)
            
            if len(coords[0]) > 0:
                center_v = int(np.mean(coords[0]))
                center_u = int(np.mean(coords[1]))
                distance = depth_frame.data[center_v, center_u]
                area = np.sum(region)
                
                obstacles.append({
                    'center': (center_u, center_v),
                    'distance': float(distance),
                    'area': int(area),
                    'size': np.sqrt(area)
                })
        
        return {
            'obstacles': obstacles,
            'obstacle_count': len(obstacles)
        }
    
    @staticmethod
    def get_free_space(depth_frame: DepthFrame,
                      free_space_threshold: float = 5.0) -> Dict:
        """
        Identify free space for navigation.
        
        Args:
            depth_frame: Depth frame to analyze
            free_space_threshold: Distance threshold for free space (meters)
            
        Returns:
            Dictionary with free space information
        """
        if not depth_frame.is_valid():
            return {'free_space': 0, 'occupied_space': 0, 'unknown_space': 0}
        
        free = np.sum(depth_frame.data > free_space_threshold)
        occupied = np.sum(depth_frame.data < free_space_threshold)
        unknown = np.sum(np.isnan(depth_frame.data))
        
        total = depth_frame.height * depth_frame.width
        
        return {
            'free_space': float(free / total * 100),
            'occupied_space': float(occupied / total * 100),
            'unknown_space': float(unknown / total * 100)
        }

