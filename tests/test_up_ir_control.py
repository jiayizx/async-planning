import json
import unittest
from pathlib import Path

from src.experiments.run_common_ir_control import _gold_ir
from src.experiments.run_up_ir_control import (
    build_up_problem,
    graph_diagnostics,
    ir_to_schema,
    score_cpsat,
    up_problem_to_ir,
    validate_schema,
)

GOLD = {"durations": [10, 20, 5], "edges": [[0, 1], [1, 2]], "step_to_node": {"1": 0, "2": 1, "3": 2}}
EXAMPLE = {"graph": GOLD, "answer": 35}


def schema(constraints, durations=(10, 20, 5)):
    return {
        "problem_class": "scheduling",
        "activities": [{"name": f"step{i + 1}", "duration": d} for i, d in enumerate(durations)],
        "constraints": constraints,
        "quality_metric": "minimize_makespan",
    }


class UpIrTests(unittest.TestCase):
    def test_gold_round_trip_is_lossless(self):
        gold_ir = _gold_ir(EXAMPLE, 3)
        ir = up_problem_to_ir(build_up_problem(validate_schema(ir_to_schema(gold_ir), 3)), 3)
        self.assertEqual(ir, gold_ir)
        self.assertTrue(graph_diagnostics(ir, GOLD)["graph_exact"])
        self.assertTrue(score_cpsat(ir, GOLD, 35, timeout=10)["success"])

    def test_rejects_non_precedence_timepoints(self):
        bad = schema([{"lhs": "start(step1)", "rhs": "start(step2)"}])
        with self.assertRaises(ValueError):
            validate_schema(bad, 3)

    def test_rejects_wrong_activity_set(self):
        with self.assertRaises(ValueError):
            validate_schema(schema([], durations=(10, 20)), 3)

    def test_error_signature_records_duration_and_edges(self):
        s = schema([{"lhs": "end(step1)", "rhs": "start(step2)"}, {"lhs": "end(step1)", "rhs": "start(step3)"}],
                   durations=(10, 60, 5))
        ir = up_problem_to_ir(build_up_problem(validate_schema(s, 3)), 3)
        diag = graph_diagnostics(ir, GOLD)
        self.assertFalse(diag["graph_exact"])
        self.assertEqual(diag["duration_errors"], {"2": [60.0, 20.0]})
        self.assertEqual(diag["missing_edges"], [[2, 3]])
        self.assertEqual(diag["extra_edges"], [[1, 3]])

    def test_real_xxl_gold_instances_round_trip(self):
        path = Path(__file__).resolve().parents[2] / "data/data/async_planning/nodes100_n50_s42_nlrewrite_openrouter-gemini-3-flash.json"
        if not path.exists():
            self.skipTest("XXL data not unpacked next to code")
        for ex in json.loads(path.read_text())[:3]:
            gold_ir = _gold_ir(ex, ex["n_steps"])
            ir = up_problem_to_ir(build_up_problem(validate_schema(ir_to_schema(gold_ir), ex["n_steps"])), ex["n_steps"])
            self.assertTrue(graph_diagnostics(ir, ex["graph"])["graph_exact"])
            self.assertTrue(score_cpsat(ir, ex["graph"], int(ex["answer"]), timeout=30)["success"])


if __name__ == "__main__":
    unittest.main()
