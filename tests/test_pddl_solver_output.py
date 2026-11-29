import unittest

from src.method.pddl_solver import _parse_plan


class TemporalOutputTests(unittest.TestCase):
    def test_scientific_notation_keeps_complete_numbers(self):
        result = _parse_plan(";;;; Solution Found\n; Cost: 2.4e6\n1.2e+6: (step1) [1.2e6]\n")
        self.assertEqual(result.plan, [(1200000.0, "step1", 1200000.0)])
        self.assertEqual(result.makespan_seconds, 2400000)
        self.assertEqual(result.reported_metric, 2400000)

    def test_overflow_print_is_not_a_647_second_start(self):
        for text in ["-2147483.00-647: (step1) [10.000]",
                     "0.000: (step1) [-2147483.00-647]",
                     "nan: (step1) [10.000]", "0: (step1) [1e999]"]:
            with self.subTest(text=text):
                result = _parse_plan(";;;; Solution Found\n0: (step2) [10]\n" + text)
                self.assertTrue(result.error)
                self.assertEqual(result.plan, [])

    def test_reported_metric_cannot_replace_plan_makespan(self):
        result = _parse_plan("; Plan found with metric 99\n0: (step1) [10]\n")
        self.assertEqual(result.makespan_seconds, 10)
        self.assertEqual(result.reported_metric, 99)

    def test_only_final_plan_and_classical_compatibility(self):
        result = _parse_plan("; Plan found with metric 20\n0: (step1) [20]\n"
                             "; Plan found with metric 10\n0: (step1) [10]\n")
        self.assertEqual(result.plan, [(0, "step1", 10)])
        self.assertEqual(_parse_plan("(move a b)\n; cost = 1").plan, [(0, "move a b", .001)])


if __name__ == '__main__':
    unittest.main()
