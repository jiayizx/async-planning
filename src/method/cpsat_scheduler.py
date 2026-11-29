"""CP-SAT scheduling backend for structured temporal plans.

The solver expects a domain-specific scheduling representation rather than
PDDL.  Each action is an interval with a fixed duration, optional unary/capacity
resource, and precedence dependencies.  The default objective is minimum
makespan, with optional deadline-aware delivery tardiness terms.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any


ALLOWED_ACTIONS = {
    "task",
    "grill",
    "cut",
    "fry",
    "boil",
    "toast",
    "marinate",
    "mash",
    "stack",
}


@dataclass(frozen=True)
class ScheduleAction:
    id: str
    action: str
    item: str
    duration: float
    station: str | None = None
    eligible_robots: tuple[str, ...] = ()
    hidden: bool = False
    earliest_start: float = 0
    fixed_start: float | None = None


@dataclass(frozen=True)
class ScheduleDependency:
    before: str
    after: str
    min_lag: float = 0


@dataclass(frozen=True)
class ScheduleResult:
    status: str
    optimal: bool
    makespan: float | None
    plan: list[tuple[float, str, float]]
    error: str = ""

    def to_plan_text(self) -> str:
        return "\n".join(
            f"{start:.3f}: ({action})  [{dur:.3f}]"
            for start, action, dur in self.plan
        )


def _coerce_duration(value: Any) -> int:
    if isinstance(value, str):
        value = value.strip().lower().replace("seconds", "").replace("second", "").strip()
    duration = float(value)
    if duration <= 0:
        raise ValueError(f"duration must be positive, got {value!r}")
    rounded = round(duration)
    if abs(duration - rounded) > 1e-6:
        raise ValueError(
            f"CP-SAT backend currently expects integer-second durations, got {duration}"
        )
    return int(rounded)


def _coerce_nonnegative_int(value: Any) -> int:
    if value in (None, ""):
        return 0
    if isinstance(value, str):
        value = value.strip().lower().replace("seconds", "").replace("second", "").strip()
    lag = float(value)
    if lag < 0:
        raise ValueError(f"min_lag must be nonnegative, got {value!r}")
    rounded = round(lag)
    if abs(lag - rounded) > 1e-6:
        raise ValueError(f"min_lag must be an integer number of seconds, got {lag}")
    return int(rounded)


def parse_schedule_spec(
    spec: dict[str, Any],
    *,
    valid_items: set[str] | None = None,
    station_capacities: dict[str, int] | None = None,
    robots: list[str] | None = None,
) -> tuple[list[ScheduleAction], list[ScheduleDependency]]:
    """Validate and normalize a JSON scheduling spec.

    Expected shape:
      {"actions": [{"id", "action", "item", "duration", "station"}],
       "dependencies": [{"predecessor", "successor"}] or [["a", "b"]]}

    The legacy {"before", "after"} dependency keys are still accepted. Both
    shapes mean the first action must finish before the second action can start.
    """
    if not isinstance(spec, dict):
        raise ValueError("schedule spec must be a JSON object")

    raw_actions = spec.get("actions")
    if not isinstance(raw_actions, list) or not raw_actions:
        raise ValueError("schedule spec must contain a non-empty actions list")

    capacities = station_capacities or {}
    actions: list[ScheduleAction] = []
    seen: set[str] = set()
    for raw in raw_actions:
        if not isinstance(raw, dict):
            raise ValueError("each action must be an object")
        action_id = str(raw.get("id", "")).strip()
        action = str(raw.get("action", "")).strip().lower()
        item = str(raw.get("item", "")).strip()
        station_raw = raw.get("station", None)
        station = None if station_raw in (None, "", "none", "null") else str(station_raw).strip()
        raw_eligible = raw.get("eligible_robots", [])
        if raw_eligible in (None, "", "all"):
            raw_eligible = []
        if isinstance(raw_eligible, str):
            eligible_robots = (raw_eligible,)
        else:
            eligible_robots = tuple(str(r).strip() for r in raw_eligible if str(r).strip())

        if not action_id:
            raise ValueError("each action needs a non-empty id")
        if action_id in seen:
            raise ValueError(f"duplicate action id: {action_id}")
        if action not in ALLOWED_ACTIONS:
            raise ValueError(f"unknown action '{action}' in {action_id}")
        if not item:
            raise ValueError(f"action {action_id} needs an item")
        if valid_items is not None and item not in valid_items:
            raise ValueError(f"action {action_id} references unknown item '{item}'")
        if action in {"stack", "task"}:
            station = None
        elif station is None:
            raise ValueError(f"non-stack action {action_id} needs a station")
        if station is not None and capacities and station not in capacities:
            raise ValueError(f"action {action_id} references unknown station '{station}'")
        if robots is not None:
            valid_robots = set(robots)
            unknown = set(eligible_robots) - valid_robots
            if unknown:
                raise ValueError(f"action {action_id} references unknown robots: {sorted(unknown)}")

        actions.append(
            ScheduleAction(
                id=action_id,
                action=action,
                item=item,
                duration=_coerce_duration(raw.get("duration")),
                station=station,
                eligible_robots=eligible_robots,
                hidden=bool(raw.get("hidden", False)),
                earliest_start=_coerce_nonnegative_int(raw.get("earliest_start", 0)),
                fixed_start=(
                    _coerce_nonnegative_int(raw.get("fixed_start"))
                    if raw.get("fixed_start", None) not in (None, "")
                    else None
                ),
            )
        )
        seen.add(action_id)

    raw_deps = spec.get("dependencies", [])
    if not isinstance(raw_deps, list):
        raise ValueError("dependencies must be a list")

    dependencies: list[ScheduleDependency] = []
    for raw in raw_deps:
        if isinstance(raw, dict):
            before = str(raw.get("predecessor", raw.get("before", ""))).strip()
            after = str(raw.get("successor", raw.get("after", ""))).strip()
            min_lag = _coerce_nonnegative_int(raw.get("min_lag", raw.get("lag", 0)))
        elif isinstance(raw, (list, tuple)) and len(raw) == 2:
            before = str(raw[0]).strip()
            after = str(raw[1]).strip()
            min_lag = 0
        else:
            raise ValueError(
                "each dependency must be {'predecessor','successor'}, "
                "{'before','after'}, or [predecessor, successor]"
            )
        if before not in seen or after not in seen:
            raise ValueError(f"dependency references unknown action: {before!r} -> {after!r}")
        if before == after:
            raise ValueError(f"self dependency is not allowed: {before}")
        dependencies.append(ScheduleDependency(before=before, after=after, min_lag=min_lag))

    return actions, dependencies


def solve_schedule(
    actions: list[ScheduleAction],
    dependencies: list[ScheduleDependency] | list[tuple[str, str]],
    *,
    station_capacities: dict[str, int] | None = None,
    robots: list[str] | None = None,
    timeout: float = 120.0,
    deadline_objectives: list[dict[str, Any]] | None = None,
    time_scale: int = 1,
    num_workers: int | None = None,
) -> ScheduleResult:
    """Solve a structured schedule optimally with OR-Tools CP-SAT."""
    try:
        from ortools.sat.python import cp_model
    except ImportError as exc:
        return ScheduleResult(
            status="MISSING_DEPENDENCY",
            optimal=False,
            makespan=None,
            plan=[],
            error="Missing dependency 'ortools'. Install requirements.txt to use CP-SAT.",
        )

    if not actions:
        return ScheduleResult("INVALID", False, None, [], "no actions to schedule")

    if not isinstance(time_scale, int) or time_scale < 1:
        raise ValueError('time_scale must be a positive integer')

    def ticks(value):
        scaled = float(value) * time_scale
        if not math.isfinite(scaled) or abs(scaled - round(scaled)) > 1e-5:
            raise ValueError(f'time {value} is not representable at scale {time_scale}')
        return int(round(scaled))

    action_by_id = {a.id: a for a in actions}
    if len(action_by_id) != len(actions):
        raise ValueError('duplicate action IDs')
    # Releases and lags can make the serial duration sum an invalid horizon.
    horizon = (sum(ticks(a.duration) for a in actions)
               + sum(ticks(d.min_lag) for d in dependencies if isinstance(d, ScheduleDependency))
               + max((ticks(max(a.earliest_start, a.fixed_start or 0)) for a in actions), default=0))
    model = cp_model.CpModel()

    starts = {}
    ends = {}
    intervals = {}
    for a in actions:
        starts[a.id] = model.NewIntVar(0, horizon, f"start_{a.id}")
        ends[a.id] = model.NewIntVar(0, horizon, f"end_{a.id}")
        intervals[a.id] = model.NewIntervalVar(
            starts[a.id],
            ticks(a.duration),
            ends[a.id],
            f"interval_{a.id}",
        )
        if a.fixed_start is not None:
            model.Add(starts[a.id] == ticks(a.fixed_start))
        if a.earliest_start > 0:
            model.Add(starts[a.id] >= ticks(a.earliest_start))

    robot_assignments = {}
    robot_intervals: dict[str, list] = {}
    if robots:
        valid_robots = list(robots)
        for a in actions:
            eligible = list(a.eligible_robots) if a.eligible_robots else valid_robots
            bools = []
            for robot in eligible:
                assigned = model.NewBoolVar(f"assign_{a.id}_{robot}")
                robot_assignments[(a.id, robot)] = assigned
                bools.append(assigned)
                robot_interval = model.NewOptionalIntervalVar(
                    starts[a.id],
                    ticks(a.duration),
                    ends[a.id],
                    assigned,
                    f"interval_{a.id}_{robot}",
                )
                robot_intervals.setdefault(robot, []).append(robot_interval)
            model.AddExactlyOne(bools)

        for robot, r_intervals in robot_intervals.items():
            model.AddNoOverlap(r_intervals)

    for dep in dependencies:
        if isinstance(dep, ScheduleDependency):
            before, after, min_lag = dep.before, dep.after, dep.min_lag
        else:
            before, after = dep
            min_lag = 0
        model.Add(starts[after] >= ends[before] + ticks(min_lag))

    capacities = station_capacities or {}
    by_station: dict[str, list[ScheduleAction]] = {}
    for a in actions:
        if a.station:
            by_station.setdefault(a.station, []).append(a)

    for station, station_actions in by_station.items():
        station_intervals = [intervals[a.id] for a in station_actions]
        cap = int(capacities.get(station, 1))
        if cap <= 1:
            model.AddNoOverlap(station_intervals)
        else:
            model.AddCumulative(station_intervals, [1] * len(station_intervals), cap)

    makespan = model.NewIntVar(0, horizon, "makespan")
    model.AddMaxEquality(makespan, [ends[a.id] for a in actions])

    deadline_objectives = deadline_objectives or []
    tardiness_terms = []
    for i, objective in enumerate(deadline_objectives):
        action_ids = [str(aid) for aid in objective.get("action_ids", []) if str(aid) in action_by_id]
        if not action_ids:
            continue
        completion = model.NewIntVar(0, horizon, f"deadline_completion_{i}")
        model.AddMaxEquality(completion, [ends[action_id] for action_id in action_ids])
        deadline = ticks(objective.get("deadline", 0))
        if objective.get('hard'):
            model.Add(completion <= deadline)
            continue
        tardiness = model.NewIntVar(0, horizon, f"deadline_tardiness_{i}")
        model.Add(tardiness >= completion - deadline)
        model.Add(tardiness >= 0)
        weight = max(1, int(objective.get("weight", 1)))
        tardiness_terms.append((tardiness, weight))

    if tardiness_terms:
        objective_expr = makespan
        big_m = horizon + 1
        for tardiness, weight in tardiness_terms:
            objective_expr += tardiness * (weight * big_m)
        model.Minimize(objective_expr)
    else:
        model.Minimize(makespan)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(timeout)
    if num_workers is not None:
        solver.parameters.num_search_workers = num_workers
    status_code = solver.Solve(model)
    status = solver.StatusName(status_code)

    if status_code not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return ScheduleResult(status, False, None, [], f"CP-SAT returned {status}")

    plan = []
    for action_id, a in action_by_id.items():
        start = float(solver.Value(starts[action_id])) / time_scale
        robot = None
        if robots:
            for candidate in (a.eligible_robots or tuple(robots)):
                if solver.Value(robot_assignments[(action_id, candidate)]):
                    robot = candidate
                    break
        if a.action == "task":
            action_text = a.id
        else:
            action_text = f"{a.action} {robot} {a.item}" if robot else f"{a.action} {a.item}"
        if not a.hidden:
            plan.append((start, action_text, float(a.duration)))
    plan.sort(key=lambda row: (row[0], row[1]))

    return ScheduleResult(
        status=status,
        optimal=(status_code == cp_model.OPTIMAL),
        makespan=float(solver.Value(makespan)) / time_scale,
        plan=plan,
        error="" if status_code == cp_model.OPTIMAL else "CP-SAT found a feasible plan but did not prove optimality",
    )
