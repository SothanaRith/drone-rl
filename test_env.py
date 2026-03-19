#!/usr/bin/env python3
"""
Environment Test Suite
======================
Tests for the Gymnasium drone environment.

Tests:
  - reset() functionality
  - step() functionality  
  - observation space
  - action space
  - reward calculation
  - episode termination

Usage:
  python3 test_env.py
"""

import sys
from pathlib import Path
import numpy as np
import logging

sys.path.insert(0, str(Path(__file__).parent))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from env import DroneEnv, StateBuilder, RewardCalculator


def test_env_basics():
    """Test basic environment functionality."""
    print("\n" + "="*60)
    print("TEST: Environment Basics")
    print("="*60)
    
    try:
        print("\n--- Creating Environment ---")
        env = DroneEnv(max_steps=100)
        print(f"✓ Environment created")
        print(f"  Observation space: {env.observation_space}")
        print(f"  Action space: {env.action_space}")
        
        # Test reset
        print("\n--- Testing reset() ---")
        obs, info = env.reset(seed=42)
        print(f"✓ reset() successful")
        print(f"  Observation shape: {obs.shape}")
        print(f"  Observation dtype: {obs.dtype}")
        print(f"  Observation range: [{obs.min():.2f}, {obs.max():.2f}]")
        print(f"  Target: {info['target_position']}")
        print(f"  Info keys: {list(info.keys())}")
        
        # Verify observation space
        assert env.observation_space.contains(obs), "Observation not in space!"
        print("✓ Observation valid (in space)")
        
        print("\n✅ Environment Basics test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Environment basics test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_step():
    """Test step functionality."""
    print("\n" + "="*60)
    print("TEST: Step Function")
    print("="*60)
    
    try:
        env = DroneEnv(max_steps=100)
        obs, _ = env.reset(seed=42)
        
        print("\n--- Executing steps ---")
        for i in range(5):
            # Random action in valid range
            action = env.action_space.sample()
            obs, reward, terminated, truncated, info = env.step(action)
            
            print(f"Step {i+1}:")
            print(f"  Action: [{action[0]:.2f}, {action[1]:.2f}, {action[2]:.2f}, {action[3]:.2f}]")
            print(f"  Reward: {reward:.3f}")
            print(f"  Terminated: {terminated}, Truncated: {truncated}")
            print(f"  Distance to target: {info['distance_to_target']:.2f}m")
            
            # Verify output types
            assert isinstance(obs, np.ndarray), "Observation not ndarray!"
            assert isinstance(reward, (float, np.floating)), "Reward not float!"
            assert isinstance(terminated, (bool, np.bool_)), "Terminated not bool!"
            assert isinstance(truncated, (bool, np.bool_)), "Truncated not bool!"
            
            # Verify observation in space
            assert env.observation_space.contains(obs), "Observation not in space!"
        
        print("\n✓ All step outputs valid")
        print("✅ Step Function test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Step test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_state_builder():
    """Test state builder."""
    print("\n" + "="*60)
    print("TEST: State Builder")
    print("="*60)
    
    try:
        builder = StateBuilder(observation_dim=12)
        print("✓ StateBuilder created")
        
        # Test state building
        print("\n--- Testing build_state() ---")
        obs = builder.build_state(
            drone_position=(0, 0, 0),
            drone_velocity=(1, 0, 0),
            drone_attitude=(0, 0, 0),
            target_position=(10, 10, 5),
            closest_obstacle_distance=20.0
        )
        
        print(f"✓ State built: shape={obs.shape}, dtype={obs.dtype}")
        print(f"  Range: [{obs.min():.2f}, {obs.max():.2f}]")
        
        # Test helper functions
        print("\n--- Testing helper methods ---")
        distance = builder.get_distance_to_target((0, 0, 0), (3, 4, 0))
        print(f"✓ Distance to target: {distance:.2f}m")
        
        is_at_target = builder.is_at_target((10, 10, 5), (10, 10, 5), tolerance=0.1)
        print(f"✓ At target check: {is_at_target}")
        
        # Test action normalization
        print("\n--- Testing action handling ---")
        action = np.array([0.5, -0.3, 0.8, 0.2])
        normalized = builder.normalize_action(action)
        print(f"✓ Action normalized: {normalized}")
        
        denormalized = builder.denormalize_action(normalized)
        print(f"✓ Action denormalized: {denormalized}")
        
        print("\n✅ State Builder test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"State Builder test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_reward():
    """Test reward calculation."""
    print("\n" + "="*60)
    print("TEST: Reward Calculation")
    print("="*60)
    
    try:
        calculator = RewardCalculator()
        print("✓ RewardCalculator created")
        
        # Test reward calculation
        print("\n--- Testing reward calculation ---")
        reward_dict = calculator.calculate_reward(
            drone_position=np.array([0, 0, 0]),
            target_position=np.array([10, 10, 5]),
            drone_velocity=np.array([1, 1, 0]),
            closest_obstacle_distance=20.0,
            previous_distance=15.0,
            is_collision=False,
            is_at_target=False
        )
        
        print(f"✓ Reward calculated")
        print(f"  Total reward: {reward_dict['total']:.3f}")
        print(f"  Breakdown:")
        for key, value in reward_dict.items():
            if key != 'total':
                print(f"    {key}: {value:.3f}")
        
        # Test collision penalty
        print("\n--- Testing collision penalty ---")
        reward_dict_collision = calculator.calculate_reward(
            drone_position=np.array([0, 0, 0]),
            target_position=np.array([10, 10, 5]),
            drone_velocity=np.array([0, 0, 0]),
            closest_obstacle_distance=1.0,
            previous_distance=None,
            is_collision=True,
            is_at_target=False
        )
        print(f"✓ Collision reward: {reward_dict_collision['total']:.3f}")
        assert reward_dict_collision['total'] < 0, "Collision reward should be negative!"
        
        # Test goal reward
        print("\n--- Testing goal reward ---")
        calculator.reset()
        reward_dict_goal = calculator.calculate_reward(
            drone_position=np.array([10, 10, 5]),
            target_position=np.array([10, 10, 5]),
            drone_velocity=np.array([0, 0, 0]),
            closest_obstacle_distance=50.0,
            previous_distance=None,
            is_collision=False,
            is_at_target=True
        )
        print(f"✓ Goal reward: {reward_dict_goal['total']:.3f}")
        assert reward_dict_goal['total'] > 0, "Goal reward should be positive!"
        
        print("\n✅ Reward Calculation test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Reward test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_episode():
    """Test complete episode."""
    print("\n" + "="*60)
    print("TEST: Complete Episode")
    print("="*60)
    
    try:
        env = DroneEnv(max_steps=50)
        obs, _ = env.reset(seed=42)
        
        print("✓ Episode started")
        
        print("\n--- Running episode ---")
        total_reward = 0.0
        for step in range(50):
            action = env.action_space.sample()
            obs, reward, terminated, truncated, info = env.step(action)
            total_reward += reward
            
            if step % 10 == 0:
                print(f"  Step {step}: reward={reward:.3f}, "
                      f"distance={info['distance_to_target']:.2f}m, "
                      f"collision={info['is_collision']}")
            
            if terminated or truncated:
                print(f"  Episode ended at step {step}")
                print(f"    Terminated: {terminated} (reached target/collision/out of bounds)")
                print(f"    Truncated: {truncated} (max steps reached)")
                break
        
        print(f"\n✓ Episode complete")
        print(f"  Total steps: {env.step_count}")
        print(f"  Total reward: {total_reward:.3f}")
        print(f"  Final distance: {info['distance_to_target']:.2f}m")
        
        print("\n✅ Complete Episode test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Episode test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*70)
    print(" "*20 + "ENVIRONMENT TEST SUITE")
    print("="*70)
    
    tests = [
        ("Environment Basics", test_env_basics),
        ("Step Function", test_step),
        ("State Builder", test_state_builder),
        ("Reward Calculation", test_reward),
        ("Complete Episode", test_episode),
    ]
    
    results = {}
    for name, test_func in tests:
        results[name] = test_func()
    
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

