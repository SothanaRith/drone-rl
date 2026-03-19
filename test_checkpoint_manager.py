#!/usr/bin/env python3
"""
Checkpoint Manager Test Suite
=============================
Tests for research-lab level model save/load system.

Tests:
  - Directory structure creation
  - Save latest checkpoint
  - Save best checkpoint (reward improvement gating)
  - Save archive at interval
  - NaN reward rejection → quarantine
  - NaN weights rejection → quarantine
  - Load latest / best / archive
  - get_status() structure
  - State persistence across restarts

Usage:
  python3 test_checkpoint_manager.py
"""

import sys
import math
import json
import shutil
import tempfile
import numpy as np
import torch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from policy import PPOAgent
from models.checkpoint_manager import CheckpointManager


def test_directory_creation():
    """Test that all 5 subdirectories are created."""
    print("\n" + "=" * 60)
    print("TEST: Directory Creation")
    print("=" * 60)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            models_dir = Path(tmpdir) / "models"
            mgr = CheckpointManager(models_dir=str(models_dir))

            for sub in ['latest', 'best', 'archive', 'metadata', 'failed']:
                path = models_dir / sub
                assert path.is_dir(), f"Missing directory: {sub}"
                print(f"  ✓ {sub}/")

        print("\n✅ Directory Creation test PASSED")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback; traceback.print_exc()
        return False


def test_save_latest():
    """Test save latest checkpoint + metadata."""
    print("\n" + "=" * 60)
    print("TEST: Save Latest Checkpoint")
    print("=" * 60)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = CheckpointManager(models_dir=tmpdir, save_interval=5)
            agent = PPOAgent(state_dim=12, action_dim=4)
            metrics = {'reward': 5.0, 'collision_rate': 0.1, 'learning_rate': 3e-4}

            # Episode 3 — not at interval, should skip
            result = mgr.save_latest(agent, episode=3, metrics=metrics)
            assert not result, "Should skip non-interval episode"
            print("  ✓ Skipped episode 3 (not at interval)")

            # Episode 5 — at interval, should save
            result = mgr.save_latest(agent, episode=5, metrics=metrics)
            assert result, "Should save at interval"
            print("  ✓ Saved at episode 5")

            # Verify file exists
            cp = Path(tmpdir) / 'latest' / 'checkpoint_latest.pt'
            assert cp.exists(), "Checkpoint file not found"
            print(f"  ✓ File exists: {cp.name}")

            # Verify metadata
            meta_path = Path(tmpdir) / 'metadata' / 'latest.json'
            assert meta_path.exists(), "Metadata file not found"
            with open(meta_path) as f:
                meta = json.load(f)
            assert meta['episode'] == 5
            assert meta['reward'] == 5.0
            print(f"  ✓ Metadata correct: episode={meta['episode']}, reward={meta['reward']}")

        print("\n✅ Save Latest test PASSED")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback; traceback.print_exc()
        return False


def test_save_best():
    """Test best checkpoint saves only when reward improves."""
    print("\n" + "=" * 60)
    print("TEST: Save Best Checkpoint")
    print("=" * 60)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = CheckpointManager(models_dir=tmpdir)
            agent = PPOAgent(state_dim=12, action_dim=4)

            # First save — should succeed (any reward beats -inf)
            result = mgr.save_best(agent, episode=1, metrics={'reward': 2.0})
            assert result, "First save should always succeed"
            print("  ✓ First best saved (reward=2.0)")

            # Lower reward — should skip
            result = mgr.save_best(agent, episode=2, metrics={'reward': 1.0})
            assert not result, "Should skip lower reward"
            print("  ✓ Skipped lower reward (reward=1.0)")

            # Higher reward — should save
            result = mgr.save_best(agent, episode=3, metrics={'reward': 5.0})
            assert result, "Should save improved reward"
            print("  ✓ New best saved (reward=5.0)")

            assert mgr.best_reward == 5.0
            assert mgr.best_episode == 3
            print(f"  ✓ best_reward={mgr.best_reward}, best_episode={mgr.best_episode}")

        print("\n✅ Save Best test PASSED")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback; traceback.print_exc()
        return False


