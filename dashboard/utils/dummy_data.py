"""
Dummy Data Generator
====================
Generates realistic dummy data for dashboard testing.
Simulates progressive training improvement over episodes.
Includes smooth drone movement and flight path tracking.
"""

import math
import random
import time
from datetime import datetime
from typing import Dict, List


class DummyDataStore:
    """Stores and updates dummy training and system data."""

    def __init__(self):
        """Initialize dummy data."""
        self.episode = 0
        self.total_episodes = 500
        self.total_steps_trained = 0
        self.rewards_history: List[Dict] = []
        self.losses_history: List[Dict] = []
        self.success_rates_history: List[Dict] = []
        self.start_time = time.time()
        self.collision_count = 0
        self.last_save_time = datetime.now().isoformat()
        self.checkpoint_name = "ppo_drone_v1.pth"

        # ── Persistent drone state (smooth movement) ──
        self.drone_position = {'x': 0.0, 'y': 0.0, 'z': 15.0}
        self.drone_velocity = {'vx': 0.0, 'vy': 0.0, 'vz': 0.0}
        self.drone_speed = 0.0
        self.orientation = {'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0}

        # ── Flight path history (server-side) ──
        self.flight_path: List[Dict] = [
            {'x': 0.0, 'y': 0.0, 'z': 15.0, 'timestamp': time.time()}
        ]
        self.MAX_FLIGHT_PATH = 200

        # ── Target & obstacles ──
        self.target_position = {'x': 35.0, 'y': 30.0, 'z': 25.0}
        self.obstacles = [
            {'x': 10.0, 'y': 15.0, 'z': 12.0, 'radius': 4.0, 'height': 12.0},
            {'x': -8.0, 'y': 5.0, 'z': 18.0, 'radius': 5.0, 'height': 18.0},
            {'x': 20.0, 'y': -10.0, 'z': 10.0, 'radius': 3.5, 'height': 10.0},
            {'x': -15.0, 'y': 25.0, 'z': 8.0, 'radius': 3.0, 'height': 8.0},
            {'x': 25.0, 'y': 20.0, 'z': 22.0, 'radius': 4.5, 'height': 22.0},
        ]

        # Initialize some history
        self._init_history()

    def _init_history(self):
        """Initialize history with some initial data points."""
        for i in range(10):
            reward = -10.0 + i * 0.5 + random.uniform(-2, 2)
            self.rewards_history.append({
                'episode': i + 1,
                'reward': round(reward, 4),
                'timestamp': time.time() - (100 - i) * 10,
            })

            loss = 1.0 - (i * 0.05) + random.uniform(-0.05, 0.05)
            self.losses_history.append({
                'episode': i + 1,
                'loss': round(max(0.1, loss), 6),
                'timestamp': time.time() - (100 - i) * 10,
            })

            success_rate = (i * 5) + random.uniform(-2, 2)
            self.success_rates_history.append({
                'episode': i + 1,
                'success_rate': round(max(0, min(100, success_rate)), 2),
                'timestamp': time.time() - (100 - i) * 10,
            })

        self.episode = 10
        self.total_steps_trained = 10 * 1000
        self.collision_count = random.randint(3, 12)

        # Seed flight path with initial points
        for i in range(5):
            self.flight_path.append({
                'x': random.uniform(-2, 2),
                'y': random.uniform(-2, 2),
                'z': 15.0 + random.uniform(-1, 1),
                'timestamp': time.time() - (5 - i) * 3,
            })

    def _update_drone_movement(self):
        """Smoothly move the drone toward target with obstacle avoidance and noise."""
        pos = self.drone_position
        target = self.target_position

        # Direction to target
        dx = target['x'] - pos['x']
        dy = target['y'] - pos['y']
        dz = target['z'] - pos['z']
        dist = math.sqrt(dx**2 + dy**2 + dz**2)

        if dist > 0.5:
            # Normalize and apply speed
            speed = min(3.0, dist * 0.15)  # Proportional speed, capped
            nx, ny, nz = dx / dist, dy / dist, dz / dist

            # Add exploration noise (more early, less as training progresses)
            progress = self.episode / max(1, self.total_episodes)
            noise_scale = 2.5 * (1.0 - progress * 0.7)

            vx = nx * speed + random.uniform(-noise_scale, noise_scale)
            vy = ny * speed + random.uniform(-noise_scale, noise_scale)
            vz = nz * speed * 0.5 + random.uniform(-noise_scale * 0.3, noise_scale * 0.3)

            # Update position
            pos['x'] = round(pos['x'] + vx, 2)
            pos['y'] = round(pos['y'] + vy, 2)
            pos['z'] = round(max(2.0, min(60.0, pos['z'] + vz)), 2)  # Clamp altitude

            # Store velocity
            self.drone_velocity = {
                'vx': round(vx, 4),
                'vy': round(vy, 4),
                'vz': round(vz, 4),
            }
            self.drone_speed = round(math.sqrt(vx**2 + vy**2 + vz**2), 2)

            # Update orientation based on movement
            self.orientation['yaw'] = round(math.degrees(math.atan2(vy, vx)), 2)
            self.orientation['pitch'] = round(math.degrees(math.atan2(vz, math.sqrt(vx**2 + vy**2))), 2)
            self.orientation['roll'] = round(random.uniform(-12, 12) * (1.0 - progress * 0.5), 2)
        else:
            # Near target — reset to a new random starting position (next episode)
            self.drone_position = {
                'x': round(random.uniform(-20, 5), 2),
                'y': round(random.uniform(-20, 5), 2),
                'z': round(random.uniform(8, 20), 2),
            }
            # New random target
            self.target_position = {
                'x': round(random.uniform(15, 40), 2),
                'y': round(random.uniform(15, 40), 2),
                'z': round(random.uniform(15, 35), 2),
            }
            self.drone_speed = 0.0
            self.drone_velocity = {'vx': 0.0, 'vy': 0.0, 'vz': 0.0}
            # Clear flight path for new episode
            self.flight_path = [{'x': self.drone_position['x'],
                                 'y': self.drone_position['y'],
                                 'z': self.drone_position['z'],
                                 'timestamp': time.time()}]

        # Record flight path
        self.flight_path.append({
            'x': pos['x'],
            'y': pos['y'],
            'z': pos['z'],
            'timestamp': time.time(),
        })
        if len(self.flight_path) > self.MAX_FLIGHT_PATH:
            self.flight_path = self.flight_path[-self.MAX_FLIGHT_PATH:]

    def update(self):
        """Update dummy data to simulate training progress."""
        self.episode = min(self.episode + 1, self.total_episodes)
        self.total_steps_trained += random.randint(800, 1200)

        # Reward improves over time with noise
        progress = self.episode / self.total_episodes
        base_reward = -10.0 + progress * 18.0
        reward = base_reward + random.uniform(-3, 3)
        self.rewards_history.append({
            'episode': self.episode,
            'reward': round(reward, 4),
            'timestamp': time.time(),
        })
        if len(self.rewards_history) > 50:
            self.rewards_history = self.rewards_history[-50:]

        # Loss decreases over time
        base_loss = 1.0 - progress * 0.75
        loss = max(0.03, base_loss + random.uniform(-0.1, 0.1))
        self.losses_history.append({
            'episode': self.episode,
            'loss': round(loss, 6),
            'timestamp': time.time(),
        })
        if len(self.losses_history) > 50:
            self.losses_history = self.losses_history[-50:]

        # Success rate improves over time
        base_success = progress * 85.0
        success_rate = max(0, min(100, base_success + random.uniform(-10, 10)))
        self.success_rates_history.append({
            'episode': self.episode,
            'success_rate': round(success_rate, 2),
            'timestamp': time.time(),
        })
        if len(self.success_rates_history) > 50:
            self.success_rates_history = self.success_rates_history[-50:]

        # Occasional collisions
        if random.random() < 0.3:
            self.collision_count += 1

        # Smooth drone movement
        self._update_drone_movement()

    def get_training_metrics(self) -> Dict:
        """Get current training metrics."""
        recent = self.rewards_history[-10:] if self.rewards_history else []
        avg_reward = sum(r['reward'] for r in recent) / len(recent) if recent else 0
        current_loss = self.losses_history[-1]['loss'] if self.losses_history else 0
        success_rate = self.success_rates_history[-1]['success_rate'] if self.success_rates_history else 0

        elapsed = int(time.time() - self.start_time)
        hours, remainder = divmod(elapsed, 3600)
        minutes = remainder // 60

        return {
            'current_episode': self.episode,
            'total_episodes': self.total_episodes,
            'current_reward': self.rewards_history[-1]['reward'] if self.rewards_history else 0,
            'average_reward': round(avg_reward, 4),
            'current_loss': current_loss,
            'success_rate': success_rate,
            'collision_count': self.collision_count,
            'learning_rate': 3e-4,
            'total_steps': self.total_steps_trained,
            'elapsed_time': f"{hours}h {minutes}m",
            'training_status': 'Running',
        }

    def get_drone_status(self) -> Dict:
        """Get current drone telemetry (uses persistent state, not random)."""
        pos = self.drone_position
        target = self.target_position

        # Distance to target
        target_dist = math.sqrt(
            (pos['x'] - target['x'])**2 +
            (pos['y'] - target['y'])**2 +
            (pos['z'] - target['z'])**2
        )

        # Distance to nearest obstacle
        obstacle_dist = float('inf')
        for obs in self.obstacles:
            d = math.sqrt(
                (pos['x'] - obs['x'])**2 +
                (pos['y'] - obs['y'])**2 +
                (pos['z'] - obs.get('z', 10))**2
            ) - obs.get('radius', 3.0)
            obstacle_dist = min(obstacle_dist, max(0, d))

        return {
            'position': {
                'x': pos['x'],
                'y': pos['y'],
                'z': pos['z'],
            },
            'velocity': self.drone_speed,
            'velocity_components': self.drone_velocity,
            'yaw': self.orientation['yaw'],
            'roll': self.orientation['roll'],
            'pitch': self.orientation['pitch'],
            'altitude': pos['z'],
            'target_distance': round(target_dist, 2),
            'obstacle_distance': round(obstacle_dist, 2),
        }

    def get_action_output(self) -> Dict:
        """Get current AI action output."""
        return {
            'vx': self.drone_velocity.get('vx', 0.0),
            'vy': self.drone_velocity.get('vy', 0.0),
            'vz': self.drone_velocity.get('vz', 0.0),
            'yaw_rate': round(random.uniform(-45, 45), 4),
        }

    def get_environment_status(self) -> Dict:
        """Get environment connection status."""
        return {
            'simulator_connected': True,
            'mavsdk_connected': True,
            'sensor_status': 'OK' if random.random() > 0.05 else 'DEGRADED',
            'policy_loaded': True,
        }

    def get_model_info(self) -> Dict:
        """Get model checkpoint information (matches CheckpointManager.get_status)."""
        progress = self.episode / max(1, self.total_episodes)
        best_reward = max((r['reward'] for r in self.rewards_history), default=0)
        best_ep = max(
            (r for r in self.rewards_history),
            key=lambda r: r['reward'],
            default={'episode': 0}
        )['episode']

        # Simulate archive history at every 100 episodes
        archives = []
        for ep in range(100, self.episode + 1, 100):
            archives.append({
                'episode': ep,
                'filename': f'checkpoint_ep{ep}.pt',
                'reward': round(-10.0 + (ep / self.total_episodes) * 18.0 + random.uniform(-2, 2), 4),
                'timestamp': datetime.now().isoformat(),
            })

        return {
            'checkpoint_name': self.checkpoint_name,
            'total_steps_trained': self.episode * 200,
            'last_save_time': getattr(self, 'last_save_time', datetime.now().isoformat()),
            'loaded_model': self.checkpoint_name if progress > 0 else None,
            'best_model': {
                'filename': 'checkpoint_best.pt',
                'episode': best_ep,
                'reward': round(best_reward, 4),
            },
            'archive_history': archives,
            'last_stable_checkpoint': {
                'filename': self.checkpoint_name,
                'timestamp': getattr(self, 'last_save_time', datetime.now().isoformat()),
            },
        }

    def get_logs(self, log_type: str = 'all', limit: int = 8) -> List[Dict]:
        """Get latest logs."""
        logs = []

        if log_type in ['training', 'all']:
            logs.extend([
                {'type': 'training', 'message': f'Episode {self.episode}: Reward = {self.rewards_history[-1]["reward"]:.4f}', 'timestamp': datetime.now().isoformat()},
                {'type': 'training', 'message': f'Loss: {self.losses_history[-1]["loss"]:.6f}', 'timestamp': datetime.now().isoformat()},
                {'type': 'training', 'message': f'Success Rate: {self.success_rates_history[-1]["success_rate"]:.2f}%', 'timestamp': datetime.now().isoformat()},
            ])

        if log_type in ['control', 'all']:
            v = self.drone_velocity
            logs.extend([
                {'type': 'control', 'message': f'Velocity cmd: vx={v["vx"]:.2f} vy={v["vy"]:.2f} vz={v["vz"]:.2f}', 'timestamp': datetime.now().isoformat()},
                {'type': 'control', 'message': 'Motors armed — flight mode OFFBOARD', 'timestamp': datetime.now().isoformat()},
            ])

        if log_type in ['sensor', 'all']:
            alt = self.drone_position['z']
            logs.extend([
                {'type': 'sensor', 'message': f'Altitude: {alt:.2f}m | GPS lock: 3D | Satellites: {random.randint(8,14)}', 'timestamp': datetime.now().isoformat()},
                {'type': 'sensor', 'message': 'IMU calibrated — all sensors nominal', 'timestamp': datetime.now().isoformat()},
            ])

        return logs[:limit]

    def get_visualization_data(self) -> Dict:
        """Get complete visualization data (drone state, obstacles, target, flight path)."""
        drone_status = self.get_drone_status()
        return {
            'drone': drone_status,
            'obstacles': self.obstacles,
            'target': self.target_position,
            'flight_path': self.flight_path[-100:],  # Last 100 points
        }

    def get_validation_status(self) -> Dict:
        """Get simulated training validation metrics and fake learning warnings."""
        progress = self.episode / max(1, self.total_episodes)
        
        # Simulate reward breakdown
        reward_breakdown = {
            'goal': round(20.0 * progress, 4),
            'distance': round(5.0 * progress, 4),
            'stability': round(-2.0 * (1 - progress), 4),
            'collision': round(-10.0 * (1 - progress), 4),
            'time': round(-1.0, 4),
            'action_smoothness': round(-0.5 * (1 - progress), 4),
            'oscillation': 0.0,
        }
        
        # Simulate action distributions (histograms)
        action_summary = {
            'entropy': round(0.1 + (0.8 * progress), 4),  # Improves over time
            'std': {'vx': 0.5, 'vy': 0.5, 'vz': 0.2, 'yaw_rate': 0.8},
            'histograms': {
                'vx': [random.randint(0, 50) for _ in range(20)],
                'vy': [random.randint(0, 50) for _ in range(20)],
                'vz': [random.randint(0, 50) for _ in range(20)],
                'yaw_rate': [random.randint(0, 50) for _ in range(20)]
            }
        }
        
        # Simulate warnings
        warnings = []
        if self.episode > 50 and progress < 0.3:
            warnings.append({
                'type': 'repetitive_actions',
                'severity': 'high',
                'message': 'Action entropy critically low (0.15). Agent may be stuck in repetitive behavior.',
                'episode': self.episode
            })
        elif self.episode > 100 and random.random() < 0.1:
            warnings.append({
                'type': 'reward_without_success',
                'severity': 'high',
                'message': 'Reward improved +5.20 but success rate declined. Possible reward hacking.',
                'episode': self.episode
            })
            
        # Simulate replay tracking
        replay = {
            'best_episodes': [
                {'episode': e, 'reward': round(20.0 + e*0.1, 4), 'length': 200, 'metrics': {'success': True, 'collision': False}}
                for e in [100, 250, max(1, self.episode)]
            ],
            'worst_episodes': [
                {'episode': e, 'reward': round(-50.0 + e*0.01, 4), 'length': 50, 'metrics': {'success': False, 'collision': True}}
                for e in [10, 25, 40]
            ]
        }
        
        return {
            'metrics': {
                'success_rate': self.success_rates_history[-1]['success_rate'] / 100.0 if self.success_rates_history else 0.0,
                'collision_rate': round((self.collision_count / max(1, self.episode)), 4),
                'avg_reward': round(self.rewards_history[-1]['reward'], 4) if self.rewards_history else 0.0,
                'path_efficiency': round(0.4 + (0.5 * progress), 4),
                'target_reach_count': int(self.episode * progress * 0.1),
                'episode_count': self.episode,
                'action_entropy': action_summary['entropy']
            },
            'warnings': warnings,
            'reward_breakdown': reward_breakdown,
            'action_summary': action_summary,
            'replay': replay
        }

    def get_intelligence_status(self) -> Dict:
        """Get simulated training intelligence data (health score, tracking decision)."""
        progress = self.episode / max(1, self.total_episodes)
        
        # Base health starts at 50, wanders up to 95 if no warnings
        base_health = 50.0 + (35.0 * progress)
        warnings = self.get_validation_status()['warnings']
        
        # Penalize health if there are warnings
        health_score = max(0.0, base_health - (len(warnings) * 15.0))
        
        # Simulate risk
        risk_level = 'LOW'
        if len(warnings) > 0:
            risk_level = 'MEDIUM'
        if health_score < 40.0:
            risk_level = 'HIGH'
            
        trend = 'IMPROVING'
        decision = 'CONTINUE'
        reason = "Training is stable and improving."
        
        if health_score < 40.0:
            trend = 'DEGRADING'
            decision = 'ROLLBACK'
            reason = "Health score critical. Automatically initiating rollback."
        elif 40.0 <= health_score < 60.0:
            trend = 'STAGNANT'
            if progress > 0.5:
                decision = 'PAUSE'
                reason = "Training has stagnated. Manual review suggested."

        return {
            'health_score': round(health_score, 1),
            'trend': trend,
            'risk_level': risk_level,
            'decision': decision,
            'reason': reason
        }


# Global singleton
_dummy_store = DummyDataStore()


def get_dummy_store() -> DummyDataStore:
    """Get the global dummy data store."""
    return _dummy_store
