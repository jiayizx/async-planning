"""Plan validity checker for async planning evaluation.

Given a solver plan and the gold DAG graph, verifies whether the plan
correctly respects all dependency constraints and step durations.

The four-quadrant analysis this enables:

    answer_correct  &  plan_valid   → formalizer got everything right
    answer_correct  &  plan_invalid → lucky: wrong PDDL, coincidentally correct makespan
    answer_wrong    &  plan_valid   → overconstrained PDDL (extra edges push CP longer)
    answer_wrong    &  plan_invalid → complete failure

Note: plan validity requires the gold graph (only available for synthetic gen-data,
not for asynchow).

Validation uses the common schedule-v2 checker in task_graph.py. Historical
step-object fallback helpers below are retained for import compatibility only.
"""
from __future__ import annotations

import re
from collections import deque


# ── Helpers ──────────────────────────────────────────────────────────────────


def _topo_order_from_edges(n: int, edges: list) -> list[int]:
    """Compute topological order (Kahn's / FIFO queue) from edge list.

    Produces the same order as gen_dag._topo_step_order so that it matches
    the step numbering in the NL question even for old datasets that were
    generated before topo_order was saved.
    """
    adj: list[list[int]] = [[] for _ in range(n)]
    indeg = [0] * n
    for edge in edges:
        u, v = edge[0], edge[1]
        adj[u].append(v)
        indeg[v] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    order: list[int] = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order


def _extract_action_times(
    plan: list[tuple[float, str, float]],
) -> dict[str, tuple[float, float]]:
    """Return {action_name → (start_time, finish_time)} from solver plan.

    The action name is the first whitespace-delimited token of the action
    string.  When an action name appears more than once, only the first
    (earliest-starting) occurrence is kept.
    """
    times: dict[str, tuple[float, float]] = {}
    for start, action, dur in plan:
        name = action.split()[0]
        if name not in times:
            times[name] = (start, start + dur)
    return times


def _extract_step_times(
    plan: list[tuple[float, str, float]],
) -> dict[int, tuple[float, float]]:
    """Return {step_number (1-indexed) → (start_time, finish_time)} from solver plan.

    Used only by the legacy fallback path (when step_actions is unavailable).
    """
    step_times: dict[int, tuple[float, float]] = {}
    for start, action, dur in plan:
        matches = re.findall(r"\bstep(\d+)\b", action, re.IGNORECASE)
        if matches:
            k = int(matches[0])
            if k not in step_times:
                step_times[k] = (start, start + dur)
    return step_times


# ── Public API ────────────────────────────────────────────────────────────────


def check_plan_validity(
    plan: list[tuple[float, str, float]],
    graph: dict,
    duration_tolerance: float = 1e-6,
    step_actions: list[str] | None = None,
) -> tuple[bool, str]:
    """Common schedule-v2 feasibility check; optimality is scored separately.

    Gold actions must each occur exactly once. We do not infer action semantics
    from the solver's chosen step-object argument. An explicit unique mapping or
    complete indexed schema names are required. Recorded outputs with missing
    mappings can be marked unscorable by the offline audit, rather than silently
    interpreting an arbitrary parameter binding as an action identity.
    """
    from src.evaluation.task_graph import evaluate_schedule, map_solver_plan
    try:
        n = len(graph["durations"])
        if not step_actions:
            indexed = {}
            for _, name, _ in plan or []:
                schema = name.split()[0].lower()
                match = re.fullmatch(r"(?:(?:do|execute|perform)[_-]?)?(?:step[_-]?|s)([0-9]+)(?:[_-].*)?", schema)
                if match:
                    index = int(match.group(1))
                    if index in indexed and indexed[index] != schema:
                        return False, "ambiguous schema identifiers"
                    indexed[index] = schema
            if set(indexed) != set(range(1,n+1)):
                return False, "action mapping unavailable"
            step_actions = [indexed[i] for i in range(1,n+1)]
        if len(step_actions) != n:
            return False, "action mapping length mismatch"
        normalized = map_solver_plan(plan,step_actions)
        result = evaluate_schedule(normalized,graph,0,duration_tolerance=duration_tolerance)
        return result["valid"], "" if result["valid"] else result["error"]
    except (ValueError, TypeError, KeyError, IndexError) as exc:
        return False, str(exc)
