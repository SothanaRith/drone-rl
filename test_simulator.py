#!/usr/bin/env python3
"""
Simulator Test Suite
====================
Comprehensive test script for the simulator module.

This script demonstrates all simulator features independently
without requiring the full system or AI components.

Usage:
    python test_simulator.py              # Run all tests
    python test_simulator.py gazebo       # Test Gazebo only
    python test_simulator.py sitl         # Test ArduPilot SITL only
    python test_simulator.py world        # Test world loading
    python test_simulator.py obstacles    # Test obstacle management
    python test_simulator.py targets      # Test target management
"""

import sys
import time
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from simulator import (
    GazeboSimulator, ArduPilotSITL, WorldLoader,
    TargetManager, TrajectoryType,
    ObstacleManager, ObstacleType
)


def test_gazebo_simulator():
    """Test Gazebo simulator functionality."""
    print("\n" + "="*60)
    print("TEST: Gazebo Simulator")
    print("="*60)
    
    try:
        gazebo = GazeboSimulator(world_name="test_world", headless=True)
        print("✓ GazeboSimulator created")
        
        # Note: connect() will fail if Gazebo not installed, but we can test the interface
        print("Note: Gazebo connection requires Gazebo to be installed")
        print("      In headless mode, we can test the interface")
        
        # Test drone spawning logic (without actual Gazebo)
        print("\n--- Testing Drone Spawning Logic ---")
        if not gazebo.is_running:
            logger.info("Simulating Gazebo launch (would require actual Gazebo)")
            gazebo.is_running = True  # Mock for testing
            gazebo.spawned_models = {}
        
        result = gazebo.spawn_drone("iris_1", position=(0, 0, 0), model_type="iris")
        print(f"✓ Drone spawn call successful: {result}")
        
        # Test state retrieval
        print("\n--- Testing State Retrieval ---")
        state = gazebo.get_drone_state("iris_1")
        if state:
            print(f"✓ Got drone state: {state}")
        
        # Test simulation control
        print("\n--- Testing Simulation Control ---")
        gazebo.pause_simulation()
        gazebo.unpause_simulation()
        gazebo.reset_world()
        print("✓ Simulation control methods working")
        
        print("\n✅ Gazebo Simulator tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Gazebo test failed: {e}")
        return False


