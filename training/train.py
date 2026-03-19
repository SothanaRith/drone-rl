"""
PPO Training Loop
=================
Complete training pipeline for autonomous drone RL.

Features:
    - Episode collection and experience buffering
    - PPO agent training with policy updates
    - Reward tracking and statistics
    - Checkpoint saving/loading
    - Training metrics logging
    - Episode evaluation
"""

import numpy as np
import logging
import time
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from collections import deque

from models.checkpoint_manager import CheckpointManager
from training.training_validator import TrainingValidator
from training.training_manager import TrainingIntelligence, DECISION_PAUSE, DECISION_STOP, DECISION_ROLLBACK

logger = logging.getLogger(__name__)


class TrainingMetrics:
    """Track training metrics."""
    
    def __init__(self, window_size: int = 100):
        """
        Initialize metrics tracker.
        
        Args:
            window_size: Size of reward window for averaging
        """
        self.window_size = window_size
        self.episode_rewards = deque(maxlen=window_size)
        self.episode_lengths = deque(maxlen=window_size)
        self.policy_losses = []
        self.value_losses = []
        self.entropies = []
        self.total_steps = 0
        self.episode_count = 0
        self.start_time = time.time()

    def add_episode(self, reward: float, length: int):
        """Record episode metrics."""
        self.episode_rewards.append(reward)
        self.episode_lengths.append(length)
        self.total_steps += length
        self.episode_count += 1

    def add_training_metrics(self, metrics: Dict):
        """Record training update metrics."""
        if 'policy_loss' in metrics:
            self.policy_losses.append(metrics['policy_loss'])
        if 'value_loss' in metrics:
            self.value_losses.append(metrics['value_loss'])
        if 'entropy' in metrics:
            self.entropies.append(metrics['entropy'])

    def get_avg_reward(self) -> float:
        """Get average episode reward."""
        if len(self.episode_rewards) == 0:
            return 0.0
        return float(np.mean(self.episode_rewards))

    def get_avg_length(self) -> float:
        """Get average episode length."""
        if len(self.episode_lengths) == 0:
            return 0.0
        return float(np.mean(self.episode_lengths))

    def get_elapsed_time(self) -> float:
        """Get elapsed training time in seconds."""
        return time.time() - self.start_time

    def get_summary(self) -> Dict:
        """Get metrics summary."""
        return {
            'episode_count': self.episode_count,
            'total_steps': self.total_steps,
            'avg_reward': self.get_avg_reward(),
            'avg_episode_length': self.get_avg_length(),
            'max_reward': float(max(self.episode_rewards)) if self.episode_rewards else 0.0,
            'min_reward': float(min(self.episode_rewards)) if self.episode_rewards else 0.0,
            'elapsed_time': self.get_elapsed_time(),
            'avg_policy_loss': float(np.mean(self.policy_losses)) if self.policy_losses else 0.0,
            'avg_value_loss': float(np.mean(self.value_losses)) if self.value_losses else 0.0,
            'avg_entropy': float(np.mean(self.entropies)) if self.entropies else 0.0,
        }


