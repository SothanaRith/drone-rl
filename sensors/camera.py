"""
Camera Manager
==============
Captures RGB images from drone camera via MAVSDK.

Responsible for:
    - Connecting to camera system
    - Capturing RGB frames
    - Normalization to standard format
    - Frame buffering
    - Camera parameter management
"""

import logging
import time
import numpy as np
from typing import Optional, Dict
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class RGBImage:
    """RGB image frame with metadata."""
    data: Optional[np.ndarray] = None  # Shape: (height, width, 3), dtype: uint8
    height: int = 0
    width: int = 0
    channels: int = 3
    timestamp: float = field(default_factory=time.time)
    frame_id: int = 0
    camera_name: str = "main"
    
    def is_valid(self) -> bool:
        """Check if image data is valid."""
        return self.data is not None and self.data.size > 0
    
    def normalize(self) -> Dict:
        """
        Normalize image to standard format.
        
        Returns:
            Dictionary with normalized image data
        """
        if not self.is_valid():
            return {
                'data': None,
                'height': self.height,
                'width': self.width,
                'channels': self.channels,
                'timestamp': self.timestamp,
                'frame_id': self.frame_id
            }
        
        # Normalize pixel values to [0, 1]
        normalized_data = self.data.astype(np.float32) / 255.0
        
        return {
            'data': normalized_data,
            'data_uint8': self.data,
            'height': self.height,
            'width': self.width,
            'channels': self.channels,
            'timestamp': self.timestamp,
            'frame_id': self.frame_id,
            'camera': self.camera_name
        }


class CameraManager:
    """Manages camera and RGB image capture."""

    def __init__(self, camera_name: str = "main", width: int = 640, height: int = 480):
        """
        Initialize camera manager.
        
        Args:
            camera_name: Name of the camera
            width: Image width in pixels
            height: Image height in pixels
        """
        self.camera_name = camera_name
        self.width = width
        self.height = height
        self.is_connected = False
        self.is_capturing = False
        self.frame_count = 0
        
        # Current frame
        self.current_frame = RGBImage(
            height=height,
            width=width,
            camera_name=camera_name
        )
        
        # Mock frame generation mode
        self.use_mock_data = True
        self.mock_generator = None
        
        logger.info(f"Initialized CameraManager '{camera_name}' ({width}x{height})")

    def connect(self) -> bool:
        """
        Connect to camera system.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Try to connect to real camera via MAVSDK
            try:
                from mavsdk import System
                logger.info("MAVSDK available, attempting real camera connection")
                # Real camera connection would be implemented here
                # For now, use mock data
                self.use_mock_data = True
            except ImportError:
                logger.warning("MAVSDK not available, using mock camera data")
                self.use_mock_data = True
            
            self.is_connected = True
            logger.info(f"✓ Camera '{self.camera_name}' connected (mock mode)")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to camera: {e}")
            return False

    def start_capture(self) -> bool:
        """
        Start capturing frames.
        
        Returns:
            True if successful, False otherwise
        """
        if not self.is_connected:
            logger.error("Camera not connected")
            return False
        
        self.is_capturing = True
        logger.info(f"✓ Camera capture started")
        return True

    def capture_frame(self) -> Optional[RGBImage]:
        """
        Capture a single frame.
        
        Returns:
            RGBImage with frame data or None if capture failed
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
            logger.error(f"Frame capture error: {e}")
            return None

    def get_frame(self) -> Optional[RGBImage]:
        """Get most recently captured frame."""
        if self.current_frame.is_valid():
            return self.current_frame
        return None

    def _generate_mock_frame(self) -> Optional[np.ndarray]:
        """
        Generate a mock RGB frame for testing.
        
        Returns:
            Numpy array with shape (height, width, 3), dtype uint8
        """
        # Create a gradient pattern
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        
        # Add some patterns to make it interesting
        y_indices = np.linspace(0, 255, self.height, dtype=np.uint8)
        x_indices = np.linspace(0, 255, self.width, dtype=np.uint8)
        
        # Red channel: vertical gradient
        frame[:, :, 0] = y_indices[:, np.newaxis]
        
        # Green channel: horizontal gradient
        frame[:, :, 1] = x_indices[np.newaxis, :]
        
        # Blue channel: diagonal gradient
        frame[:, :, 2] = (y_indices[:, np.newaxis] + x_indices[np.newaxis, :]) // 2
        
        # Add some noise
        noise = np.random.randint(-20, 20, (self.height, self.width, 3), dtype=np.int16)
        frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        
        return frame

    def _capture_real_frame(self) -> Optional[np.ndarray]:
        """
        Capture a real frame from camera (placeholder).
        
        Returns:
            Numpy array or None
        """
        # This would interface with actual camera via MAVSDK
        logger.warning("Real camera capture not implemented")
        return None

    def stop_capture(self):
        """Stop capturing frames."""
        self.is_capturing = False
        logger.info("✓ Camera capture stopped")

    def disconnect(self):
        """Disconnect from camera."""
        self.stop_capture()
        self.is_connected = False
        logger.info(f"✓ Camera '{self.camera_name}' disconnected")

    def get_camera_info(self) -> Dict:
        """Get camera information."""
        return {
            'name': self.camera_name,
            'width': self.width,
            'height': self.height,
            'connected': self.is_connected,
            'capturing': self.is_capturing,
            'frame_count': self.frame_count,
            'fps': self._estimate_fps()
        }

    def _estimate_fps(self) -> float:
        """Estimate frames per second (placeholder)."""
        return 30.0


class MultiCameraManager:
    """Manage multiple cameras."""
    
    def __init__(self):
        """Initialize multi-camera manager."""
        self.cameras: Dict[str, CameraManager] = {}
        logger.info("Initialized MultiCameraManager")
    
    def add_camera(self, name: str, width: int = 640, height: int = 480) -> CameraManager:
        """
        Add a camera.
        
        Args:
            name: Camera name (unique)
            width: Image width
            height: Image height
            
        Returns:
            CameraManager instance
        """
        if name in self.cameras:
            logger.warning(f"Camera '{name}' already exists")
            return self.cameras[name]
        
        camera = CameraManager(name, width, height)
        self.cameras[name] = camera
        logger.info(f"✓ Added camera '{name}'")
        return camera
    
    def get_camera(self, name: str) -> Optional[CameraManager]:
        """Get camera by name."""
        return self.cameras.get(name)
    
    def capture_all(self) -> Dict[str, Optional[RGBImage]]:
        """Capture frames from all cameras."""
        frames = {}
        for name, camera in self.cameras.items():
            frames[name] = camera.capture_frame()
        return frames
    
    def start_all(self) -> bool:
        """Start all cameras."""
        for camera in self.cameras.values():
            camera.start_capture()
        return True
    
    def stop_all(self):
        """Stop all cameras."""
        for camera in self.cameras.values():
            camera.stop_capture()
    
    def disconnect_all(self):
        """Disconnect all cameras."""
        for camera in self.cameras.values():
            camera.disconnect()

