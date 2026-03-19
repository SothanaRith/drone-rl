"""
World Loader
============
Manages Gazebo world setup, environment configuration, and world file generation.

Responsible for:
    - Creating SDF world files
    - Loading pre-built worlds
    - Setting physics parameters
    - Environment configuration (gravity, wind, etc.)
"""

import os
import logging
from typing import Optional, Dict, List, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)


class WorldLoader:
    """Load and manage Gazebo simulation worlds."""

    def __init__(self, world_name: str = "drone_world"):
        """
        Initialize world loader.
        
        Args:
            world_name: Name of the world
        """
        self.world_name = world_name
        self.physics_params = {
            'gravity': [0, 0, -9.81],
            'max_step_size': 0.001,
            'real_time_factor': 1.0,
            'real_time_update_rate': 1000
        }
        self.wind_enabled = False
        self.wind_params = {
            'linear_velocity': [0, 0, 0],
            'angular_velocity': [0, 0, 0]
        }
        
        logger.info(f"Initialized WorldLoader for world: {world_name}")

    def enable_wind(self, linear_velocity: Tuple[float, float, float] = (5, 0, 0)):
        """
        Enable wind simulation.
        
        Args:
            linear_velocity: Wind velocity in (x, y, z) m/s
        """
        self.wind_enabled = True
        self.wind_params['linear_velocity'] = list(linear_velocity)
        logger.info(f"✓ Wind enabled: {linear_velocity} m/s")

    def set_physics_params(self, **kwargs):
        """
        Set physics simulation parameters.
        
        Args:
            **kwargs: Physics parameters (gravity, max_step_size, real_time_factor, etc.)
        """
        for key, value in kwargs.items():
            if key in self.physics_params:
                self.physics_params[key] = value
                logger.debug(f"Physics param {key} = {value}")

    def generate_world_sdf(self, include_ground: bool = True, 
                          include_sun: bool = True) -> str:
        """
        Generate complete SDF world file.
        
        Args:
            include_ground: Whether to include ground plane
            include_sun: Whether to include sun light
            
        Returns:
            SDF content as string
        """
        physics = self.physics_params
        
        sdf = f"""<?xml version='1.0'?>
<sdf version='1.6'>
  <world name='{self.world_name}'>
    
    <!-- Physics Configuration -->
    <physics type='ode'>
      <max_step_size>{physics['max_step_size']}</max_step_size>
      <real_time_factor>{physics['real_time_factor']}</real_time_factor>
      <real_time_update_rate>{physics['real_time_update_rate']}</real_time_update_rate>
      <gravity>{physics['gravity'][0]} {physics['gravity'][1]} {physics['gravity'][2]}</gravity>
    </physics>
    
    <!-- Lighting -->
    <light type='directional' name='sun'>
      <cast_shadows>1</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.9 0.9 0.9 1</specular>
      <attenuation>
        <range>1000</range>
        <constant>1</constant>
        <linear>0.01</linear>
        <quadratic>0.001</quadratic>
      </attenuation>
      <direction>-0.5 0.5 -1</direction>
    </light>
"""
        
        # Ground plane
        if include_ground:
            sdf += self._get_ground_plane_sdf()
        
        # Wind plugin
        if self.wind_enabled:
            sdf += self._get_wind_plugin_sdf()
        
        sdf += "  </world>\n</sdf>"
        
        return sdf

    def create_world_file(self, output_dir: Optional[str] = None) -> str:
        """
        Create and save world SDF file.
        
        Args:
            output_dir: Directory to save world file. Defaults to /tmp
            
        Returns:
            Path to created world file
        """
        if output_dir is None:
            output_dir = "/tmp"
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        world_file = output_dir / f"{self.world_name}.world"
        
        sdf_content = self.generate_world_sdf()
        
        with open(world_file, 'w') as f:
            f.write(sdf_content)
        
        logger.info(f"✓ World file created: {world_file}")
        return str(world_file)

    def get_default_world(self) -> str:
        """Get SDF for default empty world with ground."""
        return self.generate_world_sdf(include_ground=True, include_sun=True)

    # Private helper methods
    
    @staticmethod
    def _get_ground_plane_sdf() -> str:
        """Generate SDF for ground plane."""
        return """
    <!-- Ground Plane -->
    <model name='ground_plane'>
      <static>true</static>
      <link name='link'>
        <collision name='collision'>
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
        </collision>
        <visual name='visual'>
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
          <material>
            <script>
              <uri>file://media/materials/scripts/gazebo.material</uri>
              <name>Gazebo/Grey</name>
            </script>
          </material>
        </visual>
      </link>
    </model>
"""

    def _get_wind_plugin_sdf(self) -> str:
        """Generate SDF for wind plugin."""
        wind = self.wind_params
        
        return f"""
    <!-- Wind Plugin -->
    <plugin name='wind' filename='libgazebo_wind_plugin.so'>
      <linear_velocity>{wind['linear_velocity'][0]} {wind['linear_velocity'][1]} {wind['linear_velocity'][2]}</linear_velocity>
      <wind_direction>1 0 0</wind_direction>
      <wind_gust_start>2</wind_gust_start>
      <wind_gust_duration>5</wind_gust_duration>
      <wind_gust_freq>2</wind_gust_freq>
    </plugin>
"""

    @staticmethod
    def create_simple_world(output_file: str = "/tmp/simple_world.world"):
        """
        Create a simple default world for quick testing.
        
        Args:
            output_file: Path to save the world file
            
        Returns:
            Path to created file
        """
        loader = WorldLoader("simple_world")
        output_file = loader.create_world_file(os.path.dirname(output_file))
        return output_file