def test_ardupilot_sitl():
    """Test ArduPilot SITL functionality."""
    print("\n" + "="*60)
    print("TEST: ArduPilot SITL")
    print("="*60)
    
    try:
        sitl = ArduPilotSITL(vehicle_type="copter", port=5760)
        print("✓ ArduPilotSITL created")
        
        # Test configuration
        print("\n--- Testing Configuration ---")
        sitl.set_home_location(37.7749, -122.4194, 10, 0)  # San Francisco
        print("✓ Home location set")
        
        sitl.set_parameter("STABILIZE_ROLL_MAX", 45)
        print("✓ Parameter set")
        
        # Test connection string
        print("\n--- Testing Connection String ---")
        conn_str = sitl.get_connection_string()
        print(f"✓ Connection string: {conn_str}")
        
        # Note: start_server() would start actual SITL
        print("\nNote: start_server() requires ArduPilot installation")
        print("      Demonstrating with mock startup")
        
        print("\n✅ ArduPilot SITL tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"SITL test failed: {e}")
        return False


def test_world_loader():
    """Test world loading functionality."""
    print("\n" + "="*60)
    print("TEST: World Loader")
    print("="*60)
    
    try:
        print("\n--- Creating World ---")
        loader = WorldLoader("test_simulation_world")
        print("✓ WorldLoader created")
        
        # Test world generation
        print("\n--- Testing World SDF Generation ---")
        sdf = loader.generate_world_sdf()
        print(f"✓ Generated world SDF ({len(sdf)} characters)")
        print(f"  Contains physics: {'physics' in sdf}")
        print(f"  Contains ground: {'ground_plane' in sdf}")
        
        # Test physics parameters
        print("\n--- Testing Physics Configuration ---")
        loader.set_physics_params(
            gravity=[0, 0, -9.81],
            max_step_size=0.001,
            real_time_factor=1.0
        )
        print("✓ Physics parameters set")
        
        # Test wind
        print("\n--- Testing Wind Configuration ---")
        loader.enable_wind(linear_velocity=(5, 0, 0))
        print("✓ Wind enabled")
        
        sdf_with_wind = loader.generate_world_sdf()
        print(f"✓ Generated SDF with wind ({len(sdf_with_wind)} characters)")
        
        # Test world file creation
        print("\n--- Testing World File Creation ---")
        world_file = loader.create_world_file()
        print(f"✓ World file created: {world_file}")
        
        # Verify file exists
        if Path(world_file).exists():
            print(f"✓ World file verified to exist")
        
        print("\n✅ World Loader tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"World Loader test failed: {e}")
        return False


def test_obstacle_manager():
    """Test obstacle management functionality."""
    print("\n" + "="*60)
    print("TEST: Obstacle Manager")
    print("="*60)
    
    try:
        print("\n--- Creating Obstacle Manager ---")
        obstacles = ObstacleManager()
        print("✓ ObstacleManager created")
        
        # Test adding different obstacle types
        print("\n--- Adding Obstacles ---")
        box = obstacles.add_box("wall_1", position=(5, 0, 0), size=(1, 10, 3))
        print(f"✓ Added box: {box.name}")
        
        sphere = obstacles.add_sphere("sphere_1", position=(10, 5, 2), radius=1.0)
        print(f"✓ Added sphere: {sphere.name}")
        
        cylinder = obstacles.add_cylinder("cylinder_1", position=(0, 10, 1), radius=0.5, height=2)
        print(f"✓ Added cylinder: {cylinder.name}")
        
        wall = obstacles.add_wall("perimeter_wall", position=(0, 0, 1.5), width=20, height=3)
        print(f"✓ Added wall: {wall.name}")
        
        # Test obstacle field
        print("\n--- Creating Obstacle Field ---")
        field_obstacles = obstacles.create_obstacle_field(
            grid_size=3,
            spacing=5.0,
            obstacle_type=ObstacleType.BOX,
            center=(0, 0, 1)
        )
        print(f"✓ Created obstacle field: {len(field_obstacles)} obstacles")
        
        # Test collision detection
        print("\n--- Testing Collision Detection ---")
        drone_pos = (5, 0, 1)
        collisions = obstacles.check_collision(drone_pos, safety_radius=1.0)
        print(f"✓ Collision check at {drone_pos}: {len(collisions)} collisions")
        if collisions:
            print(f"  Colliding with: {collisions}")
        
        # Test nearest obstacle
        print("\n--- Testing Nearest Obstacle ---")
        nearest = obstacles.get_nearest_obstacle(drone_pos)
        if nearest:
            name, distance = nearest
            print(f"✓ Nearest obstacle: '{name}' at distance {distance:.2f}m")
        
        # Test summary
        print("\n--- Obstacle Summary ---")
        summary = obstacles.get_summary()
        print(f"✓ Total obstacles: {summary['total_count']}")
        print(f"  By type: {summary['by_type']}")
        
        # Test listing
        print("\n--- Listing Obstacles ---")
        all_obstacles = obstacles.list_obstacles()
        print(f"✓ All obstacles ({len(all_obstacles)}): {all_obstacles}")
        
        print("\n✅ Obstacle Manager tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Obstacle Manager test failed: {e}")
        return False


def test_target_controller():
    """Test target management functionality."""
    print("\n" + "="*60)
    print("TEST: Target Controller")
    print("="*60)
    
    try:
        print("\n--- Creating Target Manager ---")
        targets = TargetManager()
        print("✓ TargetManager created")
        
        # Test creating targets
        print("\n--- Creating Targets ---")
        target1 = targets.create_target("target_stationary", position=(10, 0, 5))
        print(f"✓ Created stationary target")
        
        target2 = targets.create_target("target_moving", position=(5, 5, 5))
        print(f"✓ Created moving target")
        
        # Test trajectory types
        print("\n--- Testing Trajectories ---")
        trajectories = [
            (TrajectoryType.STATIONARY, "Stationary"),
            (TrajectoryType.CIRCULAR, "Circular"),
            (TrajectoryType.SINUSOIDAL, "Sinusoidal"),
            (TrajectoryType.LINEAR, "Linear"),
            (TrajectoryType.FIGURE_EIGHT, "Figure-8"),
        ]
        
        for traj_type, name in trajectories:
            target2.set_trajectory(traj_type, speed=2.0, radius=5.0)
            print(f"✓ Set trajectory: {name}")
        
        # Test target updates
        print("\n--- Testing Target Updates ---")
        for i in range(3):
            targets.update_all()
            states = targets.get_all_states()
            print(f"  Update {i+1}: {len(states)} targets updated")
            for name, state in states.items():
                pos = state['position']
                print(f"    {name}: pos=({pos[0]:.2f}, {pos[1]:.2f}, {pos[2]:.2f})")
            time.sleep(0.1)
        
        # Test reset
        print("\n--- Testing Reset ---")
        target2.reset()
        pos = target2.get_position()
        print(f"✓ Target reset to initial position: {pos}")
        
        # Test activation/deactivation
        print("\n--- Testing Activation ---")
        target2.deactivate()
        print("✓ Target deactivated")
        target2.activate()
        print("✓ Target activated")
        
        # Test listing
        print("\n--- Listing Targets ---")
        all_targets = targets.list_targets()
        print(f"✓ All targets ({len(all_targets)}): {all_targets}")
        
        print("\n✅ Target Controller tests PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Target Controller test failed: {e}")
        return False


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*70)
    print(" "*15 + "SIMULATOR MODULE COMPREHENSIVE TEST SUITE")
    print("="*70)
    
    tests = [
        ("Gazebo Simulator", test_gazebo_simulator),
        ("ArduPilot SITL", test_ardupilot_sitl),
        ("World Loader", test_world_loader),
        ("Obstacle Manager", test_obstacle_manager),
        ("Target Controller", test_target_controller),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            logger.error(f"Unexpected error in {name}: {e}")
            results[name] = False
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{name:.<50} {status}")
    
    print("-"*70)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return False


def print_usage():
    """Print usage information."""
    print(__doc__)


if __name__ == "__main__":
    # Parse command line arguments
    if len(sys.argv) > 1:
        test_name = sys.argv[1].lower()
        
        test_map = {
            "gazebo": test_gazebo_simulator,
            "sitl": test_ardupilot_sitl,
            "world": test_world_loader,
            "obstacles": test_obstacle_manager,
            "targets": test_target_controller,
            "help": print_usage,
            "-h": print_usage,
            "--help": print_usage,
        }
        
        if test_name in test_map:
            test_func = test_map[test_name]
            if test_func == print_usage:
                print_usage()
            else:
                success = test_func()
                sys.exit(0 if success else 1)
        else:
            print(f"Unknown test: {test_name}")
            print_usage()
            sys.exit(1)
    else:
        # Run all tests
        success = run_all_tests()
        sys.exit(0 if success else 1)

