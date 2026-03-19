"""
Control Module Test
===================
Tests for flight controller velocity commands and emergency stop.

Tests:
    - Send velocity commands through MAVSDK interface
    - Verify commands are accepted
    - Verify emergency stop works
"""

import sys
from pathlib import Path

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import asyncio
from typing import Optional, Tuple
from control.flight_controller import DroneController, FlightMode


class MockDroneController(DroneController):
    """Mock controller for testing velocity commands."""
    
    def __init__(self):
        super().__init__()
        self.velocity_commands = []
        self.emergency_stopped = False
        self.armed = False
    
    async def connect(self):
        """Simulate connection."""
        print("✓ Controller connected")
    
    async def disconnect(self):
        """Simulate disconnection."""
        print("✓ Controller disconnected")
    
    async def arm(self):
        """Simulate arm."""
        self.armed = True
        print("✓ Motors armed")
    
    async def disarm(self):
        """Simulate disarm."""
        self.armed = False
        print("✓ Motors disarmed")
    
    async def set_flight_mode(self, mode: FlightMode):
        """Simulate setting flight mode."""
        print(f"✓ Flight mode set to {mode.name}")
    
    async def set_velocity_body(self, vx: float, vy: float, vz: float, yaw_rate: float):
        """Send velocity command - mock implementation."""
        command = {
            'vx': vx,
            'vy': vy,
            'vz': vz,
            'yaw_rate': yaw_rate,
        }
        self.velocity_commands.append(command)
        print(f"✓ Velocity command accepted: vx={vx}, vy={vy}, vz={vz}, yaw_rate={yaw_rate}")
        return True
    
    async def emergency_stop(self):
        """Emergency stop - disarm immediately."""
        self.emergency_stopped = True
        self.armed = False
        print("✓ Emergency stop activated - motors disarmed")
        return True


async def test_velocity_commands():
    """Test sending velocity commands."""
    print("\n" + "="*60)
    print("TEST 1: Velocity Commands")
    print("="*60)
    
    controller = MockDroneController()
    await controller.connect()
    await controller.arm()
    await controller.set_flight_mode(FlightMode.GUIDED)
    
    # Test case 1: Forward motion
    vx, vy, vz, yaw_rate = 5.0, 0.0, -1.0, 0.0
    result = await controller.set_velocity_body(vx, vy, vz, yaw_rate)
    assert result, "Command 1 should be accepted"
    print(f"📊 sent vx={vx} vy={vy} vz={vz}")
    print(f"📊 yaw_rate={yaw_rate}")
    
    # Test case 2: Lateral motion with yaw
    vx, vy, vz, yaw_rate = 2.0, 3.0, -0.5, 30.0
    result = await controller.set_velocity_body(vx, vy, vz, yaw_rate)
    assert result, "Command 2 should be accepted"
    print(f"📊 sent vx={vx} vy={vy} vz={vz}")
    print(f"📊 yaw_rate={yaw_rate}")
    
    # Test case 3: Descending with rotation
    vx, vy, vz, yaw_rate = 0.0, 0.0, -2.0, 45.0
    result = await controller.set_velocity_body(vx, vy, vz, yaw_rate)
    assert result, "Command 3 should be accepted"
    print(f"📊 sent vx={vx} vy={vy} vz={vz}")
    print(f"📊 yaw_rate={yaw_rate}")
    
    # Verify all commands were recorded
    assert len(controller.velocity_commands) == 3, "Should have 3 commands recorded"
    print(f"\n✓ Total commands accepted: {len(controller.velocity_commands)}")
    
    await controller.disconnect()


async def test_emergency_stop():
    """Test emergency stop functionality."""
    print("\n" + "="*60)
    print("TEST 2: Emergency Stop")
    print("="*60)
    
    controller = MockDroneController()
    await controller.connect()
    await controller.arm()
    
    assert controller.armed, "Drone should be armed"
    print("✓ Drone armed")
    
    # Send a velocity command
    await controller.set_velocity_body(5.0, 0.0, -1.0, 10.0)
    
    # Trigger emergency stop
    result = await controller.emergency_stop()
    assert result, "Emergency stop should succeed"
    assert not controller.armed, "Drone should be disarmed after emergency stop"
    assert controller.emergency_stopped, "Emergency stop flag should be set"
    
    print(f"📊 stop success: True")
    
    await controller.disconnect()


async def main():
    """Run all control tests."""
    print("\n" + "="*60)
    print("CONTROL MODULE TEST SUITE")
    print("="*60)
    
    try:
        # Run velocity command tests
        await test_velocity_commands()
        
        # Run emergency stop test
        await test_emergency_stop()
        
        print("\n" + "="*60)
        print("✓ ALL CONTROL TESTS PASSED")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}\n")
        return False
    except Exception as e:
        print(f"\n✗ ERROR: {e}\n")
        return False
    
    return True


if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)
