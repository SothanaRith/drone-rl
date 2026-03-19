"""
Default Configuration
=====================
System-wide default parameters and settings.

Can be overridden by environment-specific or experiment-specific configs.
"""

# ==================== SIMULATOR SETTINGS ====================
SIMULATOR_CONFIG = {
    "gazebo_enabled": True,
    "gazebo_world": "drone_world",
    "ardupilot_sitl_enabled": True,
    "ardupilot_vehicle_type": "copter",
    "ardupilot_sitl_port": 5760,
}

# ==================== ENVIRONMENT SETTINGS ====================
ENV_CONFIG = {
    "max_episode_steps": 500,
    "observation_dim": 12,
    "action_dim": 4,
    "task_type": "hover",  # hover, navigate, follow_trajectory, etc.
}

# ==================== NETWORK ARCHITECTURE ====================
NETWORK_CONFIG = {
    "actor_hidden_dim": 256,
    "critic_hidden_dim": 256,
    "activation": "relu",
}

# ==================== TRAINING HYPERPARAMETERS ====================
TRAINING_CONFIG = {
    "algorithm": "ppo",  # ppo, sac, a2c, etc.
    "num_episodes": 1000,
    "learning_rate": 3e-4,
    "batch_size": 64,
    "gamma": 0.99,  # Discount factor
    "gae_lambda": 0.95,  # GAE parameter
    "entropy_coef": 0.01,
    "grad_clip": 0.5,
}

# ==================== REWARD PARAMETERS ====================
REWARD_CONFIG = {
    "position_reward_weight": 1.0,
    "velocity_reward_weight": 0.5,
    "action_penalty_weight": 0.1,
    "collision_penalty": -10.0,
}

# ==================== LOGGING & CHECKPOINTING ====================
LOG_CONFIG = {
    "log_dir": "./logs",
    "checkpoint_dir": "./checkpoints",
    "log_interval": 10,  # Log every N episodes
    "checkpoint_interval": 100,  # Checkpoint every N episodes
}

# ==================== MODEL CHECKPOINT MANAGEMENT ====================
CHECKPOINT_CONFIG = {
    "models_dir": "./models",
    "save_interval": 10,        # Save latest every N episodes
    "archive_interval": 100,    # Archive every N episodes
}


def get_config() -> dict:
    """Return complete configuration dictionary."""
    return {
        "simulator": SIMULATOR_CONFIG,
        "env": ENV_CONFIG,
        "network": NETWORK_CONFIG,
        "training": TRAINING_CONFIG,
        "reward": REWARD_CONFIG,
        "logging": LOG_CONFIG,
        "checkpoint": CHECKPOINT_CONFIG,
    }

