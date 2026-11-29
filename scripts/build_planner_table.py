#!/usr/bin/env python3
"""Assemble the corrected Planner rows for AsyncPlan-XXL.

The submitted Planner numbers conflate two things with asynchronous planning
ability:

  1. The output token budget.  The Planner ran at MAX_TOKENS=4096 while the
     CP-SAT Formalizer ran at 32768, and the Planner must emit every action and
     every dependency edge.  At large graph sizes the budget truncated the
     output, or -- for reasoning models -- was consumed before any content was
     emitted at all.
  2. The metric.  Accuracy was taken from the makespan the LLM stated for
     itself, so a model that recovered the task structure but mis-computed the
     critical path was scored as a planning failure.  The Formalizer never
     performs that arithmetic, because the solver does.

This script reports plan accuracy with both corrected: the makespan is
recomputed from the emitted plan (src/evaluation/planner_schedule), and each
model is read from a run whose budget did not truncate it.

Provenance is deliberately explicit and per-model, because the four rows do not
all come from the same run.  Qwen is read from the original run: its emission
rate never fell below 76% at any graph size, so the 4096 budget never bound it
and re-running would change the routing without changing the finding.  The other
three models are read from the matched-budget re-run.  Any row whose source run
shows a low emission rate is flagged, since that row would still be confounded.

Usage:
    python3 scripts/build_planner_table.py
    python3 scripts/build_planner_table.py --latex
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.evaluation.planner_schedule import grade_plan  # noqa: E402
from scripts.audit_planner import RUN_TEMPLATE, gold_by_question, load_json_stream  # noqa: E402

SIZES = [5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100]

# (display name, results root, model directory, output token budget, why this source)
SOURCES = [
    ("Gemini-3-flash", "results/gen-data/baselines-matched-budget", "gemini-3-flash", 32768,
     "re-run at CP-SAT parity; original run emitted nothing at N>=90"),
    ("GPT-5-mini", "results/gen-data/baselines-matched-budget", "openai_gpt-5-mini", 32768,
     "re-run at CP-SAT parity; original run emitted nothing at N>=50"),
    ("DeepSeek-V4-Flash", "results/gen-data/baselines-matched-budget", "deepseek_deepseek-v4-flash", 32768,
     "re-run at CP-SAT parity; original run emitted nothing at N>=40"),
    ("Qwen3.6 35B A3B", "results/gen-data/baselines", "qwen3.6-35b-a3b", 4096,
     "original run retained: emission rate >=76% at every size, so the budget never bound it"),
]

# Below this, a cell's accuracy is limited by what the model managed to emit
# rather than by whether it can plan, and the row should not be read as a
# planning result.
EMISSION_FLOOR = 0.75


def read_row(results_root: str, model_dir: str) -> dict[int, dict] | None:
    row = {}
    for n in SIZES:
        path = ROOT / results_root / model_dir / RUN_TEMPLATE.format(n=n)
        results_path = path / "full_results.jsonl"
        if not results_path.exists():
            return None
        records = load_json_stream(results_path)
        by_question = gold_by_question(n)
        emitted = plan_correct = llm_correct = 0
        for record in records:
            example = by_question.get(record.get("question"))
            graded = grade_plan(record.get("planner_json"), record.get("gold_seconds"),
                                example.get("graph") if example else None)
            emitted += bool(graded["emitted"])
            plan_correct += bool(graded["plan_correct"])
            llm_correct += bool(record.get("correct"))
        total = len(records)
        row[n] = {
            "plan_accuracy": plan_correct / total,
            "emission_rate": emitted / total,
            "llm_makespan_accuracy": llm_correct / total,
            "n": total,
        }
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--latex", action="store_true", help="emit LaTeX table rows")
    parser.add_argument("--json", default=None)
    args = parser.parse_args()

    rows, missing, flagged = {}, [], []
    for label, root, model_dir, budget, why in SOURCES:
        row = read_row(root, model_dir)
        if row is None:
            missing.append((label, f"{root}/{model_dir}"))
            continue
        rows[label] = {"cells": row, "budget": budget, "source": f"{root}/{model_dir}", "why": why}
        low = [n for n in SIZES if row[n]["emission_rate"] < EMISSION_FLOOR]
        if low:
            flagged.append((label, low))

    if missing:
        print("MISSING (run not present yet):", file=sys.stderr)
        for label, path in missing:
            print(f"  {label:<20} {path}", file=sys.stderr)
        print(file=sys.stderr)

    if not rows:
        sys.exit("No Planner runs available.")

    header = f"{'Model':<20}" + "".join(f"{'S'+str(n):>6}" for n in SIZES) + f"{'Avg':>7}"
    print("Planner, AsyncPlan-XXL, plan accuracy (%) -- makespan recomputed from the emitted plan")
    print(header)
    print("-" * len(header))
    for label, entry in rows.items():
        vals = [100 * entry["cells"][n]["plan_accuracy"] for n in SIZES]
        print(f"{label:<20}" + "".join(f"{v:>6.0f}" for v in vals) + f"{sum(vals)/len(vals):>7.1f}")
    if len(rows) == len(SOURCES):
        avg = [sum(100 * rows[l]["cells"][n]["plan_accuracy"] for l in rows) / len(rows) for n in SIZES]
        print(f"{'Average':<20}" + "".join(f"{v:>6.0f}" for v in avg) + f"{sum(avg)/len(avg):>7.1f}")

    print("\nEmission rate (%), i.e. share of instances returning a parseable plan")
    print(header)
    print("-" * len(header))
    for label, entry in rows.items():
        vals = [100 * entry["cells"][n]["emission_rate"] for n in SIZES]
        print(f"{label:<20}" + "".join(f"{v:>6.0f}" for v in vals) + f"{sum(vals)/len(vals):>7.1f}")

    print("\nProvenance")
    for label, entry in rows.items():
        print(f"  {label:<20} max_tokens={entry['budget']:<6} {entry['source']}")
        print(f"  {'':<20} {entry['why']}")

    if flagged:
        print(f"\nWARNING: cells below {EMISSION_FLOOR:.0%} emission remain budget-limited, "
              f"not planning-limited:")
        for label, low in flagged:
            print(f"  {label:<20} N={low}")

    if args.latex:
        print("\n% --- LaTeX rows ---")
        for label, entry in rows.items():
            vals = [100 * entry["cells"][n]["plan_accuracy"] for n in SIZES]
            cells = " & ".join(f"{v/100:.2f}" for v in vals)
            print(f"{label:<20}& {cells} & {sum(vals)/len(vals)/100:.2f} \\\\")

    if args.json:
        Path(args.json).write_text(json.dumps(rows, indent=1), encoding="utf-8")
        print(f"\nwrote {args.json}")


if __name__ == "__main__":
    main()
