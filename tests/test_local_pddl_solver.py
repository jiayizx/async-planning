import sys
import tempfile
import unittest
from pathlib import Path

from src.method.local_pddl_solver import solve_local


class LocalPlannerCaptureTests(unittest.TestCase):
    def run_fixture(self, program, timeout=2):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            binary = root / 'planner'
            binary.write_text(f'#!{sys.executable}\n' + program)
            binary.chmod(0o700)
            result = solve_local(binary, '(domain input)', '(problem input)', root/'output', timeout=timeout)
            return result, (root/'output/stdout.txt').read_text(), (root/'output/stderr.txt').read_text()

    def test_original_seconds_are_preserved(self):
        result, _, stderr = self.run_fixture(
            'import sys\nprint("; Plan found with metric 99")\n'
            'print("3128400.007: (step1) [126144000.000]")\n'
            'print("diagnostic", file=sys.stderr)\n')
        self.assertEqual(result['status'], 'plan_returned')
        self.assertEqual(result['plan'], [(3128400.007, 'step1', 126144000.0)])
        self.assertEqual(result['makespan_seconds'], 129272400.007)
        self.assertEqual(result['reported_metric'], 99)
        self.assertEqual(stderr, 'diagnostic\n')

    def test_nonzero_exit_is_not_a_completed_solver_run(self):
        result, stdout, _ = self.run_fixture('print("0: (step1) [10]", flush=True)\nraise SystemExit(2)\n')
        self.assertEqual(result['status'], 'nonzero_exit')
        self.assertEqual(result['returncode'], 2)
        self.assertIn('step1', stdout)

    def test_timeout_preserves_partial_output(self):
        result, stdout, _ = self.run_fixture(
            'import time\nprint("partial solver log", flush=True)\ntime.sleep(5)\n', timeout=.3)
        self.assertEqual(result['status'], 'timeout')
        self.assertTrue(result['timed_out'])
        self.assertEqual(stdout, 'partial solver log\n')


if __name__ == '__main__':
    unittest.main()
