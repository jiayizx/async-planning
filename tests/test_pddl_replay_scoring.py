import unittest

from scripts.score_pddl_inventory_replay import grade, select_plan, reported_objective_verdict


class FrozenPddlScoringTests(unittest.TestCase):
    def setUp(self):
        self.row = {'gold_seconds': 8, 'step_actions': ['first', 'second'],
                    'domain_pddl': '(define (domain fixture) (:durative-action first) (:durative-action second))'}
        self.context = {'n': 2, 'example': {'graph': {'durations': [3, 5], 'edges': [[0, 1]]}}}

    def test_correct_makespan_does_not_hide_precedence_error(self):
        # Both finish by the optimum, but the second starts before its dependency ends.
        result = grade('xxl_main', self.row, [(5, 'first', 3), (0, 'second', 5)], self.context)
        self.assertFalse(result['success'])
        self.assertEqual(result['error'], 'gold precedence violation')

    def test_missing_action_cannot_pass_by_matching_makespan(self):
        result = grade('xxl_main', self.row, [(3, 'second', 5)], self.context)
        self.assertFalse(result['success'])

    def test_timeout_incumbent_is_separate_from_clean_exit_result(self):
        solver = {'status': 'timeout', 'parser_error': '',
                  'plan': [(0, 'first', 3), (3, 'second', 5)]}
        clean = grade('xxl_main', self.row, select_plan(solver), self.context)
        incumbent = grade('xxl_main', self.row, select_plan(solver, allow_timeout=True), self.context)
        self.assertFalse(clean['success'])
        self.assertTrue(incumbent['success'])

    def test_nonzero_exit_output_is_excluded_from_both_views(self):
        solver = {'status': 'nonzero_exit', 'parser_error': '', 'plan': [(0, 'first', 3)]}
        self.assertEqual(select_plan(solver, allow_timeout=True), [])

    def test_reported_makespan_does_not_replace_serialized_schedule(self):
        row = {'pred_seconds': 8, 'gold_seconds': 8, 'correct': True}
        self.assertTrue(reported_objective_verdict(row)['success'])
        # A broken printer/parser can drop the last action while retaining a
        # correct scalar from the solver header. Keep these two scores distinct.
        saved = grade('asynchow', row, [(0, 'first', 3)], {})
        self.assertFalse(saved['success'])
        self.assertEqual(saved['makespan'], 3)

    def test_legacy_scalar_is_recomputed_instead_of_trusting_success_flag(self):
        row = {'pred_seconds': 3, 'gold_seconds': 8, 'correct': True}
        self.assertFalse(reported_objective_verdict(row)['success'])


if __name__ == '__main__':
    unittest.main()
