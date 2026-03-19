import unittest
import numpy as np
import shutil
from pathlib import Path
from training.training_manager import (
    TrainingIntelligence, 
    DECISION_CONTINUE, DECISION_PAUSE, DECISION_STOP, DECISION_ROLLBACK,
    TREND_IMPROVING, TREND_STAGNANT, TREND_DEGRADING,
    RISK_LOW, RISK_MEDIUM, RISK_HIGH
)

class TestTrainingIntelligence(unittest.TestCase):

    def setUp(self):
        self.intelligence = TrainingIntelligence(eval_interval=10, window_size=20, max_stagnant_windows=3)

    def generate_history(self, num_episodes, reward_base, success_base, collision_base):
        return [
            {
                'reward': reward_base + np.random.normal(0, 0.5),
                'success_rate': max(0.0, min(1.0, success_base + np.random.normal(0, 0.05))),
                'collision_rate': max(0.0, min(1.0, collision_base + np.random.normal(0, 0.05)))
            } for _ in range(num_episodes)
        ]

    def test_startup_phase(self):
        # Not enough data (needs 2 * window_size = 40)
        history = self.generate_history(30, 10.0, 0.5, 0.1)
        status = self.intelligence.evaluate(
            episode=30, history_metrics=history, validation_warnings=[], action_entropy=0.8, current_loss=1.0
        )
        self.assertEqual(status['decision'], DECISION_CONTINUE)

    def test_improving_trend(self):
        # Previous window: 10 reward. Recent window: 15 reward.
        history_prev = self.generate_history(20, 10.0, 0.3, 0.2)
        history_rec = self.generate_history(20, 15.0, 0.6, 0.1)
        
        status = self.intelligence.evaluate(
            episode=40, history_metrics=history_prev + history_rec, validation_warnings=[], action_entropy=0.8, current_loss=1.0
        )
        
        self.assertEqual(status['decision'], DECISION_CONTINUE)
        self.assertEqual(status['trend'], TREND_IMPROVING)
        self.assertEqual(status['risk_level'], RISK_LOW)

    def test_stagnant_stop(self):
        # 3 stagnant windows should trigger a STOP
        history = self.generate_history(40, 10.0, 0.5, 0.1)
        
        for ep in [40, 50, 60]:
            status = self.intelligence.evaluate(
                episode=ep, history_metrics=history, validation_warnings=[], action_entropy=0.8, current_loss=1.0
            )
            # Add more identical history to simulate stagnation
            history.extend(self.generate_history(10, 10.0, 0.5, 0.1))

        self.assertEqual(status['decision'], DECISION_STOP)
        self.assertEqual(self.intelligence.stagnant_count, 3)

    def test_rollback_sharp_drop(self):
        # Previous window: 20 reward. Recent window: 10 reward.
        history_prev = self.generate_history(20, 20.0, 0.8, 0.1)
        history_rec = self.generate_history(20, 10.0, 0.4, 0.5) # dropped
        
        status = self.intelligence.evaluate(
            episode=40, history_metrics=history_prev + history_rec, validation_warnings=[], action_entropy=0.8, current_loss=1.0
        )
        
        self.assertEqual(status['decision'], DECISION_ROLLBACK)
        self.assertTrue("Reward dropped sharply" in status['reason'] or "Collision rate spiked" in status['reason'])

    def test_rollback_nan_loss(self):
        history = self.generate_history(40, 10.0, 0.5, 0.1)
        status = self.intelligence.evaluate(
            episode=40, history_metrics=history, validation_warnings=[], action_entropy=0.8, current_loss=np.nan
        )
        self.assertEqual(status['decision'], DECISION_ROLLBACK)
        self.assertEqual(status['risk_level'], RISK_HIGH)

    def test_pause_repetitive_actions(self):
        history = self.generate_history(40, 10.0, 0.5, 0.1)
        status = self.intelligence.evaluate(
            episode=40, history_metrics=history, validation_warnings=[], action_entropy=0.15, current_loss=2.0
        )
        self.assertEqual(status['decision'], DECISION_PAUSE)
        self.assertEqual(status['risk_level'], RISK_MEDIUM)

    def test_pause_high_severity_warning(self):
        history = self.generate_history(40, 10.0, 0.5, 0.1)
        warnings = [{'type': 'test', 'severity': 'high', 'message': 'Test warning'}]
        status = self.intelligence.evaluate(
            episode=40, history_metrics=history, validation_warnings=warnings, action_entropy=0.8, current_loss=1.0
        )
        self.assertEqual(status['decision'], DECISION_PAUSE)
        self.assertEqual(status['risk_level'], RISK_HIGH)

    def test_health_score(self):
        # High reward, high success, low collision, good stability
        score = self.intelligence._calculate_health_score(
            reward=25.0, success=0.9, collision=0.05, entropy=0.8, loss=1.0
        )
        self.assertGreater(score, 70.0)
        
        # Terrible performance (negative reward, no success, 100% collision, nan loss)
        score_bad = self.intelligence._calculate_health_score(
            reward=-10.0, success=0.0, collision=1.0, entropy=0.8, loss=np.nan
        )
        self.assertLess(score_bad, 30.0)


if __name__ == '__main__':
    unittest.main()
