"""Strict DAG normalization and common gold-schedule evaluation.

Graph faithfulness and schedule success are deliberately separate. Neither
normalization nor earliest-start scheduling consults gold constraints.
"""
from __future__ import annotations

import math
import re

DURATION_TOLERANCE = 1e-6
TIME_TOLERANCE = 1e-6
# OPTIC adds millisecond separation between durative actions. Objectives in this
# benchmark are integer seconds; allow less than half a second for every method.
OBJECTIVE_TOLERANCE = 0.5


def number(value):
    if isinstance(value, bool):
        raise ValueError("boolean numeric value")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("non-finite numeric value")
    return result


def step_id(value):
    if isinstance(value, int) and not isinstance(value, bool) and value > 0:
        return value
    match = re.fullmatch(r"(?:step[_ -]?|s)?([1-9][0-9]*)", str(value), re.I)
    if not match:
        raise ValueError(f"unknown step identifier: {value!r}")
    return int(match.group(1))


def gold_graph(graph):
    mapping = graph.get("step_to_node") or {str(i + 1): i for i in range(len(graph["durations"]))}
    inverse = {int(node): int(step) for step, node in mapping.items()}
    return ({inverse[i]: number(d) for i, d in enumerate(graph["durations"])},
            {(inverse[int(e[0])], inverse[int(e[1])]) for e in graph["edges"]})


def parse_graph(spec):
    if not isinstance(spec, dict) or not isinstance(spec.get("actions"), list) or not spec["actions"]:
        raise ValueError("missing action list")
    durations = {}
    for action in spec["actions"]:
        if not isinstance(action, dict):
            raise ValueError("invalid action")
        key = step_id(action["id"])
        duration = number(action["duration"])
        if key in durations or duration <= 0:
            raise ValueError("duplicate action or nonpositive duration")
        durations[key] = duration
    edges = set()
    dependencies = spec.get("dependencies", [])
    if not isinstance(dependencies, list):
        raise ValueError("invalid dependency list")
    for edge in dependencies:
        if isinstance(edge, dict):
            a, b = edge.get("before", edge.get("from")), edge.get("after", edge.get("to"))
        elif isinstance(edge, (list, tuple)) and len(edge) == 2:
            a, b = edge
        else:
            raise ValueError("invalid dependency")
        a, b = step_id(a), step_id(b)
        if a not in durations or b not in durations or a == b:
            raise ValueError("unknown endpoint or self dependency")
        edges.add((a, b))
    earliest_schedule(durations, edges)  # rejects cycles
    return durations, edges


def earliest_schedule(durations, edges):
    preds = {i: set() for i in durations}
    succs = {i: set() for i in durations}
    for a, b in edges:
        if a not in durations or b not in durations:
            raise ValueError("unknown endpoint")
        preds[b].add(a)
        succs[a].add(b)
    degree = {i: len(p) for i, p in preds.items()}
    queue = sorted(i for i in durations if degree[i] == 0)
    starts, ends = {}, {}
    for i in queue:
        starts[i] = max((ends[p] for p in preds[i]), default=0.0)
        ends[i] = starts[i] + durations[i]
        for j in sorted(succs[i]):
            degree[j] -= 1
            if degree[j] == 0:
                queue.append(j)
    if len(ends) != len(durations):
        raise ValueError("cyclic graph")
    return [(starts[i], i, durations[i]) for i in sorted(starts)]


def closure(durations, edges):
    schedule = earliest_schedule(durations, edges)
    order = sorted(schedule, key=lambda s: (s[0], s[1]))
    ancestors = {i: set() for i in durations}
    preds = {i: set() for i in durations}
    for a, b in edges:
        preds[b].add(a)
    for _, i, _ in order:
        for p in preds[i]:
            ancestors[i].add(p)
            ancestors[i].update(ancestors[p])
    return {(a, b) for b, parents in ancestors.items() for a in parents}


def graph_scores(durations, edges, gold):
    gd, ge = gold_graph(gold)
    pred, target = closure(durations, edges), closure(gd, ge)
    overlap = len(pred & target)
    return {"duration_match": sum(i in durations and abs(durations[i]-d) <= DURATION_TOLERANCE for i,d in gd.items()) / len(gd),
            "action_count_match": set(durations) == set(gd),
            "dep_precision": overlap / len(pred) if pred else float(not target),
            "dep_recall": overlap / len(target) if target else 1.0,
            "graph_exact": durations == gd and edges == ge,
            "graph_equivalent": set(durations) == set(gd) and all(abs(durations[i]-d) <= DURATION_TOLERANCE for i,d in gd.items()) and pred == target}


def evaluate_schedule(plan, gold, gold_seconds, *, duration_tolerance=DURATION_TOLERANCE):
    """plan contains (start, gold-step identifier, duration), once per action."""
    result = {"valid": False, "optimal": False, "success": False, "makespan": None, "error": None}
    try:
        gd, ge = gold_graph(gold)
        times = {}
        if not isinstance(plan, list) or not plan:
            raise ValueError("missing schedule")
        for start, action, duration in plan:
            key = step_id(action)
            start, duration = number(start), number(duration)
            if key in times or key not in gd:
                raise ValueError("duplicate or unknown action")
            if start < 0 or duration <= 0 or abs(duration-gd[key]) > duration_tolerance:
                raise ValueError("invalid start or duration")
            times[key] = (start, start+duration)
        if set(times) != set(gd):
            raise ValueError("missing action")
        for a,b in ge:
            if times[b][0]+TIME_TOLERANCE < times[a][1]:
                raise ValueError("gold precedence violation")
        makespan = max(t[1] for t in times.values())
        optimal = abs(makespan-number(gold_seconds)) < OBJECTIVE_TOLERANCE
        result.update(valid=True, optimal=optimal, success=optimal, makespan=makespan)
        if not optimal:
            result["error"] = "nonoptimal makespan"
    except (ValueError, TypeError, KeyError, OverflowError) as exc:
        result["error"] = str(exc)
    return result


def map_solver_plan(plan, step_actions):
    """Use an explicit, unique schema-name mapping; never guess from arguments.

    A parameterized schema may have been applied to the wrong step object. The
    intended semantic action is its schema name, so duplicates remain duplicates.
    """
    if not step_actions or len(set(step_actions)) != len(step_actions):
        raise ValueError("missing or ambiguous action mapping")
    mapping = {name.lower(): i+1 for i,name in enumerate(step_actions)}
    output = []
    for start, action, duration in plan or []:
        name = action.split()[0].lower()
        if name not in mapping:
            raise ValueError("unmapped action")
        output.append((start, mapping[name], duration))
    return output
