"""
Training Validator
==================
Detects fake reinforcement learning behavior and validates training quality.

Features:
    - Multi-metric tracking (success rate, collision rate, path efficiency, target reach)
    - Reward component logging (distance, stability, collision, time penalties)
    - Action distribution monitoring with entropy-based repetition detection
    - Suspicious learning pattern detection
    - Replay logging (best/worst episodes)
    - Generalization test framework
    - Multi-criteria best model gating
"""

import math
import logging
import numpy as np
from collections import deque
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


# ─── Action Distribution Monitor ───────────────────────────────────────────────

class ActionMonitor:
    """Monitors action distributions to detect repetitive behavior."""

    def __init__(self, action_dim: int = 4, num_bins: int = 20):
        self.action_dim = action_dim
        self.num_bins = num_bins
        self.labels = ['vx', 'vy', 'vz', 'yaw_rate'][:action_dim]
        self.reset_episode()

    def reset_episode(self):
        """Reset per-episode buffers."""
        self._actions: List[np.ndarray] = []

    def record_action(self, action: np.ndarray):
        """Record a single action step."""
        self._actions.append(np.array(action, dtype=np.float32))

    def get_histograms(self) -> Dict[str, List[int]]:
        """Return histogram counts for each action dimension."""
        if not self._actions:
            return {label: [0] * self.num_bins for label in self.labels}
        actions = np.array(self._actions)
        histograms = {}
        for i, label in enumerate(self.labels):
            counts, _ = np.histogram(actions[:, i], bins=self.num_bins, range=(-1.0, 1.0))
            histograms[label] = counts.tolist()
        return histograms

    def get_entropy(self) -> float:
        """
        Compute average action entropy across dimensions.
        Low entropy = repetitive actions = suspicious.
        Returns value in [0, 1] where 1 = perfectly uniform.
        """
        if len(self._actions) < 2:
            return 1.0
        actions = np.array(self._actions)
        max_entropy = np.log(self.num_bins)
        if max_entropy == 0:
            return 1.0
        entropies = []
        for i in range(min(self.action_dim, actions.shape[1])):
            counts, _ = np.histogram(actions[:, i], bins=self.num_bins, range=(-1.0, 1.0))
            probs = counts / counts.sum()
            probs = probs[probs > 0]
            ent = -np.sum(probs * np.log(probs))
            entropies.append(ent / max_entropy)
        return float(np.mean(entropies))

    def get_action_std(self) -> Dict[str, float]:
        """Return per-dimension action std (low std = repetitive)."""
        if len(self._actions) < 2:
            return {label: 0.0 for label in self.labels}
        actions = np.array(self._actions)
        stds = {}
        for i, label in enumerate(self.labels):
            stds[label] = float(np.std(actions[:, i]))
        return stds


# ─── Replay Logger ──────────────────────────────────────────────────────────────

class ReplayLogger:
    """Keeps best and worst episode trajectories for comparison."""

    def __init__(self, keep_n: int = 3):
        self.keep_n = keep_n
        self.best_episodes: List[Dict] = []
        self.worst_episodes: List[Dict] = []

    def record_episode(self, episode: int, reward: float, length: int,
                       metrics: Optional[Dict] = None):
        """Record an episode summary."""
        entry = {
            'episode': episode,
            'reward': round(reward, 4),
            'length': length,
            'metrics': metrics or {},
        }
        # Maintain sorted best (descending) and worst (ascending)
        self.best_episodes.append(entry)
        self.best_episodes.sort(key=lambda e: e['reward'], reverse=True)
        self.best_episodes = self.best_episodes[:self.keep_n]

        self.worst_episodes.append(entry)
        self.worst_episodes.sort(key=lambda e: e['reward'])
        self.worst_episodes = self.worst_episodes[:self.keep_n]

    def get_summary(self) -> Dict:
        """Return best/worst episode summaries."""
        return {
            'best_episodes': list(self.best_episodes),
            'worst_episodes': list(self.worst_episodes),
        }


# ─── Training Validator ────────────────────────────────────────────────────────