def train_agent(
    num_episodes: int = 1000,
    env = None,
    agent = None,
    controller = None,
    checkpoint_dir: str = "checkpoints",
    models_dir: str = "models",
    save_interval: int = 10,
    archive_interval: int = 100,
    save_freq: int = 50,
    log_freq: int = 10,
    num_epochs: int = 4,
    batch_size: int = 64,
    use_async: bool = False) -> Dict:
    """
    Train PPO agent on drone navigation task.
    
    Args:
        num_episodes: Number of episodes to train
        env: Gymnasium environment (DroneEnv)
        agent: PPO agent (PPOAgent)
        controller: Flight controller (FlightController)
        checkpoint_dir: Directory to save checkpoints
        save_freq: Save checkpoint every N episodes
        log_freq: Log metrics every N episodes
        num_epochs: Training epochs per update
        batch_size: Batch size for training
        use_async: Whether to use async operations
        
    Returns:
        Dictionary with training results
    """
    import asyncio
    from env import DroneEnv
    from policy import PPOAgent
    from control import FlightController
    
    # Use defaults if not provided
    if env is None:
        env = DroneEnv(max_steps=500)
    if agent is None:
        agent = PPOAgent(state_dim=12, action_dim=4)
    if controller is None and use_async:
        controller = FlightController()
    
    # Setup checkpointing
    checkpoint_dir = Path(checkpoint_dir)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize checkpoint manager
    ckpt_manager = CheckpointManager(
        models_dir=models_dir,
        save_interval=save_interval,
        archive_interval=archive_interval,
    )
    
    # Initialize validator and intelligence
    validator = TrainingValidator()
    intelligence = TrainingIntelligence()
    intelligence_history = []
    
    # Initialize metrics
    metrics = TrainingMetrics(window_size=100)
    reward_history = []
    collision_count = 0
    learning_rate = 3e-4
    
    logger.info(f"Starting training: {num_episodes} episodes")
    logger.info(f"Checkpoint dir: {checkpoint_dir}")
    logger.info(f"Models dir: {models_dir}")
    
    # Main training loop
    async def async_training_loop():
        """Async training loop with flight controller."""
        if controller is None:
            raise ValueError("Controller required for async training")
        
        await controller.connect()
        await controller.arm()
        
        try:
            for episode in range(num_episodes):
                obs, _ = env.reset(seed=episode)
                episode_reward = 0.0
                episode_length = 0
                
                while True:
                    # Select action
                    action, value = agent.select_action(obs)
                    
                    # Send to controller
                    await controller.send_velocity_command(action)
                    
                    # Step environment
                    obs, reward, terminated, truncated, info = env.step(action)
                    
                    # Store transition
                    agent.store_transition(
                        state=obs,
                        action=action,
                        reward=reward,
                        value=value,
                        log_prob=0.0,  # Simplified
                        done=terminated or truncated
                    )
                    
                    # Record action for entropy tracking
                    validator.record_action(action)
                    
                    episode_reward += reward
                    episode_length += 1
                    
                    if terminated or truncated:
                        break
                
                # Record episode in validator
                success = info.get('success', False)
                collision = info.get('collision', False)
                path_length = info.get('path_length', episode_length)
                straight_line_dist = info.get('straight_line_dist', episode_length * 0.5)
                reward_breakdown = info.get('reward_breakdown', {})
                
                validator.record_episode(
                    episode=episode + 1,
                    reward=episode_reward,
                    success=success,
                    collision=collision,
                    path_length=path_length,
                    straight_line_dist=straight_line_dist,
                    episode_length=episode_length,
                    reward_breakdown=reward_breakdown
                )
                
                # Check for fake learning
                warnings = validator.detect_anomalies()
                for w in warnings:
                    logger.warning(f"🚨 [VALIDATION WARNING] ({w['severity'].upper()}) {w['message']}")
                
                # Track metrics
                metrics.add_episode(episode_reward, episode_length)
                reward_history.append(episode_reward)

                intelligence_history.append({
                    'reward': episode_reward,
                    'success_rate': 1.0 if success else 0.0,
                    'collision_rate': 1.0 if collision else 0.0
                })
                
                # Update policy periodically (moved up to happen before intelligence eval)
                if ep_num % 10 == 0:
                    update_metrics = agent.update(num_epochs=num_epochs, batch_size=batch_size)
                    metrics.add_training_metrics(update_metrics)

                # Training Intelligence Auto-Decisions
                if ep_num >= intelligence.window_size * 2 and ep_num % intelligence.eval_interval == 0:
                    status = intelligence.evaluate(
                        episode=ep_num,
                        history_metrics=intelligence_history,
                        validation_warnings=warnings,
                        action_entropy=validator.action_monitor.get_entropy(),
                        current_loss=metrics.get_summary().get('avg_policy_loss', 0.0)
                    )
                    
                    if status['decision'] == DECISION_STOP:
                        logger.info(f"🛑 [Intelligence] STOP: {status['reason']}")
                        break
                    elif status['decision'] == DECISION_PAUSE:
                        logger.warning(f"⏸️ [Intelligence] PAUSE: {status['reason']} (Simulating 5s pause)")
                        import time
                        time.sleep(5)
                    elif status['decision'] == DECISION_ROLLBACK:
                        logger.warning(f"🔄 [Intelligence] ROLLBACK: {status['reason']}")
                        success, rolled_ep, level = ckpt_manager.load_previous_stable(agent)
                        if not success:
                            logger.error("Failed to load previous stable. Stopping.")
                            break
                
                # Track collisions from env info
                if info.get('collision', False):
                    collision_count += 1
                
                # Update happens before intelligence evaluation now
                
                # Build save metrics
                ep_num = episode + 1
                save_metrics = {
                    'reward': metrics.get_avg_reward(),
                    'collision_rate': collision_count / ep_num,
                    'success_rate': validator.get_success_rate(),
                    'learning_rate': learning_rate,
                }
                
                # Checkpoint via manager (delegate best-save logic to validator)
                ckpt_manager.save_latest(agent, ep_num, save_metrics)
                ckpt_manager.save_best(agent, ep_num, save_metrics, validator=validator)
                ckpt_manager.save_archive(agent, ep_num, save_metrics)
                
                # Log progress
                if ep_num % log_freq == 0:
                    summary = metrics.get_summary()
                    logger.info(
                        f"Episode {ep_num}/{num_episodes} | "
                        f"Avg Reward: {summary['avg_reward']:.2f} | "
                        f"Max: {summary['max_reward']:.2f} | "
                        f"Steps: {summary['total_steps']}"
                    )
        
        finally:
            await controller.disarm()
            await controller.disconnect()
    
    def sync_training_loop():
        """Synchronous training loop (simulation only)."""
        for episode in range(num_episodes):
            obs, _ = env.reset(seed=episode)
            episode_reward = 0.0
            episode_length = 0
            
            while True:
                # Select action
                action, value = agent.select_action(obs)
                
                # Step environment
                obs, reward, terminated, truncated, info = env.step(action)
                
                # Store transition
                agent.store_transition(
                    state=obs,
                    action=action,
                    reward=reward,
                    value=value,
                    log_prob=0.0,
                    done=terminated or truncated
                )
                
                # Record action for entropy tracking
                validator.record_action(action)
                
                episode_reward += reward
                episode_length += 1
                
                if terminated or truncated:
                    break
            
            # Record episode in validator
            success = info.get('success', False)
            collision = info.get('collision', False)
            path_length = info.get('path_length', episode_length)
            straight_line_dist = info.get('straight_line_dist', episode_length * 0.5)
            reward_breakdown = info.get('reward_breakdown', {})
            
            validator.record_episode(
                episode=episode + 1,
                reward=episode_reward,
                success=success,
                collision=collision,
                path_length=path_length,
                straight_line_dist=straight_line_dist,
                episode_length=episode_length,
                reward_breakdown=reward_breakdown
            )
            
            # Check for fake learning
            warnings = validator.detect_anomalies()
            for w in warnings:
                logger.warning(f"🚨 [VALIDATION WARNING] ({w['severity'].upper()}) {w['message']}")
            
            # Track metrics
            metrics.add_episode(episode_reward, episode_length)
            reward_history.append(episode_reward)

            intelligence_history.append({
                'reward': episode_reward,
                'success_rate': 1.0 if success else 0.0,
                'collision_rate': 1.0 if collision else 0.0
            })
            
            ep_num = episode + 1
            # Update policy periodically
            if ep_num % 10 == 0:
                update_metrics = agent.update(num_epochs=num_epochs, batch_size=batch_size)
                metrics.add_training_metrics(update_metrics)

            # Training Intelligence Auto-Decisions
            if ep_num >= intelligence.window_size * 2 and ep_num % intelligence.eval_interval == 0:
                status = intelligence.evaluate(
                    episode=ep_num,
                    history_metrics=intelligence_history,
                    validation_warnings=warnings,
                    action_entropy=validator.action_monitor.get_entropy(),
                    current_loss=metrics.get_summary().get('avg_policy_loss', 0.0)
                )
                
                if status['decision'] == DECISION_STOP:
                    logger.info(f"🛑 [Intelligence] STOP: {status['reason']}")
                    break
                elif status['decision'] == DECISION_PAUSE:
                    logger.warning(f"⏸️ [Intelligence] PAUSE: {status['reason']} (Simulating 5s pause)")
                    import time
                    time.sleep(5)
                elif status['decision'] == DECISION_ROLLBACK:
                    logger.warning(f"🔄 [Intelligence] ROLLBACK: {status['reason']}")
                    success, rolled_ep, level = ckpt_manager.load_previous_stable(agent)
                    if not success:
                        logger.error("Failed to load previous stable. Stopping.")
                        break
            
            # Build save metrics
            save_metrics = {
                'reward': metrics.get_avg_reward(),
                'collision_rate': collision_count / ep_num,
                'success_rate': validator.get_success_rate(),
                'learning_rate': learning_rate,
            }
            
            # Checkpoint via manager
            ckpt_manager.save_latest(agent, ep_num, save_metrics)
            ckpt_manager.save_best(agent, ep_num, save_metrics, validator=validator)
            ckpt_manager.save_archive(agent, ep_num, save_metrics)
            
            # Log progress
            if ep_num % log_freq == 0:
                summary = metrics.get_summary()
                logger.info(
                    f"Episode {ep_num}/{num_episodes} | "
                    f"Avg Reward: {summary['avg_reward']:.2f} | "
                    f"Max: {summary['max_reward']:.2f} | "
                    f"Steps: {summary['total_steps']}"
                )
    
    # Run appropriate training loop
    if use_async and controller is not None:
        try:
            asyncio.run(async_training_loop())
        except RuntimeError:
            # Event loop already running, use sync
            logger.warning("Async training failed, falling back to sync")
            sync_training_loop()
    else:
        sync_training_loop()
    
    # Save final checkpoint via manager (force save)
    final_metrics = {
        'reward': metrics.get_avg_reward(),
        'collision_rate': collision_count / max(1, num_episodes),
        'learning_rate': learning_rate,
    }
    # Force a latest save regardless of interval
    orig_interval = ckpt_manager.save_interval
    ckpt_manager.save_interval = 1
    ckpt_manager.save_latest(agent, num_episodes, final_metrics)
    ckpt_manager.save_interval = orig_interval
    logger.info(f"✓ Final checkpoint saved via CheckpointManager")
    
    # Save final legacy checkpoint (backward compat)
    final_path = checkpoint_dir / "agent_final.pt"
    agent.save(str(final_path))
    
    # Save training history
    history_path = checkpoint_dir / "training_history.json"
    with open(history_path, 'w') as f:
        json.dump(reward_history, f)
    logger.info(f"✓ Training history saved: {history_path}")
    
    # Return results
    final_metrics = metrics.get_summary()
    logger.info(f"\n{'='*60}")
    logger.info("TRAINING COMPLETE")
    logger.info(f"{'='*60}")
    logger.info(f"Episodes: {final_metrics['episode_count']}")
    logger.info(f"Total Steps: {final_metrics['total_steps']}")
    logger.info(f"Avg Reward: {final_metrics['avg_reward']:.2f}")
    logger.info(f"Max Reward: {final_metrics['max_reward']:.2f}")
    logger.info(f"Elapsed Time: {final_metrics['elapsed_time']:.1f}s")
    logger.info(f"{'='*60}\n")
    
    return final_metrics


