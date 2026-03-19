"""
Obstacle Manager
================
Manages static and dynamic obstacles in the simulation.

Responsible for:
    - Creating obstacle models (walls, boxes, spheres)
    - Managing obstacle positions and dimensions
    - Collision detection data
    - Obstacle removal and updates
"""

import logging
import math
from typing import Dict, List, Tuple, Optional, Union
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class ObstacleType(Enum):
    """Types of obstacles."""
    BOX = "box"
    SPHERE = "sphere"
    CYLINDER = "cylinder"
    WALL = "wall"
    TREE = "tree"


@dataclass
class Obstacle:
    """Represents an obstacle in the world."""
    name: str
    obstacle_type: ObstacleType
    position: Tuple[float, float, float]
    dimensions: Union[Tuple[float, float, float], float]  # xyz for box, radius for sphere
    color: Tuple[float, float, float, float] = (0.5, 0.5, 0.5, 1.0)  # RGBA
    static: bool = True

    def get_collision_radius(self) -> float:
        """Get approximate collision radius of obstacle."""
        if self.obstacle_type == ObstacleType.SPHERE:
            return self.dimensions
        elif self.obstacle_type == ObstacleType.BOX:
            # Return diagonal half-length
            dims = self.dimensions
            return math.sqrt(dims[0]**2 + dims[1]**2 + dims[2]**2) / 2
        elif self.obstacle_type == ObstacleType.CYLINDER:
            return self.dimensions[0]  # radius
        else:
            return 0.5  # Default


