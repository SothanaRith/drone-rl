import unittest
import numpy as np
from training.training_validator import TrainingValidator, ActionMonitor

class TestTrainingValidator(unittest.TestCase):
    
    def setUp(self):
        self.validator = TrainingValidator(window_size=10, max_collision_rate=0.3, min_success_rate=0.2)
        
    def test_action_monitor_entropy(self):
        monitor = ActionMonitor(action_dim=4, num_bins=20)
        
        # Scenario 1: Constant actions (low entropy)
        for _ in range(100):
            monitor.record_action(np.array([1.0, 1.0, 1.0, 1.0]))
        entropy = monitor.get_entropy()
        self.assertLess(entropy, 0.2, "Constant actions should have low entropy")
        
        monitor.reset_episode()
        
        # Scenario 2: Uniform random actions (high entropy)
        for _ in range(500):
            monitor.record_action(np.random.uniform(-1.0, 1.0, size=4))
        entropy = monitor.get_entropy()
        self.assertGreater(entropy, 0.8, "Random actions should have high entropy")
        
    def test_repetitive_action_warning(self):
        # Force 5 episodes of repetitive actions
        for ep in range(5):
            for _ in range(50):
                self.validator.record_action(np.array([0.5, 0.5, 0.5, 0.5]))
            self.validator.record_episode(
                episode=ep, reward=10.0, success=False, collision=False,
                path_length=10, straight_line_dist=10, episode_length=50
            )
            
        warnings = self.validator.detect_anomalies()
        self.assertTrue(any(w['type'] == 'repetitive_actions' for w in warnings))

    def test_reward_without_success_warning(self):
        # First 10 episodes: baseline reward & success
        for ep in range(1, 11):
            self.validator.record_episode(
                episode=ep, reward=10.0, success=True, collision=False,
                path_length=20, straight_line_dist=10, episode_length=50
            )
        self.validator.detect_anomalies() # update baseline
        
        # Next 10 episodes: reward increases by 50%, but success goes to 0
        for ep in range(11, 21):
            self.validator.record_episode(
                episode=ep, reward=15.0, success=False, collision=False,
                path_length=20, straight_line_dist=10, episode_length=50
            )
        
        warnings = self.validator.detect_anomalies()
        self.assertTrue(any(w['type'] == 'reward_without_success' for w in warnings))

    def test_collision_immunity_warning(self):
        # 10 episodes: positive reward but 100% collision rate
        for ep in range(1, 11):
            self.validator.record_episode(
                episode=ep, reward=20.0, success=False, collision=True,
                path_length=10, straight_line_dist=10, episode_length=20
            )
            
        warnings = self.validator.detect_anomalies()
        self.assertTrue(any(w['type'] == 'collision_immunity' for w in warnings))

    def test_should_save_best(self):
        # Need adequate history first
        for i in range(51):
            self.validator.record_episode(
                episode=i+1, reward=10.0, success=True, collision=False,
                path_length=10, straight_line_dist=10, episode_length=10
            )
            
        # Case 1: All good
        metrics = {'reward': 20.0}
        self.assertTrue(self.validator.should_save_best(metrics, prev_best_reward=10.0))
        
        # Case 2: Reward didn't improve
        metrics = {'reward': 5.0}
        self.assertFalse(self.validator.should_save_best(metrics, prev_best_reward=10.0))
        
        # Case 3: Success rate too low
        # Wipe out success rate
        for i in range(51):
            self.validator.record_episode(
                episode=i+60, reward=10.0, success=False, collision=False,
                path_length=10, straight_line_dist=10, episode_length=10
            )
        metrics = {'reward': 20.0}
        self.assertFalse(self.validator.should_save_best(metrics, prev_best_reward=10.0))

    def test_reward_breakdown_tracking(self):
        breakdown = {'distance': 5.0, 'time': -1.0}
        self.validator.record_episode(
            episode=1, reward=4.0, success=True, collision=False,
            path_length=10, straight_line_dist=10, episode_length=10,
            reward_breakdown=breakdown
        )
        
        res = self.validator.get_reward_breakdown()
        self.assertEqual(res['distance'], 5.0)
        self.assertEqual(res['time'], -1.0)
        self.assertEqual(res['stability'], 0.0)

    def test_path_efficiency(self):
        # Perfect efficiency (straight line = actual path)
        self.validator.record_episode(
            1, 10.0, True, False, path_length=10.0, straight_line_dist=10.0, episode_length=10
        )
        self.assertEqual(self.validator.get_avg_path_efficiency(), 1.0)
        
        # 50% efficiency (traveled 2x distance)
        self.validator.record_episode(
            2, 10.0, True, False, path_length=20.0, straight_line_dist=10.0, episode_length=10
        )
        self.assertEqual(self.validator.get_avg_path_efficiency(), 0.75) # avg of 1.0 and 0.5


if __name__ == '__main__':
    unittest.main()