def evaluate_agent(
    agent,
    env,
    num_episodes: int = 10,
    render: bool = False) -> Dict:
    """
    Evaluate trained agent.
    
    Args:
        agent: Trained PPO agent
        env: Environment
        num_episodes: Number of episodes to evaluate
        render: Whether to render episodes
        
    Returns:
        Dictionary with evaluation metrics
    """
    rewards = []
    lengths = []
    
    logger.info(f"Evaluating agent for {num_episodes} episodes")
    
    for episode in range(num_episodes):
        obs, _ = env.reset()
        episode_reward = 0.0
        episode_length = 0
        
        while True:
            # Use policy (no exploration)
            action, _ = agent.select_action(obs)
            obs, reward, terminated, truncated, info = env.step(action)
            
            episode_reward += reward
            episode_length += 1
            
            if terminated or truncated:
                break
        
        rewards.append(episode_reward)
        lengths.append(episode_length)
        
        logger.info(
            f"Episode {episode + 1}/{num_episodes} | "
            f"Reward: {episode_reward:.2f} | "
            f"Length: {episode_length}"
        )
    
    # Compute statistics
    eval_metrics = {
        'num_episodes': num_episodes,
        'mean_reward': float(np.mean(rewards)),
        'std_reward': float(np.std(rewards)),
        'max_reward': float(np.max(rewards)),
        'min_reward': float(np.min(rewards)),
        'mean_length': float(np.mean(lengths)),
        'rewards': rewards,
        'lengths': lengths
    }
    
    logger.info(f"\nEvaluation Results:")
    logger.info(f"Mean Reward: {eval_metrics['mean_reward']:.2f} ± {eval_metrics['std_reward']:.2f}")
    logger.info(f"Max Reward: {eval_metrics['max_reward']:.2f}")
    logger.info(f"Mean Length: {eval_metrics['mean_length']:.1f}\n")
    
    return eval_metrics

