"""
Robo-Async Direct Planner Pipeline
------------------------------------
LLM-as-Planner baseline: skip PDDL formalization and ask the LLM to directly
output a temporal plan in OPTIC format.

Pipeline per task:
  1. Load task JSON → generate NL description
  2. LLM directly generates a temporal plan (OPTIC action-sequence format)
  3. Engine evaluates plan → success, makespan, makespan_ratio
  4. Save results to JSONL

Usage:
  python -m src.experiments.robo_async.run_planner \\
      --model openai/gpt-5-mini \\
      --out results/robo_async/planner/openai_gpt-5-mini
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

_ROOT = Path(__file__).resolve().parent.parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.experiments.utils import build_llm_client
from src.experiments.robo_async.tag_filter import (
    parse_tag_arg,
    summarize_by_tag,
    tag_filter_match,
)
from src.envs.robo_async.engine import EVALUATION_VERSION, Task, evaluate_from_text
from src.envs.robo_async.nl_generator import task_to_nl


# ── Prompt ────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """\
You are an expert kitchen scheduler. Given a cooking task, produce an optimal \
temporal plan that completes all required preparations as fast as possible by \
running independent actions in parallel.

OUTPUT FORMAT — one action per line.

If the task does NOT list robots, use exactly:
  <time>: (<action> <item>)  [<duration>]

If the task lists robots, use exactly:
  <time>: (<action> <robot> <item>)  [<duration>]

Rules:
1. <time> is the start time in seconds (float, 3 decimal places).
2. <action> is one of: grill, cut, fry, boil, toast, marinate, mash, stack.
3. <item> is the exact ingredient name from the task.
4. <robot> is required only when the task has a Robot Constraints section.
   Use one of the listed robot names exactly. A robot can run at most one action
   at a time.
5. <duration> must match the duration stated in the task for that action (float).
6. Actions on DIFFERENT items may start at the same time (run in parallel).
7. An item can only have one action running on it at a time.
8. STATE TRANSITIONS: each action requires the item to be in a specific state first:
   - grill:    item must be raw (or marinated, if the task specifies)
   - cut:      item must be raw
   - fry:      item must be raw (or cut, if the task specifies)
   - boil:     item must be raw
   - toast:    item must be raw
   - marinate: item must be cut first
   - mash:     item must be boiled first
   Apply actions in the correct order to satisfy these state requirements.
9. STATION CONSTRAINTS: each station has a maximum capacity (given in the task). \
   At most <capacity> actions of the same type may overlap in time. \
   For example, if the grill has capacity 1, only one grill action may run at a time — \
   the next grill action must start after the previous one ends. \
   Note: marinate and cut share the same cutting_board station concept differently — \
   marinate uses the marinator station, mash uses the cutting board.
10. stack(<item>) can only start AFTER the item has finished ALL required processing \
   (i.e. start time ≥ final processing end time).
11. Stack the items in the required order (bottom to top): \
    each stack action must start AFTER the previous stack action ends.
12. If the task has Temporal Constraints, enforce every stated wait exactly:
    if it says "after A finishes, wait at least W seconds before starting B",
    then start(B) must be >= end(A) + W.
13. If the task asks to maximize reward by a deadline, choose a feasible subset
    of candidate rewards. Do NOT try to complete all candidates unless they fit.
    Respect inventory limits, finish by the deadline, and prefer higher total reward.
14. Before answering, mentally simulate the plan:
    - no station exceeds capacity at any time
    - no robot runs two actions at once
    - no item receives two actions at once
    - every prerequisite action finishes before its dependent action starts
    - every temporal wait and deadline is satisfied
15. Output ONLY the plan lines — no explanation, no markdown fences.
"""

USER_TEMPLATE = """\
Produce a temporal plan for the following cooking task.

{nl}

IMPORTANT — use these EXACT item names (with underscores) in your plan:
{item_names}

If robots are listed in the task, include the robot argument in every action:
  <time>: (<action> <robot> <item>)  [<duration>]

