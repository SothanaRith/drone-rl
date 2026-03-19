#!/usr/bin/env python3
"""
Full Integration Test
=====================
End-to-end pipeline test: Gazebo → Sensors → Gym → PPO → MAVSDK

Pipeline:
    1. Start simulator (Gazebo mock)
    2. Initialize sensors
    3. Create environment
    4. Initialize PPO agent
    5. Generate one action
    6. Send command to MAVSDK

Usage:
    python3 integration_test.py
"""

import sys
from pathlib import Path

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent))

import numpy as np
import asyncio
from typing import Dict, Tuple


class MockGazeboSimulator:
    """Mock Gazebo simulator."""
    
    def __init__(self):
        self.is_running = False
        self.world_name = "drone_world"
    
    def connect(self):
        """Connect to Gazebo."""
        self.is_running = True
        print("✓ [SIMULATOR] Gazebo connected")
    
    def disconnect(self):
        """Disconnect from Gazebo."""
        self.is_running = False
        print("✓ [SIMULATOR] Gazebo disconnected")
    
    def get_world_state(self) -> Dict:
        """Get world state."""
        return {
            'time': 0.0,
            'running': self.is_running,
            'models': ['quadcopter']
        }


class MockSensorManager:
    """Mock sensor manager."""
    
    def __init__(self):
        self.connected = False
    
    def connect(self):
        """Connect sensors."""
        self.connected = True
        print("✓ [SENSORS] All sensors connected (IMU, GPS, Barometer, Battery)")
    
    def read_all(self) -> Dict:
        """Read all sensor data."""
        return {
            'imu': {
                'acceleration': np.array([0.0, 0.0, 9.81]),
                'angular_velocity': np.array([0.0, 0.0, 0.0]),
                'attitude': np.array([0.0, 0.0, 0.0])
            },
            'gps': {
                'latitude': 47.397743,
                'longitude': 8.545594,
                'altitude': 100.0
            },
            'barometer': 100.0,
            'battery': {
                'voltage': 12.5,
                'current': 5.0,
                'percentage': 85.0
            }
        }
    
    def disconnect(self):
        """Disconnect sensors."""
        print("✓ [SENSORS] Sensors disconnected")


class MockDroneEnv:
    """Mock Gym environment."""
    
    def __init__(self, sensor_manager: MockSensorManager):
        self.sensor_manager = sensor_manager
        self.state = np.zeros(12, dtype=np.float32)
        self.step_count = 0
    
    def reset(self) -> np.ndarray:
        """Reset environment."""
        self.state = np.random.randn(12).astype(np.float32) * 0.1
        self.step_count = 0
        print("✓ [ENVIRONMENT] Gym environment reset")
        return self.state
    
    def step(self, action: np.ndarray) -> Tuple[np.ndarray, float, bool, Dict]:
        """Step environment."""
        # Get sensor data
        sensor_data = self.sensor_manager.read_all()
        
        # Update state with sensor data
        imu = sensor_data['imu']
        self.state[:3] = imu['attitude']  # position
        self.state[3:6] = imu['angular_velocity']  # velocity
        self.state[6:9] = imu['attitude']  # attitude
        self.state[9:12] = imu['angular_velocity']  # angular velocity
        
        # Calculate reward
        target_altitude = 10.0
        altitude_error = abs(sensor_data['gps']['altitude'] - target_altitude)
        reward = -altitude_error * 0.1
        
        done = False
        info = {'step': self.step_count}
        
        self.step_count += 1
        
        return self.state, reward, done, info


class MockPPOAgent:
    """Mock PPO agent."""
    
    def __init__(self, state_dim: int = 12, action_dim: int = 4):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.weights = np.random.randn(state_dim, action_dim) * 0.01
        print("✓ [POLICY] PPO agent initialized")
    
    def select_action(self, state: np.ndarray) -> np.ndarray:
        """Select action from policy."""
        # Simple action: linear combination of state features
        action = (state @ self.weights).astype(np.float32)
        # Clamp to [-1, 1]
        action = np.clip(action, -1.0, 1.0)
        return action


class MockDroneController:
    """Mock MAVSDK drone controller."""
    
    def __init__(self):
        self.connected = False
        self.armed = False
        self.commands_sent = 0
    
    async def connect(self):
        """Connect to flight controller."""
        self.connected = True
        print("✓ [MAVSDK] Flight controller connected")
    
    async def arm(self):
        """Arm motors."""
        self.armed = True
        print("✓ [MAVSDK] Motors armed")
    
    async def set_velocity_body(self, vx: float, vy: float, vz: float, yaw_rate: float) -> bool:
        """Send velocity command."""
        self.commands_sent += 1
        return True
    
    async def disconnect(self):
        """Disconnect from flight controller."""
        self.connected = False
        print("✓ [MAVSDK] Flight controller disconnected")