class TrainingValidator:
    """
    Validates training quality and detects fake learning.

    Tracks multi-dimensional metrics, monitors action distributions,
    detects suspicious patterns, and gates best-model saves.
    """

    def __init__(self,
                 window_size: int = 50,
                 action_dim: int = 4,
                 entropy_threshold: float = 0.25,
                 max_collision_rate: float = 0.3,
                 min_success_rate: float = 0.1):
        """
        Args:
            window_size: Rolling window for metric averages
            action_dim: Number of action dimensions
            entropy_threshold: Below this → repetitive action warning
            max_collision_rate: Above this → collision rate unacceptable for best save
            min_success_rate: Below this → success too low for best save
        """
        self.window_size = window_size
        self.entropy_threshold = entropy_threshold
        self.max_collision_rate = max_collision_rate
        self.min_success_rate = min_success_rate

        # ── Rolling metric windows ──
        self.rewards = deque(maxlen=window_size)
        self.success_flags = deque(maxlen=window_size)
        self.collision_flags = deque(maxlen=window_size)
        self.path_efficiencies = deque(maxlen=window_size)
        self.target_reach_count = 0

        # ── Reward component tracking ──
        self.reward_components: Dict[str, deque] = {
            'distance': deque(maxlen=window_size),
            'stability': deque(maxlen=window_size),
            'collision': deque(maxlen=window_size),
            'time': deque(maxlen=window_size),
            'goal': deque(maxlen=window_size),
        }

        # ── Action monitor ──
        self.action_monitor = ActionMonitor(action_dim=action_dim)
        self.episode_entropies = deque(maxlen=window_size)

        # ── Replay logger ──
        self.replay_logger = ReplayLogger(keep_n=3)

        # ── Warning history ──
        self.warnings: List[Dict] = []
        self.episode_count = 0

        # ── Snapshot for trend detection ──
        self._prev_avg_reward: Optional[float] = None
        self._prev_success_rate: Optional[float] = None

        logger.info("TrainingValidator initialized")

    # ─── Per-Episode Recording ──────────────────────────────────────────────

    def record_episode(self,
                       episode: int,
                       reward: float,
                       success: bool,
                       collision: bool,
                       path_length: float,
                       straight_line_dist: float,
                       episode_length: int,
                       reward_breakdown: Optional[Dict] = None):
        """
        Record one completed episode.

        Args:
            episode: Episode number
            reward: Total reward
            success: Whether target was reached
            collision: Whether collision occurred
            path_length: Actual path length traveled
            straight_line_dist: Straight-line distance to target
            episode_length: Number of steps
            reward_breakdown: Optional dict with component rewards
        """
        self.episode_count = episode
        self.rewards.append(reward)
        self.success_flags.append(1 if success else 0)
        self.collision_flags.append(1 if collision else 0)

        if success:
            self.target_reach_count += 1

        # Path efficiency: 1.0 = perfect, lower = wasted movement
        if path_length > 0 and straight_line_dist > 0:
            efficiency = min(1.0, straight_line_dist / path_length)
        else:
            efficiency = 0.0
        self.path_efficiencies.append(efficiency)

        # Store reward components
        if reward_breakdown:
            for key in self.reward_components:
                if key in reward_breakdown:
                    self.reward_components[key].append(reward_breakdown[key])

        # Store action entropy for this episode
        entropy = self.action_monitor.get_entropy()
        self.episode_entropies.append(entropy)

        # Replay logging
        self.replay_logger.record_episode(
            episode=episode, reward=reward, length=episode_length,
            metrics={'success': success, 'collision': collision,
                     'path_efficiency': round(efficiency, 4)}
        )

        # Reset action monitor for next episode
        self.action_monitor.reset_episode()

    def record_action(self, action: np.ndarray):
        """Record an action step (delegate to ActionMonitor)."""
        self.action_monitor.record_action(action)

    # ─── Metrics ────────────────────────────────────────────────────────────

    def get_success_rate(self) -> float:
        """Rolling success rate [0, 1]."""
        if not self.success_flags:
            return 0.0
        return float(np.mean(self.success_flags))

    def get_collision_rate(self) -> float:
        """Rolling collision rate [0, 1]."""
        if not self.collision_flags:
            return 0.0
        return float(np.mean(self.collision_flags))

    def get_avg_reward(self) -> float:
        if not self.rewards:
            return 0.0
        return float(np.mean(self.rewards))

    def get_avg_path_efficiency(self) -> float:
        if not self.path_efficiencies:
            return 0.0
        return float(np.mean(self.path_efficiencies))

    def get_reward_breakdown(self) -> Dict[str, float]:
        """Average reward component values."""
        breakdown = {}
        for key, buf in self.reward_components.items():
            breakdown[key] = float(np.mean(buf)) if buf else 0.0
        return breakdown

    def get_metrics(self) -> Dict:
        """Full metrics snapshot."""
        return {
            'success_rate': round(self.get_success_rate(), 4),
            'collision_rate': round(self.get_collision_rate(), 4),
            'avg_reward': round(self.get_avg_reward(), 4),
            'path_efficiency': round(self.get_avg_path_efficiency(), 4),
            'target_reach_count': self.target_reach_count,
            'episode_count': self.episode_count,
            'action_entropy': round(float(np.mean(self.episode_entropies)) if self.episode_entropies else 1.0, 4),
        }

    # ─── Anomaly Detection ──────────────────────────────────────────────────

    def detect_anomalies(self) -> List[Dict]:
        """
        Run all anomaly detectors and return list of warnings.

        Returns:
            List of {type, severity, message, episode} dicts
        """
        new_warnings = []

        # 1. Repetitive actions
        if len(self.episode_entropies) >= 5:
            recent_entropy = float(np.mean(list(self.episode_entropies)[-5:]))
            if recent_entropy < self.entropy_threshold:
                new_warnings.append({
                    'type': 'repetitive_actions',
                    'severity': 'high',
                    'message': f'Action entropy critically low ({recent_entropy:.3f}). '
                               f'Agent may be stuck in repetitive behavior.',
                    'episode': self.episode_count,
                })

        # 2. Reward increase without success increase
        curr_avg_reward = self.get_avg_reward()
        curr_success = self.get_success_rate()

        if self._prev_avg_reward is not None and self._prev_success_rate is not None:
            reward_change = curr_avg_reward - self._prev_avg_reward
            success_change = curr_success - self._prev_success_rate

            # Reward improved significantly but success didn't
            if (self._prev_avg_reward != 0 and
                    reward_change / (abs(self._prev_avg_reward) + 1e-8) > 0.2 and
                    success_change <= 0):
                new_warnings.append({
                    'type': 'reward_without_success',
                    'severity': 'high',
                    'message': f'Reward improved {reward_change:+.2f} but success rate '
                               f'unchanged/declined ({success_change:+.3f}). '
                               f'Possible reward hacking.',
                    'episode': self.episode_count,
                })

        # 3. Collision immunity — high reward despite high collision rate
        if len(self.rewards) >= 10:
            collision_rate = self.get_collision_rate()
            if collision_rate > 0.5 and curr_avg_reward > 0:
                new_warnings.append({
                    'type': 'collision_immunity',
                    'severity': 'medium',
                    'message': f'Positive reward ({curr_avg_reward:.2f}) despite '
                               f'high collision rate ({collision_rate:.1%}). '
                               f'Reward function may have exploit.',
                    'episode': self.episode_count,
                })

        # Update previous snapshots (every 10 episodes)
        if self.episode_count % 10 == 0:
            self._prev_avg_reward = curr_avg_reward
            self._prev_success_rate = curr_success

        # Store warnings
        self.warnings.extend(new_warnings)
        # Keep last 50 warnings
        self.warnings = self.warnings[-50:]

        return new_warnings

    # ─── Multi-Criteria Best Save Gate ──────────────────────────────────────

    def should_save_best(self, metrics: Dict, prev_best_reward: float) -> bool:
        """
        Multi-criteria gate for best model save.

        Returns True only if:
            - reward improves over previous best
            - success_rate >= min threshold (or improves)
            - collision_rate <= max threshold

        Args:
            metrics: Current training metrics with 'reward' key
            prev_best_reward: Previous best reward value
        """
        reward = metrics.get('reward', 0.0)
        if reward <= prev_best_reward:
            return False

        success_rate = self.get_success_rate()
        collision_rate = self.get_collision_rate()

        # Success rate must be acceptable
        if success_rate < self.min_success_rate and self.episode_count > 50:
            logger.info(f"[Validator] Best save blocked: success_rate "
                        f"{success_rate:.3f} < {self.min_success_rate}")
            return False

        # Collision rate must be acceptable
        if collision_rate > self.max_collision_rate:
            logger.info(f"[Validator] Best save blocked: collision_rate "
                        f"{collision_rate:.3f} > {self.max_collision_rate}")
            return False

        # Check for active high-severity warnings
        recent_high = [w for w in self.warnings[-5:]
                       if w.get('severity') == 'high']
        if recent_high:
            logger.info(f"[Validator] Best save blocked: {len(recent_high)} "
                        f"active high-severity warnings")
            return False

        return True

    # ─── Generalization Test ────────────────────────────────────────────────

    def run_generalization_test(self, agent, env,
                                num_episodes: int = 5) -> Dict:
        """
        Run episodes with randomized conditions to test generalization.

        Args:
            agent: PPOAgent
            env: DroneEnv (must support config overrides)
            num_episodes: Number of test episodes

        Returns:
            Dict with success_rate, collision_rate, avg_reward
        """
        results = {'rewards': [], 'successes': [], 'collisions': []}

        for ep in range(num_episodes):
            try:
                # Attempt to reset with random perturbations
                obs, info = env.reset(seed=ep + 10000, options={
                    'random_obstacles': True,
                    'random_wind': True,
                    'random_target_speed': True,
                })
            except TypeError:
                # Env doesn't support options — use normal reset
                obs, info = env.reset(seed=ep + 10000)

            episode_reward = 0.0
            done = False
            while not done:
                action, _ = agent.select_action(obs)
                obs, reward, terminated, truncated, info = env.step(action)
                episode_reward += reward
                done = terminated or truncated

            results['rewards'].append(episode_reward)
            results['successes'].append(info.get('success', False))
            results['collisions'].append(info.get('collision', False))

        return {
            'num_episodes': num_episodes,
            'avg_reward': float(np.mean(results['rewards'])),
            'success_rate': float(np.mean(results['successes'])),
            'collision_rate': float(np.mean(results['collisions'])),
        }

    # ─── Dashboard Status ───────────────────────────────────────────────────

    def get_validation_status(self) -> Dict:
        """Full validation status for dashboard."""
        return {
            'metrics': self.get_metrics(),
            'warnings': list(self.warnings[-10:]),
            'reward_breakdown': self.get_reward_breakdown(),
            'action_summary': {
                'entropy': round(float(np.mean(self.episode_entropies))
                                 if self.episode_entropies else 1.0, 4),
                'histograms': self.action_monitor.get_histograms(),
                'std': self.action_monitor.get_action_std(),
            },
            'replay': self.replay_logger.get_summary(),
        }