Output only the plan lines in the format shown.
"""

# ── Plan parser ───────────────────────────────────────────────────────────────

_PLAN_LINE = re.compile(
    r"(\d+(?:\.\d+)?)\s*:\s*\((\w[\w-]*)((?:\s+\w[\w-]*)*)\)\s*\[(\d+(?:\.\d+)?)\]"
)


def _parse_plan(text: str) -> list[tuple[float, str, list[str], float]] | None:
    """Parse OPTIC-format plan text. Returns list of (t, action, args, dur) or None."""
    steps = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(";") or line.startswith("#"):
            continue
        m = _PLAN_LINE.match(line)
        if m:
            steps.append((
                float(m.group(1)),
                m.group(2).lower(),
                m.group(3).split(),
                float(m.group(4)),
            ))
    return steps if steps else None


def _plan_to_text(steps: list[tuple[float, str, list[str], float]]) -> str:
    lines = []
    for t, action, args, dur in sorted(steps, key=lambda s: s[0]):
        args_str = (" " + " ".join(args)) if args else ""
        lines.append(f"{t:.3f}: ({action}{args_str})  [{dur:.3f}]")
    return "\n".join(lines)


# ── Pipeline ──────────────────────────────────────────────────────────────────

def run(model_name: str, out_dir: str, task_dir: str,
        max_tasks: int | None, num_workers: int = 8, implicit: bool = False,
        include_tags: set[str] | None = None,
        exclude_tags: set[str] | None = None,
        max_tokens: int = 2048):

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    task_dicts = [
        json.loads(p.read_text())
        for p in sorted(Path(task_dir).glob("*.json"))
    ]
    if include_tags or exclude_tags:
        task_dicts = [
            td for td in task_dicts
            if tag_filter_match(td, include_tags or set(), exclude_tags or set())
        ]
    if max_tasks:
        task_dicts = task_dicts[:max_tasks]

    n = len(task_dicts)
    llm = build_llm_client(
        model_name=model_name,
        temperature=0.0,
        max_tokens=max_tokens,
        num_workers=num_workers,
    )

    # ── Stage 1: LLM → plan text (batched) ───────────────────────────────────
    print(f"Stage 1/2  LLM → plan  ({n} tasks, {num_workers} workers) …")
    nls = [task_to_nl(td, implicit=implicit) for td in task_dicts]
    messages_batch = [
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": USER_TEMPLATE.format(
                nl=nl,
                item_names="\n".join(f"- {name}" for name in td["items"]),
            )},
        ]
        for nl, td in zip(nls, task_dicts)
    ]
    raw_responses = llm.batch_chat(messages_batch)

    # ── Stage 2: engine evaluation ────────────────────────────────────────────
    print(f"Stage 2/2  Engine evaluation …\n")
    jsonl_path = out_path / "full_results.jsonl"
    jsonl_path.unlink(missing_ok=True)
    results = []

    for i, td in enumerate(task_dicts):
        task = Task.from_dict(td)
        resp = raw_responses[i]
        plan_text = resp if isinstance(resp, str) else (resp.content if resp else "")
        # Strip markdown fences if present
        plan_text = plan_text.strip()
        if "```" in plan_text:
            plan_text = re.sub(r"```[a-z]*\n?", "", plan_text).strip()

        steps = _parse_plan(plan_text)

        r = {
            "evaluation_version": EVALUATION_VERSION,
            "id":                  task.id,
            "difficulty":          td.get("difficulty"),
            "speedup_ratio":       td.get("speedup_ratio"),
            "optimal_makespan":    task.optimal_makespan,
            "sequential_makespan": task.sequential_makespan,
            "nl":                  nls[i],
            "llm_plan":            plan_text,
            "error_type":          None,
            "error":               "",
            "success":             False,
            "makespan":            None,
            "makespan_ratio":      None,
        }

        if not steps:
            r["error_type"] = "parse_error"
            r["error"]      = "LLM output contained no parseable plan lines"
        else:
            normalized_text = _plan_to_text(steps)
            eval_result = evaluate_from_text(normalized_text, task)
            r["success"]        = eval_result.success
            r["makespan"]       = eval_result.makespan
            r["makespan_ratio"] = round(eval_result.makespan_ratio, 4)
            r["evaluated_reward"] = eval_result.selected_reward
            if not eval_result.success:
                r["error_type"] = "eval_error"
                r["error"]      = eval_result.error

        status = "✓" if r["success"] else f"✗ ({r['error_type']})"
        ratio  = f"ratio={r['makespan_ratio']:.3f}" if r["makespan_ratio"] else ""
        print(f"  [{td['difficulty']:6s}] {task.id} ... {status}  {ratio}")

        results.append(r)
        with open(jsonl_path, "a") as f:
            f.write(json.dumps(r) + "\n")

    # ── Summary ───────────────────────────────────────────────────────────────
    n_success = sum(1 for r in results if r["success"])
    ratios = [
        r["makespan_ratio"]
        for r in results
        if r["success"] and r["makespan_ratio"] is not None
    ]
    avg_ratio = sum(ratios) / len(ratios) if ratios else 0.0

    summary = {
        "evaluation_version": EVALUATION_VERSION,
        "model":              model_name,
        "n_tasks":            n,
        "n_success":          n_success,
        "success_rate":       round(n_success / n, 4) if n else 0,
        "avg_makespan_ratio": round(avg_ratio, 4),
        "n_parse_error":      sum(1 for r in results if r["error_type"] == "parse_error"),
        "n_eval_error":       sum(1 for r in results if r["error_type"] == "eval_error"),
        "by_tag": summarize_by_tag(task_dicts, results),
    }
    (out_path / "summary.json").write_text(json.dumps(summary, indent=2))

    print(f"\n{'='*50}")
    print(f"Success rate:       {n_success}/{n} ({summary['success_rate']:.1%})")
    print(f"Avg makespan ratio: {avg_ratio:.3f}  (1.000 = optimal)")
    print(f"By tag:             {summary['by_tag']}")
    print(f"Results saved →     {out_path}/")


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",       required=True, help="e.g. gemini-3-flash, openai/gpt-5-mini")
    parser.add_argument("--out",         default="results/robo_async/planner/{model}/{mode}")
    parser.add_argument("--tasks",       default="data/robo_async/tasks")
    parser.add_argument("--max",         type=int, default=None, help="limit number of tasks (for testing)")
    parser.add_argument("--num-workers", type=int, default=8,    help="parallel LLM workers (batch_chat)")
    # Reasoning models count thinking tokens against this budget, so a Planner
    # budget below the Formalizer's makes the comparison a budget test rather
    # than a planning test.  The default preserves the submitted runs.
    parser.add_argument("--max-tokens",  type=int, default=2048,  help="output token budget")
    parser.add_argument("--implicit",    action="store_true", help="hide dependency hints in NL (implicit mode)")
    parser.add_argument("--include-tags", default="", help="comma-separated challenge tags to include")
    parser.add_argument("--exclude-tags", default="", help="comma-separated challenge tags to exclude")
    args = parser.parse_args()

    mode = "implicit" if args.implicit else "explicit"
    out_dir = args.out.format(model=args.model.replace("/", "_"), mode=mode)
    print(f"Model:       {args.model}")
    print(f"Mode:        {mode}")
    print(f"Tasks:       {args.tasks}")
    print(f"Out:         {out_dir}")
    print(f"LLM workers: {args.num_workers}")
    if args.include_tags:
        print(f"Include tags:{args.include_tags}")
    if args.exclude_tags:
        print(f"Exclude tags:{args.exclude_tags}")
    print()

    run(
        model_name=args.model,
        out_dir=out_dir,
        task_dir=args.tasks,
        max_tasks=args.max,
        num_workers=args.num_workers,
        implicit=args.implicit,
        include_tags=parse_tag_arg(args.include_tags),
        exclude_tags=parse_tag_arg(args.exclude_tags),
        max_tokens=args.max_tokens,
    )


if __name__ == "__main__":
    main()
