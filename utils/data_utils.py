"""
Data Processing Utilities
==========================
Common data preprocessing and normalization functions.

Includes:
    - State normalization
    - Action denormalization
    - Data validation
    - Batch processing
"""

import numpy as np
from typing import Tuple


class StateNormalizer:
    """Normalize state observations to standard range."""
    
    def __init__(self, obs_dim: int):
        """Initialize normalizer."""
        self.obs_dim = obs_dim
        self.mean = np.zeros(obs_dim)
        self.std = np.ones(obs_dim)
    
    def normalize(self, state: np.ndarray) -> np.ndarray:
        """Normalize state to zero mean, unit variance."""
        return (state - self.mean) / (self.std + 1e-8)
    
    def denormalize(self, state: np.ndarray) -> np.ndarray:
        """Denormalize state back to original scale."""
        return state * self.std + self.mean


class ActionDenormalizer:
    """Convert normalized actions to physical control commands."""
    
    def __init__(self, action_limits: Tuple[np.ndarray, np.ndarray]):
        """
        Initialize denormalizer.
        
        Args:
            action_limits: Tuple of (min_actions, max_actions)
        """
        self.min_actions = action_limits[0]
        self.max_actions = action_limits[1]
    
    def denormalize(self, normalized_action: np.ndarray) -> np.ndarray:
        """Convert normalized action [-1, 1] to physical command."""
        return (
            (normalized_action + 1) / 2 * (self.max_actions - self.min_actions)
            + self.min_actions
        )

