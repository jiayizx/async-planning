"""Replay a saved plan against exogenous events, independently of model deltas."""
from __future__ import annotations

import copy
import math

from src.envs.robo_async.engine import (
    ACTION_STATION, RESULT, TERMINAL, PreconditionError,
    apply_end, apply_start, check_start, check_temporal_constraints,
)
from src.experiments.robo_async.run_online_planner import (
    _initial_world, _apply_event, _aggregate_goal, _snapshot_for_replan,
    _evaluate_deliveries, _evaluate_optimization,
)


def replay_true_episode(episode, steps, *, until=None):
    """End events precede exogenous updates, which precede starts at equal time.

    Reports feasibility and a true-state continuation snapshot separately from
    optimality. The caller may solve that snapshot locally or report unknown.
    No gold delta is supplied to a model and no model-predicted task is trusted.
    """
    result = {"feasible":False, "error":None, "makespan":None, "selected_reward":None,
              "continuation_snapshot":None, "ongoing":[], "now":0.0}
    task = copy.deepcopy(episode["initial_task"])
    state = _initial_world(task)
    queue=[]; required_finishes={}; stacked=[]
    try:
        for i,step in enumerate(steps):
            if not math.isfinite(step.t_start) or not math.isfinite(step.duration) or step.t_start < 0 or step.duration <= 0:
                raise ValueError("invalid action time or duration")
            queue.extend([(step.t_start,2,i),(step.t_end,0,i)])
        events=episode.get("events",[])
        if [float(e['trigger_time']) for e in events] != sorted(float(e['trigger_time']) for e in events):
            raise ValueError("unordered benchmark events")
        for i,event in enumerate(events):
            t=float(event['trigger_time'])
            if not math.isfinite(t) or t < 0:
                raise ValueError("invalid event time")
            queue.append((t,1,i))
        started=set();completed=set()
        for time,kind,i in sorted(queue):
            if until is not None and (time > until + 1e-9 or (kind == 2 and time >= until - 1e-9)):
                continue
            if kind==1:
                event=events[i]
                task=_apply_event(task,event)
                for item,info in event.get('delta',{}).get('add_items',{}).items():
                    if item in state.item_state:
                        raise ValueError("event attempts to reinitialize existing item")
                    state.item_state[item]=info['state']
                state.required_states=_aggregate_goal(task.get('deliveries',[])).get('required_states',{})
                result['continuation_snapshot']=_snapshot_for_replan(task,state,time,[steps[j] for j in sorted(completed)])
                result['continuation_snapshot']['difficulty']=episode.get('difficulty')
                result['ongoing']=[steps[j] for j in sorted(started-completed)]
                result['now']=time
            elif kind==2:
                step=steps[i]
                allowed=set(RESULT)|{'stack'}
                if step.action not in allowed:
                    raise ValueError("unknown action")
                expected=task.get('action_durations',{}).get(step.action)
                if expected is None or abs(step.duration-float(expected))>1e-6:
                    raise ValueError("duration mismatch")
                fry={k for k,v in task['items'].items() if v.get('fry_requires_cut',False)}
                grill={k for k,v in task['items'].items() if v.get('grill_requires_marinated',False)}
                check_start(step.action,step.args,state,fry,grill)
                relevant = [c for c in task.get('temporal_constraints', [])
                            if c.get('after', {}).get('action') == step.action
                            and c.get('after', {}).get('item') == step.args[-1]]
                ok, error = check_temporal_constraints([steps[j] for j in sorted(started)] + [step], relevant)
                if not ok:
                    raise ValueError(error)
                apply_start(step.action,step.args,state)
                started.add(i)
            else:
                step=steps[i]
                if i not in started:
                    raise ValueError("action end without start")
                apply_end(step.action,step.args,state)
                completed.add(i)
                item=step.args[-1] if step.args else None
                if item and step.action!='stack' and state.item_state.get(item) in TERMINAL:
                    required_finishes.setdefault((item,state.item_state[item]),time)
                if item and step.action=='stack':
                    stacked.append((item,time))
        if until is not None:
            result.update(feasible=True, state=state, current_task=task,
                          started_steps=[steps[j] for j in sorted(started)],
                          completed_steps=[steps[j] for j in sorted(completed)],
                          ongoing=[steps[j] for j in sorted(started-completed)])
            return result
        makespan=max((step.t_end for step in steps),default=0.0)
        result['makespan']=makespan
        ok,error,_=_evaluate_deliveries(state,task.get('deliveries',[]),required_finishes,stacked)
        if not ok:
            raise ValueError(error)
        ok,error=check_temporal_constraints(steps,task.get('temporal_constraints',[]))
        if not ok:
            raise ValueError(error)
        if task.get('deadline') is not None and makespan > float(task['deadline'])+1e-6:
            raise ValueError("global deadline exceeded")
        if task.get('candidate_goals'):
            ok,error,reward=_evaluate_optimization(state,task,makespan)
            if not ok:
                raise ValueError(error)
            result['selected_reward']=reward
        result['feasible']=True
    except (ValueError,TypeError,KeyError,PreconditionError,IndexError) as exc:
        result['error']=str(exc)
    return result