def test_save_archive():
    """Test archive at fixed interval."""
    print("\n" + "=" * 60)
    print("TEST: Save Archive")
    print("=" * 60)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = CheckpointManager(models_dir=tmpdir, archive_interval=100)
            agent = PPOAgent(state_dim=12, action_dim=4)
            metrics = {'reward': 3.0, 'collision_rate': 0.05, 'learning_rate': 3e-4}

            # Episode 50 — not at interval
            result = mgr.save_archive(agent, episode=50, metrics=metrics)
            assert not result
            print("  ✓ Skipped episode 50")

            # Episode 100 — at interval
            result = mgr.save_archive(agent, episode=100, metrics=metrics)
            assert result
            print("  ✓ Archived at episode 100")

            cp = Path(tmpdir) / 'archive' / 'checkpoint_ep100.pt'
            assert cp.exists()
            print(f"  ✓ File: {cp.name}")

            assert len(mgr.archive_history) == 1
            assert mgr.archive_history[0]['episode'] == 100
            print(f"  ✓ Archive history updated")

        print("\n✅ Save Archive test PASSED")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback; traceback.print_exc()
        return False


def test_validation_nan_reward():
    """Test NaN reward → quarantine."""
    print("\n" + "=" * 60)
    print("TEST: Validation — NaN Reward")
    print("=" * 60)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = CheckpointManager(models_dir=tmpdir, save_interval=1)
            agent = PPOAgent(state_dim=12, action_dim=4)

            result = mgr.save_latest(agent, episode=1, metrics={'reward': float('nan')})
            assert not result, "NaN reward should be rejected"
            print("  ✓ NaN reward rejected")

            # Check quarantine
            failed_dir = Path(tmpdir) / 'failed'
            failed_files = list(failed_dir.glob('*.pt'))
            assert len(failed_files) == 1, f"Expected 1 failed file, got {len(failed_files)}"
            print(f"  ✓ Quarantined: {failed_files[0].name}")

            meta_files = list(failed_dir.glob('*.json'))
            assert len(meta_files) == 1
            with open(meta_files[0]) as f:
                meta = json.load(f)
            assert 'NaN' in meta['reason'] or 'Invalid' in meta['reason']
            print(f"  ✓ Failure reason: {meta['reason']}")

        print("\n✅ NaN Reward Validation test PASSED")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback; traceback.print_exc()
        return False


def test_validation_nan_weights():
    """Test NaN weights → quarantine."""
    print("\n" + "=" * 60)
    print("TEST: Validation — NaN Weights")
    print("=" * 60)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = CheckpointManager(models_dir=tmpdir, save_interval=1)
            agent = PPOAgent(state_dim=12, action_dim=4)

            # Inject NaN into weights
            with torch.no_grad():
                for param in agent.network.parameters():
                    param.fill_(float('nan'))
                    break  # Corrupt just one tensor

            result = mgr.save_latest(agent, episode=1, metrics={'reward': 5.0})
            assert not result, "NaN weights should be rejected"
            print("  ✓ NaN weights rejected")

            failed_files = list((Path(tmpdir) / 'failed').glob('*.pt'))
            assert len(failed_files) == 1
            print(f"  ✓ Quarantined: {failed_files[0].name}")

        print("\n✅ NaN Weights Validation test PASSED")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback; traceback.print_exc()
        return False


def test_load_latest_best_archive():
    """Test load latest, best, and archive."""
    print("\n" + "=" * 60)
    print("TEST: Load Latest / Best / Archive")
    print("=" * 60)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = CheckpointManager(models_dir=tmpdir, save_interval=1, archive_interval=100)
            agent = PPOAgent(state_dim=12, action_dim=4)

            # Reference output before save
            test_state = np.random.randn(12).astype(np.float32)
            action_before, _ = agent.select_action(test_state)

            # Save all types
            metrics = {'reward': 7.0, 'collision_rate': 0.02, 'learning_rate': 3e-4}
            mgr.save_latest(agent, episode=1, metrics=metrics)
            mgr.save_best(agent, episode=1, metrics=metrics)
            mgr.save_archive(agent, episode=100, metrics=metrics)

            # Create fresh agent, load latest
            agent2 = PPOAgent(state_dim=12, action_dim=4)
            meta = mgr.load_latest(agent2)
            assert meta['episode'] == 1
            print(f"  ✓ load_latest: episode={meta['episode']}")

            # Load best
            agent3 = PPOAgent(state_dim=12, action_dim=4)
            meta = mgr.load_best(agent3)
            assert meta['reward'] == 7.0
            print(f"  ✓ load_best: reward={meta['reward']}")

            # Load archive
            agent4 = PPOAgent(state_dim=12, action_dim=4)
            meta = mgr.load_archive(agent4, episode=100)
            assert meta['episode'] == 100
            print(f"  ✓ load_archive(100): episode={meta['episode']}")

            # FileNotFoundError for missing archive
            try:
                mgr.load_archive(agent4, episode=999)
                assert False, "Should raise FileNotFoundError"
            except FileNotFoundError:
                print("  ✓ FileNotFoundError for missing archive")

        print("\n✅ Load test PASSED")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback; traceback.print_exc()
        return False


