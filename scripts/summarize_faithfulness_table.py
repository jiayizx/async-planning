#!/usr/bin/env python3
"""Summarize saved diagnostics by task; no model or solver calls."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/evaluation_v2_2026-09-19.json"
OUTPUT = ROOT / "docs/faithfulness_table_audit_2026-09-19.json"
METRICS = (
    "dep_precision", "dep_recall", "goal_completeness",
    "duration_match", "action_count_match",
)


def ratio(numerator, denominator):
    return {
        "numerator": numerator,
        "denominator": denominator,
        "percent": 100 * numerator / denominator if denominator else None,
    }


def main():
    audit = json.loads(SOURCE.read_text())
    result = {
        "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "Archived main AsyncPlan-XXL results; no repaired-backend substitution",
        "all_five_pass_definition": "All five diagnostics are available and equal to 1",
        "interpretation": (
            "Unavailable diagnostics are unknown, not semantic failures. "
            "All-five pass concerns only the supported projection, not complete "
            "PDDL validity. It is not necessary for schedule success: some extra "
            "dependencies do not change a valid optimal schedule. Recorded error "
            "labels are validator outcomes, not a causal failure decomposition."
        ),
        "methods": {},
    }
    for method in ("Planner", "PDDL2.1", "CP-SAT"):
        rows = [r for r in audit["records"]
                if r["condition"] == "main" and r["method"] == method]
        identities = {(r["model"], r["n"], r["question_sha256"]) for r in rows}
        assert len(rows) == len(identities) == 2400
        assert all(type(r["success"]) is bool for r in rows)
        scorable = [r for r in rows
                    if all(r["diagnostics"].get(k) is not None for k in METRICS)]
        passed = [r for r in scorable
                  if all(r["diagnostics"][k] == 1 for k in METRICS)]
        n_success = sum(r["success"] for r in rows)
        n_pass_success = sum(r["success"] for r in passed)
        component = {}
        for key in METRICS:
            values = [r["diagnostics"][key] for r in rows
                      if r["diagnostics"].get(key) is not None]
            assert all(0 <= value <= 1 for value in values)
            mean = 100 * sum(values) / len(values)
            old = audit["diagnostics"][f"main/{method}"][key]
            assert len(values) == old["n_scorable"]
            assert abs(mean - old["mean_percent"]) < 1e-9
            component[key] = {
                "coverage": ratio(len(values), len(rows)),
                "conditional_mean_percent": mean,
                "task_exact_match": ratio(sum(v == 1 for v in values), len(values)),
            }
        summary = {
            "all_five_scorable": ratio(len(scorable), len(rows)),
            "all_five_pass_given_scorable": ratio(len(passed), len(scorable)),
            "plan_success_given_all_five_pass": ratio(n_pass_success, len(passed)),
            "plan_success_all_tasks": ratio(n_success, len(rows)),
            "plan_success_given_scorable": ratio(sum(r["success"] for r in scorable), len(scorable)),
            "failure_labels_given_all_five_pass": dict(Counter(
                r["error"] for r in passed if not r["success"])),
            "success_outside_all_five_pass": n_success - n_pass_success,
            "components": component,
        }
        result["methods"][method] = summary
        print(method, {k: f'{v["numerator"]}/{v["denominator"]} ({v["percent"]:.1f}%)'
                       for k, v in summary.items() if isinstance(v, dict) and "percent" in v})
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
    print(OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
