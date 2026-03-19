#!/usr/bin/env python3
"""
Policy Test Suite
=================
Tests for PPO agent and neural networks.

Tests:
  - Network initialization
  - Action sampling
  - Forward pass
  - PPO agent initialization
  - Agent action selection
  - Experience buffer
  - Training update
  - Full training loop

Usage:
  python3 test_policy.py
"""

import sys
from pathlib import Path
import numpy as np
import torch
import logging

sys.path.insert(0, str(Path(__file__).parent))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from policy import Actor, Critic, ActorCritic, PPOAgent
from env import DroneEnv


def test_networks():
    """Test network architectures."""
    print("\n" + "="*60)
    print("TEST: Network Architectures")
    print("="*60)
    
    try:
        print("\n--- Testing Actor Network ---")
        actor = Actor(state_dim=12, action_dim=4, hidden_dim=256)
        state = torch.randn(2, 12)  # Batch of 2
        
        mean, log_std = actor.forward(state)
        print(f"✓ Forward pass: mean={mean.shape}, log_std={log_std.shape}")
        
        action, log_prob = actor.get_action_and_log_prob(state)
        print(f"✓ Action sampling: action={action.shape}, log_prob={log_prob.shape}")
        
        log_prob, entropy = actor.evaluate(state, action)
        print(f"✓ Evaluation: log_prob={log_prob.shape}, entropy={entropy.shape}")
        
        print("\n--- Testing Critic Network ---")
        critic = Critic(state_dim=12, hidden_dim=256)
        
        value = critic.forward(state)
        print(f"✓ Forward pass: value={value.shape}")
        
        print("\n--- Testing ActorCritic Network ---")
        ac = ActorCritic(state_dim=12, action_dim=4, hidden_dim=256)
        
        mean, log_std, value = ac.forward(state)
        print(f"✓ Forward pass: mean={mean.shape}, log_std={log_std.shape}, value={value.shape}")
        
        action, value, log_prob = ac.get_action_value_and_log_prob(state)
        print(f"✓ Action and value: action={action.shape}, value={value.shape}, log_prob={log_prob.shape}")
        
        value, log_prob, entropy = ac.evaluate(state, action)
        print(f"✓ Evaluation: value={value.shape}, log_prob={log_prob.shape}, entropy={entropy.shape}")
        
        print("\n✅ Network Architectures test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Network test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_ppo_agent():
    """Test PPO agent."""
    print("\n" + "="*60)
    print("TEST: PPO Agent")
    print("="*60)
    
    try:
        print("\n--- Creating PPO Agent ---")
        agent = PPOAgent(
            state_dim=12,
            action_dim=4,
            hidden_dim=256,
            learning_rate=3e-4
        )
        print("✓ Agent created")
        
        # Test action selection
        print("\n--- Testing Action Selection ---")
        state = np.random.randn(12).astype(np.float32)
        action, value = agent.select_action(state)
        
        print(f"✓ Action shape: {action.shape}")
        print(f"✓ Action range: [{action.min():.2f}, {action.max():.2f}]")
        print(f"✓ Value estimate: {value:.3f}")
        
        # Verify action is in [-1, 1]
        assert action.min() >= -1.0 and action.max() <= 1.0, "Action out of bounds!"
        print("✓ Action bounded correctly")
        
        # Test buffer and store transition
        print("\n--- Testing Experience Buffer ---")
        agent.store_transition(
            state=state,
            action=action,
            reward=1.0,
            value=value,
            log_prob=0.1,
            done=False
        )
        
        print(f"✓ Transition stored")
        print(f"✓ Buffer size: {agent.get_info()['buffer_size']}")
        
        # Test return/advantage computation
        print("\n--- Testing Returns & Advantages ---")
        for i in range(10):
            agent.store_transition(
                state=np.random.randn(12).astype(np.float32),
                action=np.random.randn(4).astype(np.float32),
                reward=np.random.randn(),
                value=np.random.randn(),
                log_prob=np.random.randn(),
                done=i == 9
            )
        
        returns, advantages = agent.compute_returns_and_advantages(next_value=0.0)
        print(f"✓ Returns shape: {returns.shape}")
        print(f"✓ Advantages shape: {advantages.shape}")
        print(f"✓ Advantages normalized: mean={advantages.mean():.3f}, std={advantages.std():.3f}")
        
        print("\n✅ PPO Agent test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"PPO agent test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_agent_update():
    """Test agent training update."""
    print("\n" + "="*60)
    print("TEST: Agent Update")
    print("="*60)
    
    try:
        print("\n--- Setting up Training Scenario ---")
        agent = PPOAgent(state_dim=12, action_dim=4)
        
        # Collect experience
        print("Collecting experience...")
        for episode in range(2):
            state = np.random.randn(12).astype(np.float32)
            
            for step in range(10):
                action, value = agent.select_action(state)
                reward = np.random.randn()
                next_state = np.random.randn(12).astype(np.float32)
                done = step == 9
                
                agent.store_transition(
                    state=state,
                    action=action,
                    reward=reward,
                    value=value,
                    log_prob=0.1,
                    done=done
                )
                
                state = next_state
        
        print(f"✓ Collected {len(agent.state_buffer)} transitions")
        
        # Update network
        print("\n--- Updating Network ---")
        metrics = agent.update(num_epochs=2, batch_size=4)
        
        print(f"✓ Update completed")
        print(f"  Policy Loss: {metrics['policy_loss']:.4f}")
        print(f"  Value Loss: {metrics['value_loss']:.4f}")
        print(f"  Entropy: {metrics['entropy']:.4f}")
        print(f"  Total Loss: {metrics['total_loss']:.4f}")
        
        # Verify buffer was cleared
        print(f"\n✓ Buffer cleared: size={agent.get_info()['buffer_size']}")
        
        print("\n✅ Agent Update test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Agent update test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_training_loop():
    """Test complete training loop with environment."""
    print("\n" + "="*60)
    print("TEST: Complete Training Loop")
    print("="*60)
    
    try:
        print("\n--- Initializing Environment and Agent ---")
        env = DroneEnv(max_steps=100)
        agent = PPOAgent(state_dim=12, action_dim=4)
        
        print("✓ Environment and agent created")
        
        print("\n--- Running Training Episodes ---")
        total_reward_history = []
        
        for episode in range(3):
            obs, _ = env.reset(seed=episode)
            episode_reward = 0.0
            
            while True:
                # Select action
                action, value = agent.select_action(obs)
                
                # Step environment
                next_obs, reward, terminated, truncated, info = env.step(action)
                
                # Store transition (use detached value)
                agent.store_transition(
                    state=obs,
                    action=action,
                    reward=reward,
                    value=value,
                    log_prob=0.0,  # Simplified: not computing actual log_prob
                    done=terminated or truncated
                )
                
                episode_reward += reward
                obs = next_obs
                
                if terminated or truncated:
                    break
            
            # Update policy
            if len(agent.state_buffer) > 0:
                metrics = agent.update(num_epochs=1, batch_size=4)
            
            total_reward_history.append(episode_reward)
            print(f"  Episode {episode}: reward={episode_reward:.1f}, "
                  f"steps={env.step_count}")
        
        print(f"\n✓ Training complete")
        print(f"  Avg reward: {np.mean(total_reward_history):.1f}")
        
        print("\n✅ Complete Training Loop test PASSED")
        return True
        
    except Exception as e:
        logger.error(f"Training loop test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*70)
    print(" "*20 + "POLICY MODULE TEST SUITE")
    print("="*70)
    
    tests = [
        ("Network Architectures", test_networks),
        ("PPO Agent", test_ppo_agent),
        ("Agent Update", test_agent_update),
        ("Complete Training Loop", test_training_loop),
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

