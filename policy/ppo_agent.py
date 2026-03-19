"""
PPO Agent
=========
Proximal Policy Optimization agent for drone control.

Implements:
    - PPO training algorithm
    - Experience buffer management
    - Advantage and return calculation
    - Policy and value network updates
"""

import torch
import numpy as np
import logging
from typing import Dict, Tuple, List
from collections import deque

from policy.network import ActorCritic

logger = logging.getLogger(__name__)


class PPOAgent:
    """PPO agent for continuous control tasks."""
    
    def __init__(self,
                 state_dim: int = 12,
                 action_dim: int = 4,
                 hidden_dim: int = 256,
                 learning_rate: float = 3e-4,
                 gamma: float = 0.99,
                 gae_lambda: float = 0.95,
                 clip_ratio: float = 0.2,
                 entropy_coef: float = 0.01,
                 value_coef: float = 0.5,
                 max_grad_norm: float = 0.5,
                 device: str = None):
        """
        Initialize PPO agent.
        
        Args:
            state_dim: Dimension of state (default 12)
            action_dim: Dimension of action (default 4)
            hidden_dim: Hidden layer size
            learning_rate: Learning rate
            gamma: Discount factor
            gae_lambda: GAE lambda parameter
            clip_ratio: PPO clipping ratio
            entropy_coef: Entropy regularization coefficient
            value_coef: Value loss coefficient
            max_grad_norm: Maximum gradient norm for clipping
            device: torch device (cuda/cpu)
        """
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.gamma = gamma
        self.gae_lambda = gae_lambda
        self.clip_ratio = clip_ratio
        self.entropy_coef = entropy_coef
        self.value_coef = value_coef
        self.max_grad_norm = max_grad_norm
        
        # Set device
        if device is None:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
        
        # Initialize network
        self.network = ActorCritic(
            state_dim=state_dim,
            action_dim=action_dim,
            hidden_dim=hidden_dim,
            learning_rate=learning_rate
        ).to(self.device)
        
        # Experience buffer
        self.state_buffer = []
        self.action_buffer = []
        self.reward_buffer = []
        self.value_buffer = []
        self.log_prob_buffer = []
        self.done_buffer = []
        
        self.update_count = 0
        
        logger.info(f"Initialized PPOAgent: state_dim={state_dim}, "
                   f"action_dim={action_dim}, device={self.device}")

    def select_action(self, state: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Select action from current policy.
        
        Args:
            state: State vector (12,)
            
        Returns:
            Tuple of (action, value_estimate)
        """
        # Convert to tensor
        state_tensor = torch.FloatTensor(state).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            action, value, log_prob = self.network.get_action_value_and_log_prob(state_tensor)
        
        action_np = action.cpu().numpy()[0]
        value_np = value.cpu().item()
        
        return action_np, value_np

    def store_transition(self,
                        state: np.ndarray,
                        action: np.ndarray,
                        reward: float,
                        value: float,
                        log_prob: float,
                        done: bool):
        """
        Store transition in buffer.
        
        Args:
            state: State vector
            action: Action taken
            reward: Reward received
            value: Value estimate
            log_prob: Log probability of action
            done: Whether episode ended
        """
        self.state_buffer.append(state)
        self.action_buffer.append(action)
        self.reward_buffer.append(reward)
        self.value_buffer.append(value)
        self.log_prob_buffer.append(log_prob)
        self.done_buffer.append(done)

    def compute_returns_and_advantages(self, next_value: float = 0.0) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute returns and advantages using GAE.
        
        Args:
            next_value: Value estimate for next state (at episode end)
            
        Returns:
            Tuple of (returns, advantages)
        """
        advantages = []
        returns = []
        
        advantage = 0.0
        next_value_est = next_value
        
        # Compute advantages in reverse
        for t in reversed(range(len(self.reward_buffer))):
            reward = self.reward_buffer[t]
            value = self.value_buffer[t]
            done = self.done_buffer[t]
            
            # TD residual
            delta = reward + self.gamma * next_value_est * (1 - done) - value
            
            # GAE
            advantage = delta + self.gamma * self.gae_lambda * (1 - done) * advantage
            
            advantages.insert(0, advantage)
            returns.insert(0, advantage + value)
            
            next_value_est = value
        
        advantages = np.array(advantages, dtype=np.float32)
        returns = np.array(returns, dtype=np.float32)
        
        # Normalize advantages
        advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)
        
        return returns, advantages

    def update(self, num_epochs: int = 4, batch_size: int = 64) -> Dict[str, float]:
        """
        Update policy and value networks.
        
        Args:
            num_epochs: Number of training epochs
            batch_size: Batch size for updates
            
        Returns:
            Dictionary with training metrics
        """
        if len(self.state_buffer) == 0:
            logger.warning("Empty buffer, skipping update")
            return {}
        
        # Compute returns and advantages
        returns, advantages = self.compute_returns_and_advantages()
        
        # Convert buffers to tensors
        states = torch.FloatTensor(np.array(self.state_buffer)).to(self.device)
        actions = torch.FloatTensor(np.array(self.action_buffer)).to(self.device)
        old_log_probs = torch.FloatTensor(np.array(self.log_prob_buffer)).to(self.device)
        returns_tensor = torch.FloatTensor(returns).unsqueeze(1).to(self.device)
        advantages_tensor = torch.FloatTensor(advantages).unsqueeze(1).to(self.device)
        
        num_samples = len(self.state_buffer)
        
        # Training loop
        train_metrics = {
            'policy_loss': [],
            'value_loss': [],
            'entropy': [],
            'total_loss': []
        }
        
        for epoch in range(num_epochs):
            # Shuffle indices
            indices = np.random.permutation(num_samples)
            
            for i in range(0, num_samples, batch_size):
                batch_indices = indices[i:i + batch_size]
                
                # Get batch
                batch_states = states[batch_indices]
                batch_actions = actions[batch_indices]
                batch_old_log_probs = old_log_probs[batch_indices]
                batch_returns = returns_tensor[batch_indices]
                batch_advantages = advantages_tensor[batch_indices]
                
                # Evaluate actions
                values, log_probs, entropy = self.network.evaluate(batch_states, batch_actions)
                
                # Policy loss (PPO clipping)
                ratio = torch.exp(log_probs - batch_old_log_probs)
                clipped_ratio = torch.clamp(ratio, 1 - self.clip_ratio, 1 + self.clip_ratio)
                policy_loss = -torch.min(
                    ratio * batch_advantages,
                    clipped_ratio * batch_advantages
                ).mean()
                
                # Value loss
                value_loss = ((values - batch_returns) ** 2).mean()
                
                # Entropy bonus
                entropy_loss = -entropy.mean()
                
                # Total loss
                total_loss = (policy_loss +
                             self.value_coef * value_loss +
                             self.entropy_coef * entropy_loss)
                
                # Update
                self.network.optimizer.zero_grad()
                total_loss.backward()
                torch.nn.utils.clip_grad_norm_(self.network.parameters(), self.max_grad_norm)
                self.network.optimizer.step()
                
                # Log metrics
                train_metrics['policy_loss'].append(policy_loss.item())
                train_metrics['value_loss'].append(value_loss.item())
                train_metrics['entropy'].append(entropy.mean().item())
                train_metrics['total_loss'].append(total_loss.item())
        
        # Compute average metrics
        avg_metrics = {
            'policy_loss': np.mean(train_metrics['policy_loss']),
            'value_loss': np.mean(train_metrics['value_loss']),
            'entropy': np.mean(train_metrics['entropy']),
            'total_loss': np.mean(train_metrics['total_loss'])
        }
        
        self.update_count += 1
        
        logger.debug(f"Update {self.update_count}: "
                    f"loss={avg_metrics['total_loss']:.3f}, "
                    f"policy_loss={avg_metrics['policy_loss']:.3f}, "
                    f"value_loss={avg_metrics['value_loss']:.3f}")
        
        # Clear buffers
        self.clear_buffer()
        
        return avg_metrics

    def clear_buffer(self):
        """Clear experience buffer."""
        self.state_buffer.clear()
        self.action_buffer.clear()
        self.reward_buffer.clear()
        self.value_buffer.clear()
        self.log_prob_buffer.clear()
        self.done_buffer.clear()

    def save(self, path: str):
        """Save agent to file."""
        torch.save(self.network.state_dict(), path)
        logger.info(f"Agent saved to {path}")

    def load(self, path: str):
        """Load agent from file."""
        self.network.load_state_dict(torch.load(path, map_location=self.device))
        logger.info(f"Agent loaded from {path}")

    def get_info(self) -> Dict:
        """Get agent information."""
        return {
            'state_dim': self.state_dim,
            'action_dim': self.action_dim,
            'gamma': self.gamma,
            'gae_lambda': self.gae_lambda,
            'clip_ratio': self.clip_ratio,
            'entropy_coef': self.entropy_coef,
            'value_coef': self.value_coef,
            'update_count': self.update_count,
            'device': str(self.device),
            'buffer_size': len(self.state_buffer)
        }

