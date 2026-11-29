"""Compile continuation constraints without losing execution-time anchors.

The solver uses integer ticks at millisecond precision for online calls; public
inputs and outputs remain seconds. Completed actions become release bounds,
and running actions retain their exact remaining duration and held resources.
"""
from __future__ import annotations

import copy
from dataclasses import replace
import math
import time

from src.envs.robo_async.engine import ACTION_STATION
from src.method.cpsat_scheduler import ScheduleAction, ScheduleDependency, ScheduleResult, parse_schedule_spec, solve_schedule

ONLINE_TIME_SCALE = 1_000


def step_id(step):
    return f'{step.action}_{step.args[-1]}'


def prepare_continuation(spec, task, completed, ongoing, now, *, optional_goals=False):
    """Validate a suffix and retain dependencies on its committed prefix.

    Unknown endpoints are errors. Only constraints wholly outside an optional
    selected goal subset, or already satisfied by the prefix, can be removed.
    """
    future = {str(a.get('id', '')).strip() for a in spec.get('actions', [])}
    prefix = {step_id(s): s for s in [*completed, *ongoing]}
    if len(prefix) != len(completed) + len(ongoing):
        raise ValueError('duplicate committed actions')
    if future & prefix.keys():
        raise ValueError('suffix repeats a committed action')
    releases = {}
    deps = []
    for dep in spec.get('dependencies', []):
        if isinstance(dep, dict):
            before = str(dep.get('predecessor', dep.get('before', ''))).strip()
            after = str(dep.get('successor', dep.get('after', ''))).strip()
            lag = float(dep.get('min_lag', dep.get('lag', 0)) or 0)
        elif isinstance(dep, (tuple, list)) and len(dep) == 2:
            before, after = map(str, dep)
            lag = 0.0
        else:
            raise ValueError('invalid dependency')
        if not math.isfinite(lag) or lag < 0:
            raise ValueError('invalid minimum lag')
        if after in prefix:
            if before not in prefix or prefix[after].t_start < prefix[before].t_end + lag - 1e-6:
                raise ValueError('committed prefix violates temporal dependency')
        elif after in future:
            if before in prefix:
                releases[after] = max(releases.get(after, 0), prefix[before].t_end + lag - now, 0)
            elif before in future:
                deps.append(dep)
            else:
                raise ValueError(f'unknown temporal predecessor {before!r}')
        elif optional_goals and before not in future:
            continue
        else:
            raise ValueError(f'unknown temporal successor {after!r}')
    clean = {**copy.deepcopy(spec), 'dependencies': deps}
    actions, dependencies = (parse_schedule_spec(
        clean, valid_items=set(task['items']), station_capacities=task.get('stations', {}),
        robots=task.get('robots')) if clean.get('actions') else ([], []))
    actions = [replace(a, earliest_start=max(a.earliest_start, releases.get(a.id, 0))) for a in actions]
    visible = list(actions)
    for step in ongoing:
        remaining = step.t_end - now
        if remaining <= 0 or step.t_start >= now:
            raise ValueError('invalid ongoing interval')
        item = step.args[-1]
        robot = step.args[0] if len(step.args) == 2 else None
        blocker = 'ongoing_' + step_id(step)
        actions.append(ScheduleAction(
            id=blocker, action=step.action, item=item, duration=remaining,
            station=ACTION_STATION.get(step.action), eligible_robots=(robot,) if robot else (),
            hidden=True, fixed_start=0))
        dependencies.extend(ScheduleDependency(blocker, a.id) for a in visible if a.item == item)
    return actions, dependencies


def deadline_constraints(snapshot, actions, now):
    constraints = []
    for delivery in snapshot.get('all_deliveries', snapshot.get('deliveries', [])):
        if delivery.get('deadline') is None:
            continue
        items = set(delivery.get('required_states', {})) | set(delivery.get('stack_order', []))
        relevant = [a.id for a in actions if a.item in items]
        if relevant:
            constraints.append({'action_ids': relevant, 'deadline': float(delivery['deadline']) - now, 'hard': True})
    if snapshot.get('deadline') is not None and actions:
        constraints.append({'action_ids': [a.id for a in actions],
                            'deadline': float(snapshot['deadline']) - now, 'hard': True})
    return constraints


