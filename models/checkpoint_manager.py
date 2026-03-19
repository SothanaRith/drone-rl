"""
Checkpoint Manager
==================
Research-lab level model save/load system.

Features:
    - Structured folder hierarchy (latest, best, archive, metadata, failed)
    - Pre-save validation (NaN reward, corrupted weights)
    - Metadata JSON per checkpoint
    - Load by latest, best, or archived episode
    - Status reporting for dashboard integration
"""

import json
import math
import shutil
import logging
import time
import torch
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)


class CheckpointManager:
    """Manages model checkpoints with validation, archiving, and metadata."""

    SUBDIRS = ['latest', 'best', 'archive', 'metadata', 'failed']

    def __init__(self,
                 models_dir: str = './models',
                 save_interval: int = 10,
                 archive_interval: int = 100):
        """
        Initialize checkpoint manager.

        Args:
            models_dir: Root directory for all model files
            save_interval: Save latest checkpoint every N episodes
            archive_interval: Archive checkpoint every N episodes
        """
        self.root = Path(models_dir)
        self.save_interval = save_interval
        self.archive_interval = archive_interval

        # State tracking
        self.best_reward: float = -math.inf
        self.best_episode: int = 0
        self.loaded_model: Optional[str] = None
        self.last_stable: Optional[str] = None
        self.last_stable_time: Optional[str] = None
        self.archive_history: List[Dict] = []

        # Create directory structure
        for sub in self.SUBDIRS:
            (self.root / sub).mkdir(parents=True, exist_ok=True)

        # Load existing state if present
        self._restore_state()

        logger.info(f"CheckpointManager initialized: {self.root}")

    # ─── Save Methods ───────────────────────────────────────────────────────

    def save_latest(self, agent, episode: int, metrics: Dict) -> bool:
        """
        Save latest checkpoint (overwrites previous).

        Args:
            agent: PPOAgent instance
            episode: Current episode number
            metrics: Dict with reward, collision_rate, learning_rate etc.

        Returns:
            True if saved successfully, False if validation failed
        """
        if episode % self.save_interval != 0:
            return False

        state_dict = agent.network.state_dict()
        reward = metrics.get('reward', 0.0)

        if not self._validate_checkpoint(state_dict, reward, episode, 'latest'):
            return False

        path = self.root / 'latest' / 'checkpoint_latest.pt'
        torch.save(state_dict, path)
        self._write_metadata('latest', episode, metrics)

        self.last_stable = 'checkpoint_latest.pt'
        self.last_stable_time = datetime.now().isoformat()
        self._persist_state()

        logger.info(f"[Checkpoint] Latest saved — episode {episode}")
        return True

    def save_best(self, agent, episode: int, metrics: Dict,
                  validator=None) -> bool:
        """
        Save best checkpoint only when quality criteria are met.

        When a validator is provided, uses multi-criteria gating:
            - reward improves
            - success_rate acceptable
            - collision_rate acceptable
            - no active high-severity warnings

        Args:
            agent: PPOAgent instance
            episode: Current episode number
            metrics: Dict with reward, collision_rate, learning_rate etc.
            validator: Optional TrainingValidator for multi-criteria gating

        Returns:
            True if new best was saved, False otherwise
        """
        reward = metrics.get('reward', 0.0)

        # Multi-criteria gate via validator, or simple reward comparison
        if validator is not None:
            if not validator.should_save_best(metrics, self.best_reward):
                return False
        else:
            if reward <= self.best_reward:
                return False

        state_dict = agent.network.state_dict()

        if not self._validate_checkpoint(state_dict, reward, episode, 'best'):
            return False

        # ─── Rollback Ladder ───
        # Shift older best models down before saving the new one
        best_dir = self.root / 'best'
        path_3 = best_dir / 'checkpoint_best_3.pt'
        path_2 = best_dir / 'checkpoint_best_2.pt'
        path_1 = best_dir / 'checkpoint_best.pt'

        if path_2.exists():
            shutil.move(str(path_2), str(path_3))
        if path_1.exists():
            shutil.move(str(path_1), str(path_2))

        # Save new best
        torch.save(state_dict, path_1)
        self._write_metadata('best', episode, metrics)

        self.best_reward = reward
        self.best_episode = episode
        self.last_stable = 'checkpoint_best.pt'
        self.last_stable_time = datetime.now().isoformat()
        self._persist_state()

        logger.info(f"[Checkpoint] New best saved — episode {episode}, reward {reward:.4f}")
        return True

    def save_archive(self, agent, episode: int, metrics: Dict) -> bool:
        """
        Archive checkpoint at fixed interval (never overwritten).

        Args:
            agent: PPOAgent instance
            episode: Current episode number
            metrics: Dict with reward, collision_rate, learning_rate etc.

        Returns:
            True if archived, False if not at interval or validation failed
        """
        if episode % self.archive_interval != 0:
            return False

        state_dict = agent.network.state_dict()
        reward = metrics.get('reward', 0.0)

        if not self._validate_checkpoint(state_dict, reward, episode, 'archive'):
            return False

        filename = f'checkpoint_ep{episode}.pt'
        path = self.root / 'archive' / filename
        torch.save(state_dict, path)
        self._write_metadata(f'archive_ep{episode}', episode, metrics)

        ts = datetime.now().isoformat()
        self.archive_history.append({
            'episode': episode,
            'filename': filename,
            'reward': reward,
            'timestamp': ts,
        })
        self.last_stable = filename
        self.last_stable_time = ts
        self._persist_state()

        logger.info(f"[Checkpoint] Archived — episode {episode}")
        return True

    # ─── Load Methods ───────────────────────────────────────────────────────

    def load_latest(self, agent) -> Dict:
        """
        Load latest checkpoint.

        Returns:
            Metadata dict of loaded checkpoint

        Raises:
            FileNotFoundError: If no latest checkpoint exists
        """
        path = self.root / 'latest' / 'checkpoint_latest.pt'
        if not path.exists():
            raise FileNotFoundError("No latest checkpoint found")

        agent.network.load_state_dict(
            torch.load(path, map_location=agent.device, weights_only=True)
        )
        self.loaded_model = 'checkpoint_latest.pt'
        self._persist_state()

        meta = self._read_metadata('latest')
        logger.info(f"[Checkpoint] Loaded latest — episode {meta.get('episode', '?')}")
        return meta

    def load_best(self, agent) -> Dict:
        """
        Load best checkpoint.

        Returns:
            Metadata dict of loaded checkpoint

        Raises:
            FileNotFoundError: If no best checkpoint exists
        """
        path = self.root / 'best' / 'checkpoint_best.pt'
        if not path.exists():
            raise FileNotFoundError("No best checkpoint found")

        agent.network.load_state_dict(
            torch.load(path, map_location=agent.device, weights_only=True)
        )
        self.loaded_model = 'checkpoint_best.pt'
        self._persist_state()

        meta = self._read_metadata('best')
        logger.info(f"[Checkpoint] Loaded best — episode {meta.get('episode', '?')}")
        return meta

    def load_archive(self, agent, episode: int) -> Dict:
        """
        Load archived checkpoint by episode number.

        Args:
            episode: Episode number to load

        Returns:
            Metadata dict of loaded checkpoint

        Raises:
            FileNotFoundError: If archive for that episode doesn't exist
        """
        filename = f'checkpoint_ep{episode}.pt'
        path = self.root / 'archive' / filename
        if not path.exists():
            raise FileNotFoundError(f"No archive checkpoint for episode {episode}")

        agent.network.load_state_dict(
            torch.load(path, map_location=agent.device, weights_only=True)
        )
        self.loaded_model = filename
        self._persist_state()

        meta = self._read_metadata(f'archive_ep{episode}')
        logger.info(f"[Checkpoint] Loaded archive — episode {episode}")
        return meta

    # ─── Status ─────────────────────────────────────────────────────────────

    def get_status(self) -> Dict:
        """
        Get checkpoint system status (for dashboard).

        Returns:
            Dict with loaded_model, best_model, archive_history, last_stable
        """
        best_meta = self._read_metadata('best')
        return {
            'loaded_model': self.loaded_model,
            'best_model': {
                'filename': 'checkpoint_best.pt' if self.best_episode > 0 else None,
                'episode': self.best_episode,
                'reward': self.best_reward if self.best_reward != -math.inf else None,
            },
            'archive_history': list(self.archive_history),
            'last_stable_checkpoint': {
                'filename': self.last_stable,
                'timestamp': self.last_stable_time,
            },
        }

    # ─── Validation ─────────────────────────────────────────────────────────

    def _validate_checkpoint(self, state_dict: Dict, reward: float,
                             episode: int, save_type: str) -> bool:
        """
        Validate checkpoint before saving.

        Checks:
            - reward is not NaN
            - No NaN/Inf values in weight tensors

        Failed checkpoints are quarantined to models/failed/.
        """
        # Check reward
        if math.isnan(reward) or math.isinf(reward):
            self._quarantine(state_dict, episode, save_type,
                             reason=f"Invalid reward: {reward}")
            return False

        # Check weights
        for name, param in state_dict.items():
            if torch.isnan(param).any() or torch.isinf(param).any():
                self._quarantine(state_dict, episode, save_type,
                                 reason=f"NaN/Inf in weight tensor: {name}")
                return False

        return True

    def _quarantine(self, state_dict: Dict, episode: int,
                    save_type: str, reason: str):
        """Move failed checkpoint to quarantine with error metadata."""
        filename = f'failed_{save_type}_ep{episode}.pt'
        path = self.root / 'failed' / filename
        torch.save(state_dict, path)

        meta = {
            'episode': episode,
            'save_type': save_type,
            'reason': reason,
            'timestamp': datetime.now().isoformat(),
        }
        meta_path = self.root / 'failed' / f'failed_{save_type}_ep{episode}.json'
        with open(meta_path, 'w') as f:
            json.dump(meta, f, indent=2)

        logger.warning(f"[Checkpoint] QUARANTINED — {reason} (episode {episode})")

    # ─── Metadata I/O ───────────────────────────────────────────────────────

    def _write_metadata(self, label: str, episode: int, metrics: Dict):
        """Write metadata JSON for a checkpoint."""
        meta = {
            'episode': episode,
            'reward': metrics.get('reward', 0.0),
            'collision_rate': metrics.get('collision_rate', 0.0),
            'success_rate': metrics.get('success_rate', 0.0),
            'learning_rate': metrics.get('learning_rate', 0.0),
            'timestamp': datetime.now().isoformat(),
        }
        path = self.root / 'metadata' / f'{label}.json'
        with open(path, 'w') as f:
            json.dump(meta, f, indent=2)

    def _read_metadata(self, label: str) -> Dict:
        """Read metadata JSON. Returns empty dict if not found."""
        path = self.root / 'metadata' / f'{label}.json'
        if not path.exists():
            return {}
        with open(path, 'r') as f:
            return json.load(f)

    # ─── Internal State Persistence ─────────────────────────────────────────

    def _persist_state(self):
        """Save manager state to disk so it survives restarts."""
        state = {
            'best_reward': self.best_reward if not math.isinf(self.best_reward) else None,
            'best_episode': self.best_episode,
            'loaded_model': self.loaded_model,
            'last_stable': self.last_stable,
            'last_stable_time': self.last_stable_time,
            'archive_history': self.archive_history,
        }
        path = self.root / 'metadata' / '_manager_state.json'
        with open(path, 'w') as f:
            json.dump(state, f, indent=2)

    def _restore_state(self):
        """Restore manager state from disk if available."""
        path = self.root / 'metadata' / '_manager_state.json'
        if not path.exists():
            return
        try:
            with open(path, 'r') as f:
                state = json.load(f)
            self.best_reward = state.get('best_reward') or -math.inf
            self.best_episode = state.get('best_episode', 0)
            self.loaded_model = state.get('loaded_model')
            self.last_stable = state.get('last_stable')
            self.last_stable_time = state.get('last_stable_time')
            self.archive_history = state.get('archive_history', [])
            logger.info(f"[Checkpoint] Restored state — best episode {self.best_episode}")
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"[Checkpoint] Could not restore state: {e}")
