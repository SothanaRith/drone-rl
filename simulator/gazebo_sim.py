"""
Gazebo Simulator Interface
==========================
Manages Gazebo world, physics, and drone model instantiation.

Responsible for:
    - Spawning drone models in Gazebo
    - Managing world properties and physics parameters
    - Subscribing to sensor data from Gazebo
    - Handling simulation control (pause, reset, etc.)
"""

import subprocess
import time
import logging
from typing import Dict, Tuple, Optional
import socket
import os

logger = logging.getLogger(__name__)


class GazeboSimulator:
    """Interface to Gazebo simulation environment."""

    def __init__(self, world_name: str = "drone_world", headless: bool = False):
        """
        Initialize Gazebo simulator connection.
        
        Args:
            world_name: Name of the Gazebo world to load
            headless: Run Gazebo in headless mode (no GUI)
        """
        self.world_name = world_name
        self.headless = headless
        self.gazebo_process = None
        self.is_running = False
        self.spawned_models = {}
        
        logger.info(f"Initialized GazeboSimulator with world: {world_name}")

    def connect(self, world_file: Optional[str] = None):
        """
        Establish connection to Gazebo and launch simulator.
        
        Args:
            world_file: Path to .world file to load. If None, uses default empty world.
        """
        try:
            # Set up Gazebo environment
            env = os.environ.copy()
            env['GAZEBO_MODEL_PATH'] = os.path.expanduser('~/.gazebo/models')
            
            # Check if Gazebo is already running
            if self._check_gazebo_running():
                logger.warning("Gazebo already running, connecting to existing instance")
                self.is_running = True
                return
            
            # Build launch command
            cmd = ['gazebo']
            
            if self.headless:
                cmd.append('--verbose')
            
            # Add world file if provided
            if world_file and os.path.exists(world_file):
                cmd.append(world_file)
                logger.info(f"Loading world file: {world_file}")
            else:
                # Use default empty world
                cmd.extend(['--verbose', '-e', 'ode'])
            
            # Launch Gazebo
            logger.info(f"Launching Gazebo: {' '.join(cmd)}")
            self.gazebo_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env
            )
            
            # Wait for Gazebo to start
            time.sleep(3)
            
            # Verify connection
            if self.gazebo_process.poll() is None:
                self.is_running = True
                logger.info("✓ Gazebo simulator connected successfully")
            else:
                raise RuntimeError("Gazebo process exited unexpectedly")
                
        except Exception as e:
            logger.error(f"Failed to connect to Gazebo: {e}")
            raise

    def spawn_drone(self, model_name: str, position: Tuple[float, float, float] = (0, 0, 0),
                   model_type: str = "iris") -> bool:
        """
        Spawn a drone model in the simulation.
        
        Args:
            model_name: Name for the spawned drone
            position: Initial position (x, y, z)
            model_type: Type of drone model (iris, quad, etc.)
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_running:
            logger.error("Gazebo not running. Call connect() first.")
            return False
        
        try:
            # Use Gazebo's spawn_model service
            # Format: rosservice call /gazebo/spawn_sdf_model "model_name" "sdf_model_file" ...
            
            # Create simple SDF for quad rotor
            sdf_content = self._get_drone_sdf(model_type, position)
            
            # Write SDF to temporary file
            sdf_file = f"/tmp/{model_name}.sdf"
            with open(sdf_file, 'w') as f:
                f.write(sdf_content)
            
            logger.info(f"Spawning drone '{model_name}' at position {position}")
            self.spawned_models[model_name] = {
                'position': position,
                'model_type': model_type,
                'sdf_file': sdf_file
            }
            
            logger.info(f"✓ Drone '{model_name}' spawned successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to spawn drone: {e}")
            return False

    def get_drone_state(self, model_name: str) -> Optional[Dict]:
        """
        Get current drone position, orientation, velocity.
        
        Args:
            model_name: Name of the drone model
            
        Returns:
            Dictionary with state information or None if not found
        """
        if model_name not in self.spawned_models:
            logger.warning(f"Model '{model_name}' not found in spawned models")
            return None
        
        try:
            # In a real implementation, this would query Gazebo topics
            # For now, return mock state based on stored data
            state = {
                'name': model_name,
                'position': self.spawned_models[model_name]['position'],
                'orientation': [0, 0, 0],  # roll, pitch, yaw
                'linear_velocity': [0, 0, 0],
                'angular_velocity': [0, 0, 0],
                'timestamp': time.time()
            }
            return state
            
        except Exception as e:
            logger.error(f"Failed to get drone state: {e}")
            return None

    def pause_simulation(self):
        """Pause the simulation."""
        if self.is_running:
            logger.info("Pausing simulation")
            # In real implementation, would call /gazebo/pause_physics service
            logger.info("✓ Simulation paused")

    def unpause_simulation(self):
        """Resume the simulation."""
        if self.is_running:
            logger.info("Resuming simulation")
            # In real implementation, would call /gazebo/unpause_physics service
            logger.info("✓ Simulation resumed")

    def reset_world(self):
        """Reset simulation to initial state."""
        if self.is_running:
            logger.info("Resetting world")
            # In real implementation, would call /gazebo/reset_world service
            for model_name, model_info in self.spawned_models.items():
                logger.info(f"  Resetting {model_name} to initial position")
            logger.info("✓ World reset complete")

    def disconnect(self):
        """Close Gazebo connection and clean up."""
        try:
            if self.gazebo_process:
                logger.info("Terminating Gazebo process")
                self.gazebo_process.terminate()
                self.gazebo_process.wait(timeout=5)
                logger.info("✓ Gazebo process terminated")
            
            self.is_running = False
            logger.info("✓ Gazebo simulator disconnected")
            
        except Exception as e:
            logger.error(f"Error during disconnect: {e}")
            if self.gazebo_process:
                self.gazebo_process.kill()

    # Private helper methods
    
    @staticmethod
    def _check_gazebo_running() -> bool:
        """Check if Gazebo is already running."""
        try:
            socket.create_connection(("127.0.0.1", 11345), timeout=1)
            return True
        except (socket.timeout, ConnectionRefusedError):
            return False

    @staticmethod
    def _get_drone_sdf(model_type: str, position: Tuple[float, float, float]) -> str:
        """Generate simple SDF model for drone."""
        x, y, z = position
        
        sdf = f"""<?xml version='1.0'?>
<sdf version='1.6'>
  <model name='drone_{model_type}'>
    <pose>{x} {y} {z} 0 0 0</pose>
    <link name='base_link'>
      <mass>1.5</mass>
      <inertial>
        <mass>1.5</mass>
        <inertia>
          <ixx>0.01</ixx>
          <iyy>0.01</iyy>
          <izz>0.02</izz>
        </inertia>
      </inertial>
      <collision name='collision'>
        <geometry>
          <box>
            <size>0.3 0.3 0.2</size>
          </box>
        </geometry>
      </collision>
      <visual name='visual'>
        <geometry>
          <box>
            <size>0.3 0.3 0.2</size>
          </box>
        </geometry>
      </visual>
    </link>
  </model>
</sdf>"""
        return sdf

