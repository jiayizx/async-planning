#!/usr/bin/env python3
"""Independent re-derivation of Planner accuracy on AsyncPlan-XXL.

``scripts/recompute_plan_accuracy.py`` audits the CP-SAT and PDDL2.1 rows of
Tables 7 and 16, but the Planner rows have no audit: the runner that produced
the committed ``summary_results.json`` files did not record how it graded plan
validity.  This script closes that gap by re-deriving every Planner number from
``planner_json`` plus the gold graph, using the same committed grading code that
the runner now calls (``src/evaluation/planner_schedule``).

It reports three quantities per cell:

  llm_makespan   the makespan the LLM stated for itself (the legacy metric)
  makespan       the makespan recomputed from the plan the LLM emitted
  plan           makespan-correct and the emitted graph equals the gold graph

together with the emission rate, since a plan that was never emitted cannot be
graded on any of them.  A large gap between ``llm_makespan`` and ``makespan``
means the model recovered the task structure but mis-computed the critical path;
a low emission rate usually means the output token budget was exhausted.

Usage:
    python3 scripts/audit_planner.py
    python3 scripts/audit_planner.py --results-root results/gen-data-modified/baselines
    python3 scripts/audit_planner.py --json audit.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.evaluation.planner_schedule import grade_plan  # noqa: E402

SIZES = [5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100]
DATA_TEMPLATE = "data/async_planning/nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash.json"
RUN_TEMPLATE = "nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash/cot_structured"
DEFAULT_MODELS = {
    "gemini-3-flash": "Gemini",
    "openai_gpt-5-mini": "GPT-5-mini",
    "deepseek_deepseek-v4-flash": "DeepSeek",
    "qwen3.6-35b-a3b": "Qwen",
}


def load_json_stream(path: Path) -> list[dict]:
    """Read the pretty-printed, concatenated JSON objects in full_results.jsonl."""
    decoder = json.JSONDecoder()
    text = path.read_text(encoding="utf-8")
    idx, end, records = 0, len(text), []
    while idx < end:
        while idx < end and text[idx] in " \n\t":
            idx += 1
        if idx >= end:
            break
        obj, idx = decoder.raw_decode(text, idx)
        records.append(obj)
    return records


_GOLD: dict[int, dict[str, dict]] = {}


def gold_by_question(n_steps: int) -> dict[str, dict]:
    if n_steps not in _GOLD:
        raw = json.loads((ROOT / DATA_TEMPLATE.format(n=n_steps)).read_text(encoding="utf-8"))
        examples = raw if isinstance(raw, list) else raw["data"]
        _GOLD[n_steps] = {ex["question"]: ex for ex in examples}
    return _GOLD[n_steps]


def audit_cell(run_dir: Path, n_steps: int) -> dict | None:
    results_path = run_dir / "full_results.jsonl"
    if not results_path.exists():
        return None
    records = load_json_stream(results_path)
    if not records:
        return None
    by_question = gold_by_question(n_steps)

    llm_correct = emitted = makespan_correct = plan_correct = unmatched = 0
    for record in records:
        if record.get("correct"):
            llm_correct += 1
        example = by_question.get(record.get("question"))
        if example is None:
            unmatched += 1
        graded = grade_plan(
            record.get("planner_json"),
            record.get("gold_seconds"),
            example.get("graph") if example else None,
        )
        emitted += bool(graded["emitted"])
        makespan_correct += bool(graded["script_correct"])
        plan_correct += bool(graded["plan_correct"])

    total = len(records)
    summary_path = run_dir / "summary_results.json"
    stored = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    # `num_correct` counts the LLM-reported makespan in both the pre-existing and
    # the instrumented runner, unlike `makespan_accuracy`, whose meaning differs.
    stored_llm = (
        stored["num_correct"] / stored["num_data_points"]
        if stored.get("num_correct") is not None and stored.get("num_data_points")
        else None
    )
    return {
        "n_total": total,
        "unmatched_questions": unmatched,
        "llm_makespan_accuracy": round(llm_correct / total, 4),
        "makespan_accuracy": round(makespan_correct / total, 4),
        "plan_accuracy": round(plan_correct / total, 4),
        "emission_rate": round(emitted / total, 4),
        # Accuracy among the plans that were actually emitted, which separates
        # planning quality from output-budget truncation.
        "makespan_accuracy_given_emitted": round(makespan_correct / emitted, 4) if emitted else None,
        "stored_llm_makespan_accuracy": stored_llm,
        "llm_matches_stored": (
            stored_llm is not None and abs(stored_llm - llm_correct / total) < 1e-6
        ),
        "max_tokens": stored.get("max_tokens"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results-root", default="results/gen-data/baselines",
                        help="directory holding one subdirectory per model")
    parser.add_argument("--models", nargs="*", default=None,
                        help="model directory names (default: the four evaluated LLMs)")
    parser.add_argument("--sizes", nargs="*", type=int, default=SIZES)
    parser.add_argument("--json", default=None, help="write the full report to this path")
    args = parser.parse_args()

    root = ROOT / args.results_root
    models = {m: m for m in args.models} if args.models else DEFAULT_MODELS

    report: dict[str, dict] = {}
    for model_dir, label in models.items():
        per_size = {}
        for n in args.sizes:
            cell = audit_cell(root / model_dir / RUN_TEMPLATE.format(n=n), n)
            if cell is not None:
                per_size[n] = cell
        if per_size:
            report[label] = {"per_size": per_size}

    if not report:
        print(f"No Planner results found under {root}", file=sys.stderr)
        sys.exit(1)

    header = f"{'model':<12}{'N':>5}{'LLM ms':>9}{'makespan':>10}{'plan':>8}{'emitted':>9}{'ms|emit':>9}"
    print(header)
    print("-" * len(header))
    mismatches = 0
    for label, entry in report.items():
        for n, cell in entry["per_size"].items():
            given = cell["makespan_accuracy_given_emitted"]
            print(f"{label:<12}{n:>5}{100*cell['llm_makespan_accuracy']:>9.1f}"
                  f"{100*cell['makespan_accuracy']:>10.1f}{100*cell['plan_accuracy']:>8.1f}"
                  f"{100*cell['emission_rate']:>9.1f}"
                  f"{(100*given if given is not None else float('nan')):>9.1f}")
            if not cell["llm_matches_stored"]:
                mismatches += 1
        print()

    cells = [c for e in report.values() for c in e["per_size"].values()]
    weight = sum(c["n_total"] for c in cells)
    def pooled(key: str) -> float:
        return 100 * sum(c[key] * c["n_total"] for c in cells) / weight
    print(f"{'POOLED':<12}{'':>5}{pooled('llm_makespan_accuracy'):>9.1f}"
          f"{pooled('makespan_accuracy'):>10.1f}{pooled('plan_accuracy'):>8.1f}"
          f"{pooled('emission_rate'):>9.1f}")
    print(f"\ncells where the recomputed LLM-reported accuracy disagrees with the "
          f"stored summary: {mismatches}/{len(cells)}")

    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1), encoding="utf-8")
        print(f"wrote {args.json}")


if __name__ == "__main__":
    main()
