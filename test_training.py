#!/usr/bin/env python3
"""
Training Test Suite
===================
Tests for PPO training loop and metrics.

Tests:
  - Metrics tracking
  - Episode collection
  - Checkpoint saving
  - Training loop integration
  - Evaluation

Usage:
  python3 test_training.py
"""

import sys
from pathlib import Path
import numpy as np
import logging
import tempfile
import json

sys.path.insert(0, str(Path(__file__).parent))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from training import train_agent
from training.train import TrainingMetrics, evaluate_agent
from env import DroneEnv
from policy import PPOAgent


def test_metrics():
    """Test metrics tracking."""
    print("\n" + "="*60)
    print("TEST: Metrics Tracking")
    print("="*60)
    
    try:
        print("\n--- Creating Metrics Tracker ---")
        metrics = TrainingMetrics(window_size=5)
        print("✓ Metrics tracker created")
        
        print("\n--- Adding Episode Data ---")
        for i in range(3):
            metrics.add_episode(reward=10.0 + i, length=100 + i*10)
        print(f"✓ Added 3 episodes")
        
        avg_reward = metrics.get_avg_reward()
        avg_length = metrics.get_avg_length()
        print(f"✓ Avg reward: {avg_reward:.2f}")
        print(f"✓ Avg length: {avg_length:.1f}")
        
        print("\n--- Adding Training Metrics ---")
        metrics.add_training_metrics({
            'policy_loss': 0.5,
            'value_loss': 0.3,
            'entropy': 2.0
        })
        print(f"✓ Training metrics recorded")
        
        print("\n--- Getting Summary ---")
        summary = metrics.get_summary()
        print(f"✓ Summary keys: {list(summary.keys())}")
        print(f"  Episode count: {summary['episode_count']}")
        print(f"  Total steps: {summary['total_steps']}")
        print(f"  Avg reward: {summary['avg_reward']:.2f}")
        
        print("\n✅ Metrics Tracking test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Metrics test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_episode_collection():
    """Test episode collection."""
    print("\n" + "="*60)
    print("TEST: Episode Collection")
    print("="*60)
    
    try:
        print("\n--- Creating Environment and Agent ---")
        env = DroneEnv(max_steps=50)
        agent = PPOAgent(state_dim=12, action_dim=4)
        print("✓ Environment and agent created")
        
        print("\n--- Running Single Episode ---")
        obs, _ = env.reset(seed=42)
        episode_reward = 0.0
        episode_length = 0
        
        while True:
            action, value = agent.select_action(obs)
            obs, reward, term, trunc, info = env.step(action)
            
            agent.store_transition(obs, action, reward, value, 0.0, term or trunc)
            
            episode_reward += reward
            episode_length += 1
            
            if term or trunc:
                break
        
        print(f"✓ Episode completed")
        print(f"  Reward: {episode_reward:.2f}")
        print(f"  Length: {episode_length}")
        print(f"  Buffer size: {len(agent.state_buffer)}")
        
        print("\n--- Running Multiple Episodes ---")
        total_rewards = []
        for ep in range(3):
            obs, _ = env.reset(seed=ep+100)
            ep_reward = 0.0
            
            while True:
                action, value = agent.select_action(obs)
                obs, reward, term, trunc, _ = env.step(action)
                agent.store_transition(obs, action, reward, value, 0.0, term or trunc)
                ep_reward += reward
                if term or trunc:
                    break
            
            total_rewards.append(ep_reward)
        
        print(f"✓ Ran 3 episodes")
        print(f"  Rewards: {[f'{r:.1f}' for r in total_rewards]}")
        print(f"  Avg: {np.mean(total_rewards):.2f}")
        
        print("\n✅ Episode Collection test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Episode collection test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_checkpoint_saving():
    """Test checkpoint saving."""
    print("\n" + "="*60)
    print("TEST: Checkpoint Saving")
    print("="*60)
    
    try:
        print("\n--- Creating Agent ---")
        agent = PPOAgent(state_dim=12, action_dim=4)
        print("✓ Agent created")
        
        print("\n--- Saving Checkpoint ---")
        with tempfile.TemporaryDirectory() as tmpdir:
            checkpoint_path = Path(tmpdir) / "agent.pt"
            agent.save(str(checkpoint_path))
            print(f"✓ Checkpoint saved to {checkpoint_path}")
            
            # Check file exists
            assert checkpoint_path.exists(), "Checkpoint file not found!"
            print(f"✓ Checkpoint file exists")
            
            # Load checkpoint
            print("\n--- Loading Checkpoint ---")
            agent2 = PPOAgent(state_dim=12, action_dim=4)
            agent2.load(str(checkpoint_path))
            print(f"✓ Checkpoint loaded")
            
            # Verify by testing
            obs = np.random.randn(12).astype(np.float32)
            action1, value1 = agent.select_action(obs)
            action2, value2 = agent2.select_action(obs)
            print(f"✓ Both agents produce actions")
        
        print("\n✅ Checkpoint Saving test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Checkpoint saving test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_training_loop():
    """Test training loop."""
    print("\n" + "="*60)
    print("TEST: Training Loop Integration")
    print("="*60)
    
    try:
        print("\n--- Setting up Training ---")
        env = DroneEnv(max_steps=50)
        agent = PPOAgent(state_dim=12, action_dim=4)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            print("✓ Temporary directory created")
            
            print("\n--- Running Training (5 episodes) ---")
            results = train_agent(
                num_episodes=5,
                env=env,
                agent=agent,
                checkpoint_dir=tmpdir,
                save_freq=5,
                log_freq=2
            )
            
            print(f"✓ Training completed")
            print(f"  Episodes: {results['episode_count']}")
            print(f"  Total steps: {results['total_steps']}")
            print(f"  Avg reward: {results['avg_reward']:.2f}")
            
            print("\n--- Verifying Checkpoints ---")
            checkpoint_dir = Path(tmpdir)
            
            # Check final checkpoint
            final_path = checkpoint_dir / "agent_final.pt"
            assert final_path.exists(), "Final checkpoint not found!"
            print(f"✓ Final checkpoint exists")
            
            # Check history
            history_path = checkpoint_dir / "training_history.json"
            assert history_path.exists(), "Training history not found!"
            print(f"✓ Training history exists")
            
            # Load and verify history
            with open(history_path, 'r') as f:
                history = json.load(f)
            print(f"✓ History loaded: {len(history)} episodes")
            print(f"  Rewards: {[f'{r:.1f}' for r in history]}")
        
        print("\n✅ Training Loop test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Training loop test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_evaluation():
    """Test agent evaluation."""
    print("\n" + "="*60)
    print("TEST: Agent Evaluation")
    print("="*60)
    
    try:
        print("\n--- Setting up Evaluation ---")
        env = DroneEnv(max_steps=50)
        agent = PPOAgent(state_dim=12, action_dim=4)
        print("✓ Environment and agent created")
        
        print("\n--- Evaluating Agent (3 episodes) ---")
        eval_results = evaluate_agent(
            agent=agent,
            env=env,
            num_episodes=3
        )
        
        print(f"✓ Evaluation completed")
        print(f"  Mean reward: {eval_results['mean_reward']:.2f}")
        print(f"  Std reward: {eval_results['std_reward']:.2f}")
        print(f"  Max reward: {eval_results['max_reward']:.2f}")
        print(f"  Num episodes: {eval_results['num_episodes']}")
        
        assert len(eval_results['rewards']) == 3, "Wrong number of reward samples"
        print(f"✓ Evaluation metrics verified")
        
        print("\n✅ Agent Evaluation test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Evaluation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*70)
    print(" "*20 + "TRAINING MODULE TEST SUITE")
    print("="*70)
    
    tests = [
        ("Metrics Tracking", test_metrics),
        ("Episode Collection", test_episode_collection),
        ("Checkpoint Saving", test_checkpoint_saving),
        ("Training Loop Integration", test_training_loop),
        ("Agent Evaluation", test_evaluation),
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