def solve_online_spec(spec, task, snapshot, completed, ongoing, now, *, timeout=30, canonical=False):
    """Solve a supplied spec; optional-subset optimality requires all rivals ruled out."""
    from src.experiments.robo_async.run_cpsat_formalizer import (
        _validate_optimization_spec, _resource_feasible, _schedule_spec_for_goal)
    import itertools
    expires = time.monotonic() + timeout

    def solve_one(schedule_spec, *, optional=False):
        if canonical or optional:
            # A stack action has no start-state effect in the simulator, so the
            # canonical goal compiler still emits it while it is running.
            running_stack = {step_id(s) for s in ongoing if s.action == 'stack'}
            schedule_spec = {**schedule_spec, 'actions': [a for a in schedule_spec.get('actions', [])
                                                        if a['id'] not in running_stack]}
        actions, deps = prepare_continuation(schedule_spec, task, completed, ongoing, now, optional_goals=optional)
        result = (solve_schedule(actions, deps, station_capacities=task.get('stations', {}),
                                 robots=task.get('robots'), timeout=max(0.001, expires-time.monotonic()), time_scale=ONLINE_TIME_SCALE, num_workers=1,
                                 deadline_objectives=deadline_constraints(snapshot, actions, now))
                  if actions else ScheduleResult('OPTIMAL', True, 0, []))
        normalized = {'actions': [a.__dict__ for a in actions],
                      'dependencies': [d.__dict__ for d in deps]}
        return normalized, result

    if not (spec.get('mode') == 'optimize' or spec.get('objective') == 'maximize_reward_under_deadline'):
        return solve_one(spec)
    opt = _validate_optimization_spec(spec, task)
    candidates = opt['candidate_goals']
    best = None
    unresolved_rewards = []
    # Empty selection is a real feasible option; ongoing work remains committed.
    subsets = [subset for size in range(len(candidates) + 1)
               for subset in itertools.combinations(candidates, size)
               if _resource_feasible(subset, opt['inventory_limits'])]
    subsets.sort(key=lambda subset: sum(int(c['reward']) for c in subset), reverse=True)
    for subset in subsets:
        reward = sum(int(c['reward']) for c in subset)
        if best is not None and reward < best[0][0]:
            break  # All remaining rewards are strictly dominated.
        if time.monotonic() >= expires:
            unresolved_rewards.append(reward)
            break
        required = {**task.get('goal', {}).get('required_states', {}),
                    **{c['item']: c['state'] for c in subset}}
        candidate_spec = _schedule_spec_for_goal(task, required, task.get('goal', {}).get('stack_order', []))
        normalized, sr = solve_one(candidate_spec, optional=True)
        if not sr.optimal and sr.status != 'INFEASIBLE':
            unresolved_rewards.append(reward)
        if sr.makespan is None or sr.makespan > float(opt['deadline']) - now + 1e-6:
            continue
        ids = tuple(str(c['id']) for c in subset)
        key = (reward, -sr.makespan, ids)
        if best is None or key > best[0]:
            best = (key, {**opt, 'selected_goal_ids': list(ids), 'selected_required_states': required,
                          'selected_schedule_spec': normalized, 'selected_reward': reward}, sr)
    if best is None:
        status = 'UNKNOWN' if unresolved_rewards else 'INFEASIBLE'
        return {}, ScheduleResult(status, False, None, [], 'no proven feasible continuation')
    key, normalized, sr = best
    if any(reward >= key[0] for reward in unresolved_rewards):
        sr = replace(sr, status='FEASIBLE', optimal=False, error='some competing subsets remain unresolved')
    return normalized, sr
