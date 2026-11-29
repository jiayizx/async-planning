"""Deterministic evaluation of Planner outputs.

The Planner emits a structured plan containing an action list (with durations),
a dependency list, and its own ``final_answer_seconds``.  Grading the LLM's own
``final_answer_seconds`` conflates two abilities: recovering the task structure
from natural language, and performing critical-path arithmetic over the graph it
recovered.  The Formalizer never performs the second, because the solver does it.

The functions here recompute the makespan from the plan itself, so that the
Planner is graded on the plan it produced rather than on the arithmetic it
carried out.  This matches how Robo Challenge already evaluates the Planner, and
is the metric reported for AsyncPlan-XXL.

Every function is pure and depends only on data that is written to
``full_results.jsonl``, so results can be re-derived after the fact by
``scripts/audit_planner.py`` without re-running any model.
"""
from __future__ import annotations

import re
from typing import Any

from src.evaluation.task_graph import (
    earliest_schedule, evaluate_schedule, graph_scores, parse_graph,
)


def _step_id(raw: Any) -> int | None:
    """Map an action identifier such as ``"step12"`` onto its step number."""
    match = re.search(r"(\d+)", str(raw))
    return int(match.group(1)) if match else None


def critical_path_makespan(actions: Any, dependencies: Any) -> float | None:
    """Strict longest-path makespan, without silently repairing invalid graphs."""
    try:
        durations, edges = parse_graph({"actions":actions,"dependencies":dependencies or []})
        return max(start+duration for start,_,duration in earliest_schedule(durations,edges))
    except (ValueError, TypeError, KeyError, OverflowError):
        return None


def _dep_endpoints(dep: Any) -> tuple[Any, Any]:
    """Accept the ``{"before": ..., "after": ...}`` schema and its variants."""
    if isinstance(dep, dict):
        return (dep.get("before", dep.get("from")), dep.get("after", dep.get("to")))
    if isinstance(dep, (list, tuple)) and len(dep) == 2:
        return (dep[0], dep[1])
    return (None, None)


def planner_step_graph(planner_json: Any):
    """Return the validated graph, or None; no rounding or endpoint dropping."""
    try:
        return parse_graph(planner_json)
    except (ValueError, TypeError, KeyError, OverflowError):
        return None


def gold_step_graph(graph: dict[str, Any]) -> tuple[dict[int, int], set[tuple[int, int]]]:
    """Normalise a gold ``graph`` field onto the same step-number space."""
    durations_by_node = graph["durations"]
    step_to_node = graph.get("step_to_node") or {str(i + 1): i for i in range(len(durations_by_node))}
    node_to_step = {int(node): int(step) for step, node in step_to_node.items()}
    durations = {node_to_step[i]: int(d) for i, d in enumerate(durations_by_node)}
    edges = {(node_to_step[int(u)], node_to_step[int(v)]) for u, v in graph["edges"]}
    return durations, edges


def grade_plan(planner_json: Any, gold_seconds: Any, gold_graph: dict[str, Any] | None) -> dict[str, Any]:
    """Common schedule success plus separate semantic graph faithfulness.

    The schedule is derived only from the prediction. Gold is consulted only by
    validation. Redundant edges do not invalidate an equivalent task graph.
    ``graph_exact`` retains the old stricter structural diagnostic separately.
    """
    emitted = planner_json is not None
    result = {"emitted": emitted, "script_seconds": None, "script_correct": False,
              "plan_correct": False if gold_graph is not None else None,
              "graph_exact": False, "graph_equivalent": False, "error": None,
              "metric_version": "schedule-v2"}
    try:
        durations, edges = parse_graph(planner_json)
        schedule = earliest_schedule(durations, edges)
        makespan = max(start+duration for start,_,duration in schedule)
        from src.evaluation.task_graph import number, OBJECTIVE_TOLERANCE
        result.update(script_seconds=makespan,
                      script_correct=gold_seconds is not None and abs(makespan-number(gold_seconds)) < OBJECTIVE_TOLERANCE)
        if gold_graph is not None:
            result.update(graph_scores(durations, edges, gold_graph))
            verdict = evaluate_schedule(schedule, gold_graph, gold_seconds)
            result.update(plan_correct=verdict["success"], error=verdict["error"])
    except (ValueError, TypeError, KeyError, OverflowError) as exc:
        result["error"] = str(exc)
    return result
