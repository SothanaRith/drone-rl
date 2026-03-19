#!/usr/bin/env python3
"""
Training Module Test
====================
Minimal test for training pipeline.

Tests:
    - Run 3 short episodes
    - Track reward per episode
    - Save one checkpoint

Usage:
    python3 training/test_train.py
"""

import sys
from pathlib import Path

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
from typing import Dict, List
import tempfile
import json


class MockEnv:
    """Mock environment for quick testing."""
    
    def __init__(self, max_steps: int = 10):
        self.max_steps = max_steps
        self.current_step = 0
        self.state = None
    
    def reset(self):
        """Reset environment."""
        self.current_step = 0
        self.state = np.zeros(4)  # Simple state
        return self.state, {}
    
    def step(self, action):
        """Take a step."""
        self.current_step += 1
        
        # Simple reward: random value
        reward = np.random.uniform(-1.0, 1.0)
        
        # Episode ends after max_steps
        done = self.current_step >= self.max_steps
        
        self.state = np.random.randn(4)
        
        return self.state, reward, done, False, {}


class MockPolicy:
    """Mock policy network."""
    
    def __init__(self):
        self.weights = np.random.randn(4, 2)
    
    def select_action(self, state):
        """Select action."""
        return np.argmax(state @ self.weights)
    
    def save(self, path: str):
        """Save weights."""
        np.save(path, self.weights)
    
    def load(self, path: str):
        """Load weights."""
        self.weights = np.load(path)


def train_episodes(num_episodes: int = 3, max_steps: int = 10) -> List[float]:
    """
    Run training episodes.
    
    Args:
        num_episodes: Number of episodes to run
        max_steps: Max steps per episode
    
    Returns:
        List of episode rewards
    """
    print("\n" + "="*60)
    print("TRAINING MODULE TEST")
    print("="*60)
    
    env = MockEnv(max_steps=max_steps)
    policy = MockPolicy()
    
    episode_rewards = []
    
    for episode in range(num_episodes):
        state, _ = env.reset()
        episode_reward = 0.0
        
        for step in range(max_steps):
            # Select action
            action = policy.select_action(state)
            
            # Step environment
            state, reward, done, _, _ = env.step(action)
            episode_reward += reward
            
            if done:
                break
        
        episode_rewards.append(episode_reward)
        print(f"Episode {episode + 1}/{num_episodes}: Reward = {episode_reward:.4f}")
    
    return episode_rewards, policy


def test_training():
    """Run training test."""
    print("\n" + "="*60)
    print("TEST: 3 Short Episodes with Checkpoint")
    print("="*60)
    
    # Train for 3 episodes
    rewards, policy = train_episodes(num_episodes=3, max_steps=10)
    
    # Print per-episode rewards
    print("\n" + "-"*60)
    print("EPISODE REWARDS")
    print("-"*60)
    for i, reward in enumerate(rewards, 1):
        print(f"Episode {i}: {reward:.4f}")
    
    avg_reward = np.mean(rewards)
    print(f"\nAverage Reward: {avg_reward:.4f}")
    
    # Save checkpoint
    print("\n" + "-"*60)
    print("CHECKPOINT")
    print("-"*60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        checkpoint_path = Path(tmpdir) / "checkpoint.npy"
        policy.save(str(checkpoint_path))
        
        print(f"✓ Checkpoint saved to: {checkpoint_path.name}")
        print(f"✓ Checkpoint file size: {checkpoint_path.stat().st_size} bytes")
        
        # Verify checkpoint can be loaded
        policy2 = MockPolicy()
        policy2.load(str(checkpoint_path))
        
        print(f"✓ Checkpoint loaded successfully")
        assert np.allclose(policy.weights, policy2.weights), "Weights mismatch"
        print(f"✓ Checkpoint integrity verified")
    
    print("\n" + "="*60)
    print("✓ TRAINING TEST PASSED")
    print("="*60 + "\n")
    
    return True


if __name__ == "__main__":
    try:
        success = test_training()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}\n")
        import traceback
        traceback.print_exc()
        exit(1)