class ObstacleManager:
    """Manages all obstacles in the simulation."""

    def __init__(self):
        """Initialize obstacle manager."""
        self.obstacles: Dict[str, Obstacle] = {}
        self.obstacle_counter = 0
        
        logger.info("Initialized ObstacleManager")

    def add_box(self, name: Optional[str] = None, 
               position: Tuple[float, float, float] = (0, 0, 0),
               size: Tuple[float, float, float] = (1, 1, 1),
               color: Tuple[float, float, float, float] = (0.5, 0.5, 0.5, 1.0),
               static: bool = True) -> Obstacle:
        """
        Add a box obstacle.
        
        Args:
            name: Obstacle name (auto-generated if None)
            position: Center position (x, y, z)
            size: Dimensions (length_x, length_y, length_z)
            color: RGBA color
            static: Whether obstacle is static
            
        Returns:
            Obstacle instance
        """
        if name is None:
            name = f"box_{self.obstacle_counter}"
            self.obstacle_counter += 1
        
        obstacle = Obstacle(
            name=name,
            obstacle_type=ObstacleType.BOX,
            position=position,
            dimensions=size,
            color=color,
            static=static
        )
        
        self.obstacles[name] = obstacle
        logger.info(f"✓ Added box obstacle '{name}' at {position}")
        return obstacle

    def add_sphere(self, name: Optional[str] = None,
                  position: Tuple[float, float, float] = (0, 0, 0),
                  radius: float = 1.0,
                  color: Tuple[float, float, float, float] = (0.5, 0.5, 0.5, 1.0),
                  static: bool = True) -> Obstacle:
        """
        Add a sphere obstacle.
        
        Args:
            name: Obstacle name
            position: Center position (x, y, z)
            radius: Sphere radius
            color: RGBA color
            static: Whether obstacle is static
            
        Returns:
            Obstacle instance
        """
        if name is None:
            name = f"sphere_{self.obstacle_counter}"
            self.obstacle_counter += 1
        
        obstacle = Obstacle(
            name=name,
            obstacle_type=ObstacleType.SPHERE,
            position=position,
            dimensions=radius,
            color=color,
            static=static
        )
        
        self.obstacles[name] = obstacle
        logger.info(f"✓ Added sphere obstacle '{name}' at {position}")
        return obstacle

    def add_cylinder(self, name: Optional[str] = None,
                    position: Tuple[float, float, float] = (0, 0, 0),
                    radius: float = 0.5,
                    height: float = 2.0,
                    color: Tuple[float, float, float, float] = (0.5, 0.5, 0.5, 1.0),
                    static: bool = True) -> Obstacle:
        """
        Add a cylinder obstacle.
        
        Args:
            name: Obstacle name
            position: Center position (x, y, z)
            radius: Cylinder radius
            height: Cylinder height
            color: RGBA color
            static: Whether obstacle is static
            
        Returns:
            Obstacle instance
        """
        if name is None:
            name = f"cylinder_{self.obstacle_counter}"
            self.obstacle_counter += 1
        
        obstacle = Obstacle(
            name=name,
            obstacle_type=ObstacleType.CYLINDER,
            position=position,
            dimensions=(radius, height),
            color=color,
            static=static
        )
        
        self.obstacles[name] = obstacle
        logger.info(f"✓ Added cylinder obstacle '{name}' at {position}")
        return obstacle

    def add_wall(self, name: Optional[str] = None,
                position: Tuple[float, float, float] = (0, 0, 0),
                width: float = 10.0,
                height: float = 3.0,
                thickness: float = 0.2,
                color: Tuple[float, float, float, float] = (0.4, 0.4, 0.4, 1.0),
                static: bool = True) -> Obstacle:
        """
        Add a wall obstacle.
        
        Args:
            name: Obstacle name
            position: Center position
            width: Wall width (x-direction)
            height: Wall height (z-direction)
            thickness: Wall thickness (y-direction)
            color: RGBA color
            static: Whether wall is static
            
        Returns:
            Obstacle instance
        """
        if name is None:
            name = f"wall_{self.obstacle_counter}"
            self.obstacle_counter += 1
        
        obstacle = Obstacle(
            name=name,
            obstacle_type=ObstacleType.WALL,
            position=position,
            dimensions=(width, thickness, height),
            color=color,
            static=static
        )
        
        self.obstacles[name] = obstacle
        logger.info(f"✓ Added wall '{name}' at {position}")
        return obstacle

    def add_building(self, name: Optional[str] = None,
                    position: Tuple[float, float, float] = (0, 0, 0),
                    width: float = 5.0,
                    depth: float = 5.0,
                    height: float = 10.0,
                    color: Tuple[float, float, float, float] = (0.6, 0.3, 0.1, 1.0)) -> List[str]:
        """
        Add a building (composed of multiple boxes).
        
        Args:
            name: Building name prefix
            position: Building center position
            width: Building width (x)
            depth: Building depth (y)
            height: Building height (z)
            color: RGBA color
            
        Returns:
            List of obstacle names created
        """
        if name is None:
            name = f"building_{self.obstacle_counter}"
            self.obstacle_counter += 1
        
        obstacle_names = []
        x, y, z = position
        
        # Create main building box
        main_box = self.add_box(
            name=f"{name}_main",
            position=(x, y, z + height/2),
            size=(width, depth, height),
            color=color,
            static=True
        )
        obstacle_names.append(main_box.name)
        
        logger.info(f"✓ Added building '{name}' with {len(obstacle_names)} components")
        return obstacle_names

    def create_obstacle_field(self, 
                             grid_size: int = 5,
                             spacing: float = 5.0,
                             obstacle_type: ObstacleType = ObstacleType.BOX,
                             obstacle_size: float = 0.5,
                             center: Tuple[float, float, float] = (0, 0, 0)) -> List[str]:
        """
        Create a field of obstacles arranged in a grid.
        
        Args:
            grid_size: Number of obstacles per side (grid_size x grid_size)
            spacing: Distance between obstacles
            obstacle_type: Type of obstacle to create
            obstacle_size: Size of each obstacle
            center: Center of the obstacle field
            
        Returns:
            List of obstacle names created
        """
        obstacle_names = []
        cx, cy, cz = center
        
        half_size = (grid_size - 1) * spacing / 2
        
        for i in range(grid_size):
            for j in range(grid_size):
                x = cx - half_size + i * spacing
                y = cy - half_size + j * spacing
                z = cz + obstacle_size / 2
                
                if obstacle_type == ObstacleType.BOX:
                    obs = self.add_box(
                        position=(x, y, z),
                        size=(obstacle_size, obstacle_size, obstacle_size)
                    )
                elif obstacle_type == ObstacleType.SPHERE:
                    obs = self.add_sphere(
                        position=(x, y, z),
                        radius=obstacle_size / 2
                    )
                else:
                    continue
                
                obstacle_names.append(obs.name)
        
        logger.info(f"✓ Created obstacle field: {len(obstacle_names)} obstacles")
        return obstacle_names

    def get_obstacle(self, name: str) -> Optional[Obstacle]:
        """Get obstacle by name."""
        return self.obstacles.get(name)

    def list_obstacles(self) -> List[str]:
        """List all obstacle names."""
        return list(self.obstacles.keys())

    def get_all_obstacles(self) -> Dict[str, Obstacle]:
        """Get all obstacles."""
        return dict(self.obstacles)

    def check_collision(self, position: Tuple[float, float, float], 
                       safety_radius: float = 0.5) -> List[str]:
        """
        Check for collisions with obstacles.
        
        Args:
            position: Position to check (x, y, z)
            safety_radius: Collision detection radius
            
        Returns:
            List of obstacle names in collision
        """
        collisions = []
        px, py, pz = position
        
        for name, obstacle in self.obstacles.items():
            ox, oy, oz = obstacle.position
            
            # Calculate distance to obstacle
            distance = math.sqrt((px - ox)**2 + (py - oy)**2 + (pz - oz)**2)
            
            # Get collision radius
            collision_radius = obstacle.get_collision_radius()
            
            # Check collision
            if distance < collision_radius + safety_radius:
                collisions.append(name)
        
        return collisions

    def remove_obstacle(self, name: str):
        """Remove an obstacle."""
        if name in self.obstacles:
            del self.obstacles[name]
            logger.info(f"Removed obstacle '{name}'")

    def clear_all(self):
        """Remove all obstacles."""
        count = len(self.obstacles)
        self.obstacles.clear()
        logger.info(f"Cleared {count} obstacles")

    def get_nearest_obstacle(self, position: Tuple[float, float, float]) -> Optional[Tuple[str, float]]:
        """
        Get nearest obstacle to a position.
        
        Args:
            position: Query position (x, y, z)
            
        Returns:
            Tuple of (obstacle_name, distance) or None if no obstacles
        """
        if not self.obstacles:
            return None
        
        px, py, pz = position
        nearest_name = None
        nearest_distance = float('inf')
        
        for name, obstacle in self.obstacles.items():
            ox, oy, oz = obstacle.position
            distance = math.sqrt((px - ox)**2 + (py - oy)**2 + (pz - oz)**2)
            
            if distance < nearest_distance:
                nearest_distance = distance
                nearest_name = name
        
        if nearest_name:
            return (nearest_name, nearest_distance)
        return None

    def get_summary(self) -> Dict:
        """Get summary of all obstacles."""
        summary = {
            'total_count': len(self.obstacles),
            'by_type': {},
            'positions': {}
        }
        
        for name, obstacle in self.obstacles.items():
            obs_type = obstacle.obstacle_type.value
            summary['by_type'][obs_type] = summary['by_type'].get(obs_type, 0) + 1
            summary['positions'][name] = obstacle.position
        
        return summary

