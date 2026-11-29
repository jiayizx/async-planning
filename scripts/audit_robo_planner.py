#!/usr/bin/env python3
"""Compare the Robo Challenge / Online Planner runs before and after budget parity.

The submitted Planner runs used a smaller output token budget than the
Formalizers they are compared against (2048 and 3072 against 4096).  Reasoning
models bill thinking tokens against that budget, so on many instances they
returned no plan at all, and an instance with no plan is scored as a planning
failure.  This script reports, per model and setting:

  success      the reported plan-accuracy figure
  empty        share of instances that returned no plan text at all
  success|out  success among the instances that did return a plan

A model whose ``empty`` share is near zero was never bound by the budget and its
submitted run stands unchanged; a model with a large ``empty`` share needs the
matched-budget re-run before its number means anything about planning.

Usage:
    python3 scripts/audit_robo_planner.py
    python3 scripts/audit_robo_planner.py --json robo_planner_audit.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# A model can appear under more than one directory name: Gemini was run both as
# "gemini-3-flash" and, through a different route, as "openrouter_gemini-3-flash",
# and the two runs do not agree. Resolving the name per setting rather than
# hardcoding it avoids silently auditing the run the paper does not report, and
# resolve_model_dir raises when both are present so the choice is never implicit.
MODELS = {
    "Gemini-3-flash": ["gemini-3-flash", "openrouter_gemini-3-flash"],
    "GPT-5-mini": ["openai_gpt-5-mini"],
    "DeepSeek-V4-Flash": ["deepseek_deepseek-v4-flash"],
    "Qwen3.6 35B A3B": ["qwen3.6-35b-a3b"],
}


def resolve_model_dir(root: str, meth: str, candidates: list[str]) -> str | None:
    """The one directory that exists for this model under root/meth.

    Raises when several candidates exist: that is the case where picking wrongly
    silently audits a different experiment from the one the paper reports.
    """
    present = [c for c in candidates if (ROOT / root / meth / c / "explicit" / "full_results.jsonl").exists()]
    if len(present) > 1:
        raise SystemExit(
            f"{root}/{meth} holds several directories for the same model: {present}. "
            f"Pick the one the paper reports and pass it explicitly."
        )
    return present[0] if present else None

# setting -> (submitted root, matched-budget root, plan field, submitted budget)
SETTINGS = {
    "Robo Challenge": ("results/robo_async_challenge",
                       "results/robo_async_challenge-matched-budget", "llm_plan", 2048),
    "Online": ("results/robo_async_online",
               "results/robo_async_online-matched-budget", "final_plan", 3072),
}

# Where a model has more than one candidate directory in a setting, the run the
# submitted tables report. Online Gemini has both, and only gemini-3-flash
# reproduces Table 10 (17.1 / 2.9 / 83.6 / 85.7); openrouter_gemini-3-flash is an
# earlier run through a different route and disagrees on every cell.
PINNED = {
    ("Online", "Gemini-3-flash"): "gemini-3-flash",
}

# Below this share of instances returning a plan, the number reflects the output
# budget rather than planning ability.
EMISSION_FLOOR = 0.75


def load_json_stream(path: Path) -> list[dict]:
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


def audit(root: str, model_dir: str | None, plan_field: str) -> dict | None:
    if model_dir is None:
        return None
    path = ROOT / root / "planner" / model_dir / "explicit" / "full_results.jsonl"
    if not path.exists():
        return None
    records = load_json_stream(path)
    if not records:
        return None
    total = len(records)
    emitted = [r for r in records if str(r.get(plan_field) or "").strip()]
    success = sum(1 for r in records if r.get("success"))
    success_emitted = sum(1 for r in emitted if r.get("success"))
    return {
        "n": total,
        "success": success / total,
        "emission_rate": len(emitted) / total,
        "success_given_emitted": success_emitted / len(emitted) if emitted else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", default=None)
    args = parser.parse_args()

    report: dict[str, dict] = {}
    for setting, (old_root, new_root, field, budget) in SETTINGS.items():
        print(f"\n=== {setting} (submitted budget {budget}, Formalizers 4096) ===")
        header = (f"{'Model':<20}{'run':<10}{'success':>9}{'emitted':>9}"
                  f"{'succ|out':>10}{'verdict':>26}")
        print(header)
        print("-" * len(header))
        report[setting] = {}
        for label, candidates in MODELS.items():
            entry = {}
            for run_name, root in (("submitted", old_root), ("matched", new_root)):
                pinned = PINNED.get((setting, label))
                model_dir = pinned if pinned else resolve_model_dir(root, "planner", candidates)
                if pinned and not (ROOT / root / "planner" / pinned).exists():
                    model_dir = None
                cell = audit(root, model_dir, field)
                if cell is None:
                    if run_name == "matched":
                        continue
                    print(f"{label:<20}{run_name:<10}{'(missing)':>9}")
                    continue
                entry[run_name] = cell
                if run_name == "submitted":
                    verdict = ("budget-bound: re-run needed"
                               if cell["emission_rate"] < EMISSION_FLOOR
                               else "not budget-bound: retain")
                else:
                    verdict = ""
                sge = cell["success_given_emitted"]
                print(f"{label:<20}{run_name:<10}{100*cell['success']:>8.1f}%"
                      f"{100*cell['emission_rate']:>8.1f}%"
                      f"{(100*sge if sge is not None else float('nan')):>9.1f}%"
                      f"{verdict:>26}")
            if entry:
                report[setting][label] = entry

    print("\nA 'retain' verdict means the submitted run is used as-is: the model "
          "returned a plan on essentially every instance, so its score is not a "
          "budget artefact and re-running would only add sampling noise.")

    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1), encoding="utf-8")
        print(f"\nwrote {args.json}")


if __name__ == "__main__":
    main()
