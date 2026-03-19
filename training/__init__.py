"""
Training Module
===============
PPO training pipeline for autonomous drone control.

Components:
    - Training loop (episode collection)
    - Reward tracking and logging
    - Checkpoint management
    - Training metrics and visualization
"""

from training.train import train_agent

__all__ = [
    'train_agent',
]