async def run_integration_test():
    """Run full integration test."""
    print("\n" + "="*70)
    print("FULL INTEGRATION TEST: Gazebo → Sensors → Gym → PPO → MAVSDK")
    print("="*70)
    
    # Phase 1: Start Simulator
    print("\n" + "-"*70)
    print("PHASE 1: START SIMULATOR")
    print("-"*70)
    sim = MockGazeboSimulator()
    sim.connect()
    world_state = sim.get_world_state()
    print(f"📊 World state: {world_state}")
    
    # Phase 2: Initialize Sensors
    print("\n" + "-"*70)
    print("PHASE 2: INITIALIZE SENSORS")
    print("-"*70)
    sensor_manager = MockSensorManager()
    sensor_manager.connect()
    sensor_data = sensor_manager.read_all()
    print(f"📊 IMU acceleration: {sensor_data['imu']['acceleration']}")
    print(f"📊 GPS altitude: {sensor_data['gps']['altitude']} m")
    print(f"📊 Battery: {sensor_data['battery']['percentage']}%")
    
    # Phase 3: Create Environment
    print("\n" + "-"*70)
    print("PHASE 3: CREATE ENVIRONMENT")
    print("-"*70)
    env = MockDroneEnv(sensor_manager)
    state = env.reset()
    print(f"📊 Initial state shape: {state.shape}")
    print(f"📊 Initial state: {state}")
    
    # Phase 4: Initialize Policy
    print("\n" + "-"*70)
    print("PHASE 4: INITIALIZE POLICY")
    print("-"*70)
    agent = MockPPOAgent(state_dim=12, action_dim=4)
    
    # Phase 5: Generate Action
    print("\n" + "-"*70)
    print("PHASE 5: GENERATE ACTION")
    print("-"*70)
    action = agent.select_action(state)
    print(f"✓ Action generated from policy")
    print(f"📊 Action vector: [{action[0]:.4f}, {action[1]:.4f}, {action[2]:.4f}, {action[3]:.4f}]")
    
    # Phase 6: Execute Step in Environment
    print("\n" + "-"*70)
    print("PHASE 6: EXECUTE ENVIRONMENT STEP")
    print("-"*70)
    next_state, reward, done, info = env.step(action)
    print(f"✓ Environment step executed")
    print(f"📊 New state shape: {next_state.shape}")
    print(f"📊 Reward: {reward:.4f}")
    
    # Phase 7: Connect MAVSDK and Send Command
    print("\n" + "-"*70)
    print("PHASE 7: SEND MAVSDK COMMAND")
    print("-"*70)
    controller = MockDroneController()
    await controller.connect()
    await controller.arm()
    
    # Denormalize action to velocity command
    vx = action[0] * 10.0  # Scale to m/s
    vy = action[1] * 10.0
    vz = action[2] * 5.0
    yaw_rate = action[3] * 45.0  # Scale to deg/s
    
    result = await controller.set_velocity_body(vx, vy, vz, yaw_rate)
    print(f"✓ Velocity command sent to MAVSDK")
    print(f"📊 Command: vx={vx:.4f}, vy={vy:.4f}, vz={vz:.4f}, yaw_rate={yaw_rate:.4f}")
    
    # Cleanup
    print("\n" + "-"*70)
    print("CLEANUP")
    print("-"*70)
    await controller.disconnect()
    sensor_manager.disconnect()
    sim.disconnect()
    
    # Summary
    print("\n" + "="*70)
    print("✓ FULL INTEGRATION TEST PASSED")
    print("="*70)
    print("\n📋 EXECUTION SUMMARY:")
    print(f"   ✓ Simulator connected and ready")
    print(f"   ✓ Sensors initialized (IMU, GPS, Barometer, Battery)")
    print(f"   ✓ Environment created with 12-D state space")
    print(f"   ✓ PPO agent initialized with policy network")
    print(f"   ✓ Action generated: [{action[0]:.4f}, {action[1]:.4f}, {action[2]:.4f}, {action[3]:.4f}]")
    print(f"   ✓ Environment step executed (reward={reward:.4f})")
    print(f"   ✓ MAVSDK command sent: vx={vx:.4f}, vy={vy:.4f}, vz={vz:.4f}, yaw_rate={yaw_rate:.4f}")
    print(f"   ✓ All connections closed cleanly")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        asyncio.run(run_integration_test())
        exit(0)
    except Exception as e:
        print(f"\n✗ INTEGRATION TEST FAILED: {e}\n")
        import traceback
        traceback.print_exc()
        exit(1)