def test_get_status():
    """Test get_status() returns correct structure."""
    print("\n" + "=" * 60)
    print("TEST: get_status()")
    print("=" * 60)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = CheckpointManager(models_dir=tmpdir, save_interval=1, archive_interval=100)
            agent = PPOAgent(state_dim=12, action_dim=4)

            # Save some checkpoints
            mgr.save_latest(agent, 1, {'reward': 3.0})
            mgr.save_best(agent, 1, {'reward': 3.0})
            mgr.save_archive(agent, 100, {'reward': 5.0})

            status = mgr.get_status()

            assert 'loaded_model' in status
            assert 'best_model' in status
            assert 'archive_history' in status
            assert 'last_stable_checkpoint' in status
            print(f"  ✓ All required keys present")

            assert status['best_model']['reward'] == 3.0
            print(f"  ✓ best_model.reward = {status['best_model']['reward']}")

            assert len(status['archive_history']) == 1
            assert status['archive_history'][0]['episode'] == 100
            print(f"  ✓ archive_history = {len(status['archive_history'])} entries")

            assert status['last_stable_checkpoint']['filename'] is not None
            print(f"  ✓ last_stable = {status['last_stable_checkpoint']['filename']}")

        print("\n✅ get_status() test PASSED")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback; traceback.print_exc()
        return False


def test_state_persistence():
    """Test state persists across CheckpointManager restarts."""
    print("\n" + "=" * 60)
    print("TEST: State Persistence")
    print("=" * 60)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            # First instance
            mgr1 = CheckpointManager(models_dir=tmpdir, save_interval=1, archive_interval=100)
            agent = PPOAgent(state_dim=12, action_dim=4)
            mgr1.save_best(agent, 10, {'reward': 8.5})
            mgr1.save_archive(agent, 100, {'reward': 6.0})

            # Second instance — should restore state
            mgr2 = CheckpointManager(models_dir=tmpdir, save_interval=1, archive_interval=100)

            assert mgr2.best_reward == 8.5
            assert mgr2.best_episode == 10
            assert len(mgr2.archive_history) == 1
            print(f"  ✓ best_reward restored: {mgr2.best_reward}")
            print(f"  ✓ best_episode restored: {mgr2.best_episode}")
            print(f"  ✓ archive_history restored: {len(mgr2.archive_history)} entries")

            # Lower reward should still be rejected
            result = mgr2.save_best(agent, 11, {'reward': 5.0})
            assert not result
            print("  ✓ Best gating still works after restart")

        print("\n✅ State Persistence test PASSED")
        return True
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback; traceback.print_exc()
        return False


def run_all_tests():
    """Run all checkpoint manager tests."""
    print("\n" + "=" * 70)
    print(" " * 15 + "CHECKPOINT MANAGER TEST SUITE")
    print("=" * 70)

    tests = [
        ("Directory Creation", test_directory_creation),
        ("Save Latest", test_save_latest),
        ("Save Best", test_save_best),
        ("Save Archive", test_save_archive),
        ("NaN Reward Validation", test_validation_nan_reward),
        ("NaN Weights Validation", test_validation_nan_weights),
        ("Load Latest/Best/Archive", test_load_latest_best_archive),
        ("get_status()", test_get_status),
        ("State Persistence", test_state_persistence),
    ]

    results = {}
    for name, test_func in tests:
        results[name] = test_func()

    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{name:.<50} {status}")

    print("-" * 70)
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
