#!/usr/bin/env python3
"""Replay archived online runs against true events; no LLM calls.

--solve-oracle optionally computes true-prefix continuations locally with CP-SAT.
Reported success remains distinct from feasibility and objective optimality.
"""
import argparse
from collections import Counter
import copy
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.audit_planner import load_json_stream
from src.envs.robo_async.engine import parse_optic_plan
from src.evaluation.online_truth import replay_true_episode
from src.experiments.robo_async.run_online_planner import _apply_event,_continuation_oracle

MODELS=['gemini-3-flash','openai_gpt-5-mini','deepseek_deepseek-v4-flash','qwen3.6-35b-a3b']
METHODS=['planner','formalizer','cpsat_formalizer','state_aware_cpsat_repair']


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--solve-oracle',action='store_true')
    args=parser.parse_args()
    episodes={}
    sources={}
    for path in sorted((ROOT/'data/robo_async_online/episodes').glob('*.json')):
        e=json.loads(path.read_text());episodes[e['id']]=e
        sources[str(path.relative_to(ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest()
    records=[];summary={};oracle_cache={}
    for method in METHODS:
        for model in MODELS:
            root='results/robo_async_online-matched-budget' if method=='planner' and model==MODELS[2] else 'results/robo_async_online'
            path=ROOT/root/method/model/'explicit/full_results.jsonl'
            rows=load_json_stream(path)
            assert len(rows)==len({r['id'] for r in rows})==140
            sources[str(path.relative_to(ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest()
            counts=Counter();errors=Counter()
            for r in rows:
                e=episodes[r['id']]
                counts['n']+=1
                truth=copy.deepcopy(e['initial_task']);belief=copy.deepcopy(truth)
                mismatches=[];missing_delta=[]
                if method=='state_aware_cpsat_repair':
                    for i,event in enumerate(e['events']):
                        stages=r.get('stage_records',[])
                        if i>=len(stages) or not isinstance(stages[i].get('delta'),dict):
                            missing_delta.append(i)
                            continue
                        truth=_apply_event(truth,event)
                        belief=_apply_event(belief,{'delta':stages[i]['delta']})
                        counts['checked_delta_events']+=1
                        if truth!=belief:
                            mismatches.append(i)
                    counts['episodes_with_mismatched_delta']+=bool(mismatches)
                    counts['episodes_with_unreached_or_missing_delta']+=bool(missing_delta)
                steps=parse_optic_plan(r.get('final_plan') or '')
                replay=replay_true_episode(e,steps)
                oracle={}; optimal=None;reward_optimal=None
                protocol_complete = (r.get('error_type') not in {'llm_error','spec_error','solver_error','parse_error'}
                                     and len(r.get('stage_records', [])) == len(e.get('events', [])) + 1)
                if args.solve_oracle and protocol_complete and replay['feasible'] and replay['continuation_snapshot'] is not None:
                    key=json.dumps([replay['continuation_snapshot'],[str(s) for s in replay['ongoing']],replay['now']],sort_keys=True)
                    if key not in oracle_cache:
                        oracle_cache[key]=_continuation_oracle(replay['continuation_snapshot'],replay['ongoing'],replay['now'],solver_timeout=30)
                    oracle=oracle_cache[key]
                    status=oracle.get('continuation_oracle_status')
                    if status in {'OPTIMAL','ALREADY_COMPLETE'}:
                        value=oracle.get('continuation_oracle_makespan')
                        if value is not None:
                            optimal=abs(replay['makespan']-float(value))<0.5
                        reward=oracle.get('continuation_oracle_reward')
                        if reward is not None and replay['selected_reward'] is not None:
                            reward_optimal=replay['selected_reward']==reward
                counts['reported_success']+=bool(r.get('success'))
                counts['true_feasible']+=replay['feasible']
                counts['reported_success_but_true_infeasible']+=bool(r.get('success')) and not replay['feasible']
                counts['reported_failure_but_true_feasible']+=not bool(r.get('success')) and replay['feasible']
                if optimal is not None:
                    counts['objective_checked']+=1
                    counts['makespan_optimal']+=optimal
                if reward_optimal is not None:
                    counts['reward_checked']+=1
                    counts['reward_optimal']+=reward_optimal
                is_optimization = bool(e['initial_task'].get('candidate_goals')) or any(ev.get('delta', {}).get('add_candidate_goals') for ev in e.get('events', []))
                trajectory_success = (False if not replay['feasible'] else reward_optimal if is_optimization else True)
                # A stopped pipeline has not handled all online events, even
                # when its surviving prefix happens to earn feasible reward.
                corrected_success = trajectory_success if protocol_complete else False
                counts['verified_success'] += corrected_success is True
                counts['unscorable_success'] += corrected_success is None
                if not replay['feasible']:
                    errors[replay['error']]+=1
                records.append({'method':method,'model':model,'id':r['id'],'difficulty':e['difficulty'],
                                'reported_success':bool(r.get('success')),'true_feasible':replay['feasible'],
                                'error':replay['error'],'makespan':replay['makespan'],
                                'delta_mismatch_events':mismatches,'missing_delta_events':missing_delta,
                                'oracle':oracle,'makespan_optimal':optimal,'reward_optimal':reward_optimal,
                                'corrected_success':corrected_success,'protocol_complete':protocol_complete,
                                'trajectory_success':trajectory_success})
            summary[f'{method}/{model}']={**counts,'errors':dict(errors)}
            print(method,model,dict(counts),flush=True)
    output=ROOT/'docs/online_truth_audit_2026-09-19.json'
    output.write_text(json.dumps({'solver_calls':len(oracle_cache),'llm_calls':0,'summary':summary,'records':records,'sources':sources,
                                 'metric_version':'online-truth-v3',
                                 'code_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__).resolve(),ROOT/'src/evaluation/online_truth.py',ROOT/'src/envs/robo_async/engine.py',ROOT/'src/experiments/robo_async/run_online_planner.py',ROOT/'src/method/online_schedule.py',ROOT/'src/method/cpsat_scheduler.py']},
                                 'limitations':['Success means true feasibility and, for optimization tasks, proven prefix-conditioned reward optimality; makespan optimality is a separate diagnostic.',
                                                'Replay audits the recorded trajectory, not behavior under changed model inputs.']},indent=2)+'\n')
    print('Wrote',output,flush=True)


if __name__=='__main__':
    main()
