"""
Training Intelligence Module
============================
High-level management of the RL training process. Analyzes trends over large
rolling windows and makes autonomous decisions (CONTINUE, PAUSE, STOP, ROLLBACK)
to govern the training job.
"""

import logging
import numpy as np
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Decision Constants
DECISION_CONTINUE = 'CONTINUE'
DECISION_PAUSE = 'PAUSE'
DECISION_STOP = 'STOP'
DECISION_ROLLBACK = 'ROLLBACK'

# Trend Constants
TREND_IMPROVING = 'IMPROVING'
TREND_STAGNANT = 'STAGNANT'
TREND_DEGRADING = 'DEGRADING'

# Risk Levels
RISK_LOW = 'LOW'
RISK_MEDIUM = 'MEDIUM'
RISK_HIGH = 'HIGH'


class TrainingIntelligence:
    """Automatic decision engine for research-level training oversight."""

    def __init__(self,
                 eval_interval: int = 20,
                 window_size: int = 50,
                 max_stagnant_windows: int = 4):
        """
        Args:
            eval_interval: Episodes between evaluations.
            window_size: Size of `recent` and `previous` windows for comparison.
            max_stagnant_windows: End training if no improvement for N windows.
        """
        self.eval_interval = eval_interval
        self.window_size = window_size
        self.max_stagnant_windows = max_stagnant_windows

        # State tracking
        self.last_eval_episode = 0
        self.stagnant_count = 0
        
        self.current_decision = DECISION_CONTINUE
        self.current_reason = "Starting up"
        self.current_trend = TREND_IMPROVING
        self.current_risk = RISK_LOW
        self.last_health_score = 50.0

    def evaluate(self, 
                 episode: int, 
                 history_metrics: List[Dict], 
                 validation_warnings: List[Dict],
                 action_entropy: float,
                 current_loss: float) -> Dict:
        """
        Evaluate training state to make a governance decision.
        Must be called every `eval_interval` episodes.

        history_metrics is a list of episode dicts containing:
        - reward, success_rate, collision_rate
        """
        # Only evaluate at discrete intervals once we have enough data
        if episode < self.window_size * 2:
            return self._build_status(DECISION_CONTINUE, "Gathering baseline data")

        if episode - self.last_eval_episode < self.eval_interval:
            return self.get_current_status()

        self.last_eval_episode = episode

        # Split into recent and previous windows
        recent = history_metrics[-self.window_size:]
        previous = history_metrics[-(self.window_size*2) : -self.window_size]

        # Aggregate windows
        r_avg_reward = np.mean([m.get('reward', 0.0) for m in recent])
        r_avg_success = np.mean([m.get('success_rate', 0.0) for m in recent])
        r_avg_collision = np.mean([m.get('collision_rate', 0.0) for m in recent])
        
        p_avg_reward = np.mean([m.get('reward', 0.0) for m in previous])
        p_avg_success = np.mean([m.get('success_rate', 0.0) for m in previous])
        p_avg_collision = np.mean([m.get('collision_rate', 0.0) for m in previous])

        # 1. Calculate Health Score
        health_score = self._calculate_health_score(r_avg_reward, r_avg_success, r_avg_collision, action_entropy, current_loss)
        self.last_health_score = health_score

        # 2. Determine Trend
        if r_avg_reward > p_avg_reward * 1.05 or r_avg_success > p_avg_success + 0.05:
            self.current_trend = TREND_IMPROVING
            self.stagnant_count = 0
        elif r_avg_reward < p_avg_reward * 0.9 or r_avg_success < p_avg_success - 0.05:
            self.current_trend = TREND_DEGRADING
        else:
            self.current_trend = TREND_STAGNANT
            self.stagnant_count += 1

        # 3. Determine Risk
        self.current_risk = RISK_LOW
        if len(validation_warnings) > 0 or current_loss > 10.0 or action_entropy < 0.3:
            self.current_risk = RISK_MEDIUM
        if any(w.get('severity') == 'high' for w in validation_warnings) or np.isnan(current_loss):
            self.current_risk = RISK_HIGH

        # 4. Decision Logic
        
        # STOP criteria
        if self.stagnant_count >= self.max_stagnant_windows:
            if r_avg_success > 0.8:
                return self._build_status(DECISION_STOP, "Training complete: High success rate stabilized.")
            else:
                return self._build_status(DECISION_STOP, f"Training plateaued with no improvement for {self.max_stagnant_windows} intervals.")
                
        # ROLLBACK criteria
        if np.isnan(current_loss):
            return self._build_status(DECISION_ROLLBACK, "NaN loss detected.")
            
        if r_avg_reward < p_avg_reward * 0.7 and p_avg_reward > 0:
            return self._build_status(DECISION_ROLLBACK, f"Reward dropped sharply by >30% (from {p_avg_reward:.2f} to {r_avg_reward:.2f}).")
            
        if r_avg_collision > p_avg_collision + 0.2 and r_avg_collision > 0.4:
            return self._build_status(DECISION_ROLLBACK, f"Collision rate spiked to {r_avg_collision:.1%}.")
            
        if action_entropy < 0.1:
            return self._build_status(DECISION_ROLLBACK, "Action outputs collapsed (entropy near 0).")

        # PAUSE criteria
        high_severity_warnings = [w for w in validation_warnings if w.get('severity') == 'high']
        if high_severity_warnings:
            return self._build_status(DECISION_PAUSE, f"Suspicious behavior detected: {high_severity_warnings[0]['message']}")
            
        if action_entropy < 0.25:
            return self._build_status(DECISION_PAUSE, "Repetitive actions detected. Manual review recommended.")
            
        if current_loss > 50.0:  # arbitrary threshold for unstable loss
            return self._build_status(DECISION_PAUSE, "Loss became highly unstable.")

        # CONTINUE criteria
        return self._build_status(DECISION_CONTINUE, "Training nominal. Trends are acceptable.")


    def _calculate_health_score(self, reward: float, success: float, collision: float, entropy: float, loss: float) -> float:
        """
        Composite health score out of 100.
        Weights: Reward (40%), Success (30%), Inverse Collision (20%), Stability/Entropy (10%)
        """
        # Reward component (normalize -100 to 100 -> 0 to 40)
        norm_reward = max(0, min(100, (reward + 50) / 1.5))
        score_reward = (norm_reward / 100.0) * 40.0
        
        # Success component (0 to 1 -> 0 to 30)
        score_success = success * 30.0
        
        # Collision component (0 to 1 -> 20 to 0)
        score_collision = (1.0 - collision) * 20.0
        
        # Stability component (entropy 0-1 provides up to 10, penalize massive loss)
        score_stability = (min(1.0, entropy) * 10.0)
        if np.isnan(loss) or loss > 100:
            score_stability = 0.0
            
        total = score_reward + score_success + score_collision + score_stability
        return max(0.0, min(100.0, round(float(total), 2)))


    def _build_status(self, decision: str, reason: str) -> Dict:
        """Helper to construct the status dict and update internal state."""
        self.current_decision = decision
        self.current_reason = reason
        
        if decision == DECISION_ROLLBACK:
            # If we issue a rollback, we reset stagnant count to give it a fresh chance
            self.stagnant_count = 0
            
        if decision in (DECISION_PAUSE, DECISION_STOP):
            # Pause means high risk typically, waiting for user
            pass
            
        logger.info(f"[Intelligence] Decision: {decision} | Reason: {reason} | Health: {self.last_health_score}/100")
        
        return self.get_current_status()
        

    def get_current_status(self) -> Dict:
        """Return the current intelligence snapshot."""
        return {
            'decision': self.current_decision,
            'reason': self.current_reason,
            'trend': self.current_trend,
            'risk_level': self.current_risk,
            'health_score': self.last_health_score,
            'stagnant_windows': self.stagnant_count
        }
