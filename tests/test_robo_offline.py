import math
import unittest

from src.envs.robo_async.engine import Task, PlanStep, execute, evaluate_from_text


def task(**kwargs):
    values = dict(id="test", items={"a": {"state": "raw"}},
                  goal={"required_states": {"a": "cut"}},
                  action_durations={"cut": 10}, station_capacities={"cutting_board": 1},
                  optimal_makespan=10, sequential_makespan=10)
    values.update(kwargs)
    return Task(**values)


class OfflineEvaluationTests(unittest.TestCase):
    def test_cannot_shorten_task_duration(self):
        self.assertTrue(evaluate_from_text("0: (cut a) [10]", task()).success)
        result = evaluate_from_text("0: (cut a) [1]", task())
        self.assertFalse(result.success)
        self.assertIn("duration mismatch", result.error)

    def test_invalid_times_and_missing_duration(self):
        for start, duration in [(-1, 10), (math.nan, 10), (math.inf, 10),
                                (0, 0), (0, -1), (0, math.nan), (0, math.inf)]:
            with self.subTest(start=start, duration=duration):
                self.assertFalse(execute([PlanStep(start, duration, "cut", ["a"])], task()).success)
        self.assertFalse(execute([PlanStep(0, 10, "cut", ["a"])], task(action_durations={})).success)

    def test_optic_epsilon_is_allowed_but_lags_and_deadlines_hold(self):
        t = task(items={"a": {"state": "raw", "fry_requires_cut": True}},
                 goal={"required_states": {"a": "fried"}},
                 action_durations={"cut": 10, "fry": 8}, deadline=21.01,
                 station_capacities={"cutting_board": 1, "fryer": 1},
                 temporal_constraints=[{"before": {"action": "cut", "item": "a"},
                                        "after": {"action": "fry", "item": "a"}, "min_lag": 3}])
        self.assertTrue(evaluate_from_text("0.001: (cut a) [10]\n13.002: (fry a) [8]", t).success)
        self.assertFalse(evaluate_from_text("0.001: (cut a) [10]\n12.999: (fry a) [8]", t).success)
        self.assertFalse(evaluate_from_text("0.001: (cut a) [10]\n14: (fry a) [8]", t).success)

    def reward_task(self):
        return task(items={"a": {"state": "raw"}, "b": {"state": "raw"}},
                    objective_type="maximize_reward_under_deadline", optimal_reward=5,
                    candidate_goals=[{"item": k, "state": "cut", "reward": 5, "cost": {"fresh": 1}}
                                     for k in ["a", "b"]], inventory_limits={"fresh": 1}, deadline=30)

    def test_alternative_optimal_set_is_valid(self):
        t = self.reward_task()
        result = evaluate_from_text("0: (cut b) [10]", t)
        self.assertTrue(result.success)
        self.assertEqual(result.selected_reward, 5)
        self.assertEqual(result.inventory_usage, {"fresh": 1})
        self.assertFalse(evaluate_from_text("0: (cut b) [10]", task(items=t.items)).success)

    def test_extra_reward_cannot_violate_inventory(self):
        result = evaluate_from_text("0: (cut a) [10]\n10: (cut b) [10]", self.reward_task())
        self.assertFalse(result.success)
        self.assertIn("inventory limit", result.error)

    def test_suboptimal_reward_is_failure(self):
        t = self.reward_task()
        t.candidate_goals[1]["reward"] = 4
        result = evaluate_from_text("0: (cut b) [10]", t)
        self.assertFalse(result.success)
        self.assertIn("reward mismatch", result.error)


if __name__ == "__main__":
    unittest.main()
