"""
Neural Network Architectures
=============================
PyTorch Actor-Critic networks for PPO agent.

Architectures:
    - Actor: outputs mean action (4D) + log std deviation
    - Critic: outputs state value estimate
    - ActorCritic: combined network sharing backbone
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import logging
from typing import Tuple

logger = logging.getLogger(__name__)


class Actor(nn.Module):
    """Actor network for policy (outputs action mean and std)."""
    
    def __init__(self,
                 state_dim: int = 12,
                 action_dim: int = 4,
                 hidden_dim: int = 256,
                 learning_rate: float = 3e-4):
        """
        Initialize actor network.
        
        Args:
            state_dim: Dimension of state vector (default 12)
            action_dim: Dimension of action vector (default 4)
            hidden_dim: Hidden layer dimension
            learning_rate: Learning rate for optimizer
        """
        super().__init__()
        
        self.state_dim = state_dim
        self.action_dim = action_dim
        
        # Shared backbone
        self.shared = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh()
        )
        
        # Action mean (output layer)
        self.mean = nn.Linear(hidden_dim, action_dim)
        
        # Log standard deviation (learnable parameter)
        self.log_std = nn.Parameter(
            torch.zeros(action_dim),
            requires_grad=True
        )
        
        self.optimizer = torch.optim.Adam(self.parameters(), lr=learning_rate)
        
        logger.info(f"Initialized Actor network: "
                   f"state_dim={state_dim}, action_dim={action_dim}")

    def forward(self, state: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass through actor.
        
        Args:
            state: State tensor of shape (batch_size, state_dim)
            
        Returns:
            Tuple of (action_mean, log_std)
        """
        x = self.shared(state)
        mean = torch.tanh(self.mean(x))  # Bound to [-1, 1]
        
        # Log std is constant for all states (single parameter per action)
        log_std = self.log_std.expand_as(mean)
        
        return mean, log_std

    def get_action_and_log_prob(self, state: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Sample action and compute log probability.
        
        Args:
            state: State tensor
            
        Returns:
            Tuple of (action, log_prob)
        """
        mean, log_std = self.forward(state)
        std = torch.exp(log_std)
        
        # Sample action from Gaussian distribution
        normal = torch.distributions.Normal(mean, std)
        action = normal.sample()
        
        # Compute log probability
        log_prob = normal.log_prob(action).sum(dim=-1, keepdim=True)
        
        # Clip action to [-1, 1]
        action = torch.clamp(action, -1.0, 1.0)
        
        return action, log_prob

    def evaluate(self, state: torch.Tensor, action: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Evaluate log probability of given action.
        
        Args:
            state: State tensor
            action: Action tensor
            
        Returns:
            Tuple of (log_prob, entropy)
        """
        mean, log_std = self.forward(state)
        std = torch.exp(log_std)
        
        # Compute log probability
        normal = torch.distributions.Normal(mean, std)
        log_prob = normal.log_prob(action).sum(dim=-1, keepdim=True)
        
        # Compute entropy
        entropy = normal.entropy().sum(dim=-1, keepdim=True)
        
        return log_prob, entropy


class Critic(nn.Module):
    """Critic network for value estimation."""
    
    def __init__(self,
                 state_dim: int = 12,
                 hidden_dim: int = 256,
                 learning_rate: float = 3e-4):
        """
        Initialize critic network.
        
        Args:
            state_dim: Dimension of state vector
            hidden_dim: Hidden layer dimension
            learning_rate: Learning rate for optimizer
        """
        super().__init__()
        
        self.state_dim = state_dim
        
        # Shared backbone
        self.shared = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh()
        )
        
        # Value head
        self.value = nn.Linear(hidden_dim, 1)
        
        self.optimizer = torch.optim.Adam(self.parameters(), lr=learning_rate)
        
        logger.info(f"Initialized Critic network: state_dim={state_dim}")

    def forward(self, state: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through critic.
        
        Args:
            state: State tensor of shape (batch_size, state_dim)
            
        Returns:
            State value tensor of shape (batch_size, 1)
        """
        x = self.shared(state)
        value = self.value(x)
        return value


class ActorCritic(nn.Module):
    """Combined Actor-Critic network with shared backbone."""
    
    def __init__(self,
                 state_dim: int = 12,
                 action_dim: int = 4,
                 hidden_dim: int = 256,
                 learning_rate: float = 3e-4):
        """
        Initialize actor-critic network.
        
        Args:
            state_dim: Dimension of state vector
            action_dim: Dimension of action vector
            hidden_dim: Hidden layer dimension
            learning_rate: Learning rate for optimizer
        """
        super().__init__()
        
        self.state_dim = state_dim
        self.action_dim = action_dim
        
        # Shared backbone
        self.shared = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh()
        )
        
        # Actor head
        self.actor_mean = nn.Linear(hidden_dim, action_dim)
        self.log_std = nn.Parameter(
            torch.zeros(action_dim),
            requires_grad=True
        )
        
        # Critic head
        self.critic_value = nn.Linear(hidden_dim, 1)
        
        self.optimizer = torch.optim.Adam(self.parameters(), lr=learning_rate)
        
        logger.info(f"Initialized ActorCritic network: "
                   f"state_dim={state_dim}, action_dim={action_dim}, "
                   f"hidden_dim={hidden_dim}")

    def forward(self, state: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        Forward pass through actor-critic.
        
        Args:
            state: State tensor
            
        Returns:
            Tuple of (action_mean, log_std, value)
        """
        x = self.shared(state)
        
        # Actor output
        mean = torch.tanh(self.actor_mean(x))
        log_std = self.log_std.expand_as(mean)
        
        # Critic output
        value = self.critic_value(x)
        
        return mean, log_std, value

    def get_action_value_and_log_prob(self, state: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        Get action, state value, and log probability.
        
        Args:
            state: State tensor
            
        Returns:
            Tuple of (action, value, log_prob)
        """
        mean, log_std, value = self.forward(state)
        std = torch.exp(log_std)
        
        # Sample action
        normal = torch.distributions.Normal(mean, std)
        action = normal.sample()
        log_prob = normal.log_prob(action).sum(dim=-1, keepdim=True)
        
        # Clip action
        action = torch.clamp(action, -1.0, 1.0)
        
        return action, value, log_prob

    def evaluate(self, state: torch.Tensor, action: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        Evaluate action value, log prob, and entropy.
        
        Args:
            state: State tensor
            action: Action tensor
            
        Returns:
            Tuple of (value, log_prob, entropy)
        """
        mean, log_std, value = self.forward(state)
        std = torch.exp(log_std)
        
        # Evaluate log probability
        normal = torch.distributions.Normal(mean, std)
        log_prob = normal.log_prob(action).sum(dim=-1, keepdim=True)
        entropy = normal.entropy().sum(dim=-1, keepdim=True)
        
        return value, log_prob, entropy

