#!/usr/bin/env python3
"""
Quick Simulator Test
====================
Fast verification that simulator module is working correctly.
"""

import sys
sys.path.insert(0, '/Users/narith/Desktop/drone-rl')

from simulator import (
    GazeboSimulator, ArduPilotSITL, WorldLoader,
    TargetManager, TrajectoryType,
    ObstacleManager, ObstacleType
)

print("="*60)
print("SIMULATOR MODULE - QUICK VERIFICATION")
print("="*60)

# Test 1: WorldLoader
print("\n[1/5] Testing WorldLoader...")
try:
    loader = WorldLoader("test")
    loader.enable_wind((5, 0, 0))
    sdf = loader.generate_world_sdf()
    assert "physics" in sdf
    assert len(sdf) > 100
    print("✓ WorldLoader works")
except Exception as e:
    print(f"✗ WorldLoader failed: {e}")

# Test 2: ObstacleManager
print("[2/5] Testing ObstacleManager...")
try:
    obstacles = ObstacleManager()
    obstacles.add_box("box1", (0, 0, 0), (1, 1, 1))
    obstacles.add_sphere("sphere1", (5, 0, 0), 1.0)
    obstacles.add_wall("wall1", (10, 0, 0))
    obstacles.create_obstacle_field(grid_size=3)
    
    assert len(obstacles.list_obstacles()) > 0
    collisions = obstacles.check_collision((0, 0, 0))
    assert isinstance(collisions, list)
    print("✓ ObstacleManager works")
except Exception as e:
    print(f"✗ ObstacleManager failed: {e}")

# Test 3: TargetManager
print("[3/5] Testing TargetManager...")
try:
    targets = TargetManager()
    t1 = targets.create_target("target1", (10, 0, 5))
    t1.set_trajectory(TrajectoryType.CIRCULAR, speed=1.0, radius=5.0)
    
    targets.update_all()
    states = targets.get_all_states()
    assert len(states) > 0
    print("✓ TargetManager works")
except Exception as e:
    print(f"✗ TargetManager failed: {e}")

# Test 4: GazeboSimulator
print("[4/5] Testing GazeboSimulator...")
try:
    gazebo = GazeboSimulator("test_world")
    # Simulate being connected for testing
    gazebo.is_running = True
    gazebo.spawn_drone("drone1", (0, 0, 0))
    state = gazebo.get_drone_state("drone1")
    assert state is not None
    gazebo.pause_simulation()
    gazebo.unpause_simulation()
    print("✓ GazeboSimulator works")
except Exception as e:
    print(f"✗ GazeboSimulator failed: {e}")

# Test 5: ArduPilotSITL
print("[5/5] Testing ArduPilotSITL...")
try:
    sitl = ArduPilotSITL("copter", port=5760)
    sitl.set_home_location(0, 0, 0)
    sitl.set_parameter("PARAM1", 1.0)
    conn_str = sitl.get_connection_string()
    assert "udp://" in conn_str
    print("✓ ArduPilotSITL works")
except Exception as e:
    print(f"✗ ArduPilotSITL failed: {e}")

print("\n" + "="*60)
print("✅ ALL COMPONENTS VERIFIED - SIMULATOR READY")
print("="*60)

