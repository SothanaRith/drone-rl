#!/usr/bin/env python3
"""
Control Test Suite
==================
Tests for flight controller and command conversion.

Tests:
  - Velocity command conversion
  - Action denormalization
  - Speed clamping
  - Safety limits
  - Emergency stop
  - Command tracking

Usage:
  python3 test_control.py
"""

import sys
from pathlib import Path
import numpy as np
import logging
import asyncio

sys.path.insert(0, str(Path(__file__).parent))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from control import FlightController


def test_initialization():
    """Test flight controller initialization."""
    print("\n" + "="*60)
    print("TEST: Flight Controller Initialization")
    print("="*60)
    
    try:
        print("\n--- Creating Flight Controller ---")
        fc = FlightController(
            max_velocity=5.0,
            max_yaw_rate=1.57
        )
        print("✓ Flight controller created")
        print(f"  Max velocity: {fc.max_velocity} m/s")
        print(f"  Max yaw rate: {fc.max_yaw_rate} rad/s")
        
        # Check initial state
        print("\n--- Initial State ---")
        info = fc.get_info()
        print(f"✓ Armed: {info['is_armed']}")
        print(f"✓ Connected: {info['is_connected']}")
        print(f"✓ Emergency Stop: {info['emergency_stop']}")
        
        print("\n✅ Initialization test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Initialization test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_action_conversion():
    """Test action denormalization."""
    print("\n" + "="*60)
    print("TEST: Action Conversion")
    print("="*60)
    
    try:
        fc = FlightController(max_velocity=5.0, max_yaw_rate=1.57)
        
        print("\n--- Test Case 1: Zero Action ---")
        action = np.array([0.0, 0.0, 0.0, 0.0])
        command = fc._denormalize_action(action)
        print(f"✓ Action {action} → vx={command.vx:.2f}, vy={command.vy:.2f}, "
              f"vz={command.vz:.2f}, yaw={command.yaw_rate:.2f}")
        assert command.vx == 0.0 and command.vy == 0.0
        
        print("\n--- Test Case 2: Maximum Action ---")
        action = np.array([1.0, 1.0, 1.0, 1.0])
        command = fc._denormalize_action(action)
        print(f"✓ Action {action} → vx={command.vx:.2f}, vy={command.vy:.2f}, "
              f"vz={command.vz:.2f}, yaw={command.yaw_rate:.2f}")
        assert abs(command.vx - 5.0) < 0.01
        assert abs(command.yaw_rate - 1.57) < 0.01
        
        print("\n--- Test Case 3: Negative Action ---")
        action = np.array([-0.5, -0.5, -0.5, -0.5])
        command = fc._denormalize_action(action)
        print(f"✓ Action {action} → vx={command.vx:.2f}, vy={command.vy:.2f}, "
              f"vz={command.vz:.2f}, yaw={command.yaw_rate:.2f}")
        assert command.vx < 0 and command.vy < 0
        
        print("\n--- Test Case 4: Mixed Action ---")
        action = np.array([0.5, -0.3, 0.8, 0.1])
        command = fc._denormalize_action(action)
        print(f"✓ Action {action} → vx={command.vx:.2f}, vy={command.vy:.2f}, "
              f"vz={command.vz:.2f}, yaw={command.yaw_rate:.2f}")
        
        print("\n✅ Action Conversion test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Action conversion test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_speed_clamping():
    """Test velocity clamping."""
    print("\n" + "="*60)
    print("TEST: Speed Clamping")
    print("="*60)
    
    try:
        fc = FlightController(max_velocity=5.0, max_yaw_rate=1.57)
        
        print("\n--- Test Case 1: Within Limits ---")
        from control.flight_controller import VelocityCommand
        command = VelocityCommand(vx=2.0, vy=2.0, vz=1.0, yaw_rate=0.5)
        clamped = fc._clamp_velocity(command)
        print(f"✓ Original: vx={command.vx}, vy={command.vy}, vz={command.vz}")
        print(f"✓ Clamped:  vx={clamped.vx:.2f}, vy={clamped.vy:.2f}, vz={clamped.vz:.2f}")
        assert clamped.vx == 2.0  # Should not change
        
        print("\n--- Test Case 2: Exceeds Max Velocity ---")
        command = VelocityCommand(vx=10.0, vy=10.0, vz=10.0, yaw_rate=0.5)
        clamped = fc._clamp_velocity(command)
        print(f"✓ Original: vx={command.vx}, vy={command.vy}, vz={command.vz}")
        print(f"✓ Clamped:  vx={clamped.vx:.2f}, vy={clamped.vy:.2f}, vz={clamped.vz:.2f}")
        print(f"  Clamped speed: {np.sqrt(clamped.vx**2 + clamped.vy**2 + clamped.vz**2):.2f} m/s")
        assert np.sqrt(clamped.vx**2 + clamped.vy**2 + clamped.vz**2) <= 5.0 * np.sqrt(3)
        
        print("\n--- Test Case 3: Exceeds Max Yaw ---")
        command = VelocityCommand(vx=1.0, vy=1.0, vz=1.0, yaw_rate=10.0)
        clamped = fc._clamp_velocity(command)
        print(f"✓ Original yaw: {command.yaw_rate}")
        print(f"✓ Clamped yaw:  {clamped.yaw_rate:.2f}")
        assert abs(clamped.yaw_rate) <= 1.57
        
        print("\n✅ Speed Clamping test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Speed clamping test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_commands():
    """Test command sending."""
    print("\n" + "="*60)
    print("TEST: Command Sending")
    print("="*60)
    
    try:
        fc = FlightController(max_velocity=5.0, max_yaw_rate=1.57)
        
        # Connect
        print("\n--- Connecting ---")
        connected = await fc.connect()
        print(f"✓ Connected: {connected}")
        
        # Arm
        print("\n--- Arming ---")
        armed = await fc.arm()
        print(f"✓ Armed: {armed}")
        assert fc.is_armed
        
        # Send velocity command
        print("\n--- Sending Velocity Command ---")
        action = np.array([0.5, 0.0, -0.3, 0.1])
        result = await fc.send_velocity_command(action)
        print(f"✓ Command sent: {result}")
        
        info = fc.get_command_info()
        print(f"  Last command: vx={info['vx']:.2f}, vy={info['vy']:.2f}, "
              f"vz={info['vz']:.2f}, yaw={info['yaw_rate']:.2f}")
        print(f"  Speed: {info['speed']:.2f} m/s")
        
        # Send multiple commands
        print("\n--- Sending Multiple Commands ---")
        for i in range(3):
            action = np.random.uniform(-1, 1, 4)
            await fc.send_velocity_command(action)
        
        print(f"✓ Total commands sent: {fc.command_count}")
        
        # Disarm
        print("\n--- Disarming ---")
        disarmed = await fc.disarm()
        print(f"✓ Disarmed: {disarmed}")
        assert not fc.is_armed
        
        print("\n✅ Command Sending test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Command sending test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_emergency_stop():
    """Test emergency stop."""
    print("\n" + "="*60)
    print("TEST: Emergency Stop")
    print("="*60)
    
    try:
        fc = FlightController()
        await fc.connect()
        await fc.arm()
        
        print("\n--- Activating Emergency Stop ---")
        result = await fc.emergency_stop()
        print(f"✓ Emergency stop activated: {result}")
        assert fc.emergency_stop_active
        
        info = fc.get_info()
        print(f"✓ Emergency stop active: {info['emergency_stop']}")
        
        # Try sending command with emergency stop active
        print("\n--- Sending Command with Emergency Stop Active ---")
        action = np.array([0.5, 0.5, 0.5, 0.5])
        await fc.send_velocity_command(action)
        
        info = fc.get_command_info()
        print(f"✓ Command should be zero:")
        print(f"  vx={info['vx']:.2f}, vy={info['vy']:.2f}, "
              f"vz={info['vz']:.2f}, yaw={info['yaw_rate']:.2f}")
        
        # Reset emergency stop
        print("\n--- Resetting Emergency Stop ---")
        reset = await fc.reset_emergency_stop()
        print(f"✓ Emergency stop reset: {reset}")
        assert not fc.emergency_stop_active
        
        print("\n✅ Emergency Stop test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Emergency stop test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def run_async_tests():
    """Run async tests."""
    results = {}
    
    results["Command Sending"] = await test_commands()
    results["Emergency Stop"] = await test_emergency_stop()
    
    return results


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*70)
    print(" "*20 + "CONTROL MODULE TEST SUITE")
    print("="*70)
    
    sync_tests = [
        ("Flight Controller Initialization", test_initialization),
        ("Action Conversion", test_action_conversion),
        ("Speed Clamping", test_speed_clamping),
    ]
    
    results = {}
    for name, test_func in sync_tests:
        results[name] = test_func()
    
    # Run async tests
    try:
        async_results = asyncio.run(run_async_tests())
        results.update(async_results)
    except Exception as e:
        logger.error(f"Async tests failed: {e}")
        results["Command Sending"] = False
        results["Emergency Stop"] = False
    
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


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

