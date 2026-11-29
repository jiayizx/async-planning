#!/usr/bin/env python3
"""Replay frozen Gold/NL IR with paired local OPTIC binaries, without API calls.

The only PDDL change from the archive is an explicit makespan objective.
No time scaling, gold repair, duration rounding, or grid retiming is performed.
Gold tasks are deduplicated; missing NL IR remains in the 1,000-record denominator.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.audit_planner import DATA_TEMPLATE, gold_by_question, load_json_stream
from src.evaluation.task_graph import (earliest_schedule, evaluate_schedule, gold_graph,
                                       map_solver_plan, parse_graph, graph_scores)
from src.experiments.run_common_ir_control import (AsyncTaskIR, IRAction, IRDependency,
                                                  _gold_ir, _ir_to_pddl)
from src.method.local_pddl_solver import solve_local


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verdict(plan, graph, objective, n):
    return evaluate_schedule(map_solver_plan(plan, [f'step{i}' for i in range(1, n + 1)]),
                             graph, objective)


def read_inputs():
    sources, entries, archived = {}, {}, []
    for source in ['gold', 'nl']:
        paths = sorted((ROOT / 'results/gen-data/common_ir_control').glob(
            f'*/nodes*_n50*/{source}/pddl/full_results.jsonl'))
        assert len(paths) == 20
        for path in paths:
            n = int(path.parts[-4].split('_')[0][5:])
            model = path.parts[-5]
            cp_path = path.parent.parent / 'cpsat/full_results.jsonl'
            data_path = ROOT / DATA_TEMPLATE.format(n=n)
            for p in [path, cp_path, data_path]:
                sources[str(p.relative_to(ROOT))] = sha(p.read_bytes())
            rows, cp_rows = load_json_stream(path), load_json_stream(cp_path)
            assert len(rows) == len(cp_rows) == 50
            for row, cp in zip(rows, cp_rows):
                ex = gold_by_question(n)[row['question']]
                assert row['question'] == cp['question'] and row['ir'] == cp['ir']
                durations, edges = gold_graph(ex['graph'])
                gold_seconds = max(s + d for s, _, d in earliest_schedule(durations, edges))
                assert gold_seconds == row['gold_seconds'] == cp['gold_seconds']
                task_id = f'n{n:03d}-q{sha(row["question"].encode())[:16]}'
                key = f'{source}/{"unique" if source == "gold" else model}/{task_id}'
                old_pddl = verdict(row.get('plan') or [], ex['graph'], gold_seconds, n)
                # CP-SAT archive stores its schedule as dictionaries.
                cp_plan = cp.get('plan') or []
                if cp_plan and isinstance(cp_plan[0], dict):
                    cp_plan = [(x['start'], x['id'], x['duration']) for x in cp_plan]
                old_cp = verdict(cp_plan, ex['graph'], gold_seconds, n)
                archived.append({'source': source, 'model': model, 'task_id': task_id,
                                 'pddl_verdict': old_pddl, 'cpsat_verdict': old_cp})
                if key in entries:
                    assert entries[key]['raw_ir'] == row['ir']
                    continue
                entry = {
                    'key': key, 'source': source, 'model': None if source == 'gold' else model,
                    'task_id': task_id, 'n': n, 'gold_graph': ex['graph'],
                    'gold_seconds': gold_seconds, 'raw_ir': row['ir'],
                    'original_ir_error': row.get('error') if row['ir'] is None else None,
                    'archive_path': str(path.relative_to(ROOT)), 'archive_record_id': row['id'],
                    'archived_pddl_verdict': old_pddl, 'archived_cpsat_verdict': old_cp,
                }
                if row['ir'] is not None:
                    raw = row['ir']
                    ir = AsyncTaskIR(actions=[IRAction(**a) for a in raw['actions']],
                                     precedence=[IRDependency(**e) for e in raw['precedence']],
                                     goals=raw['goals'], objective=raw['objective'])
                    assert asdict(ir) == raw
                    assert _ir_to_pddl(ir, include_makespan_metric=False) == (row['domain_pddl'], row['problem_pddl'])
                    if source == 'gold':
                        assert asdict(_gold_ir(ex, n)) == raw
                    entry['domain'], entry['problem'] = _ir_to_pddl(ir)
                    # Input-IR checks are diagnostic only; they never alter solver inputs.
                    spec = {'actions': raw['actions'], 'dependencies': raw['precedence']}
                    try:
                        pd, pe = parse_graph(spec)
                        entry['ir_graph'] = {'durations': [pd[i] for i in range(1, n+1)],
                                             'edges': [[a-1,b-1] for a,b in pe]}
                        entry['ir_optimum'] = max(s+d for s,_,d in earliest_schedule(pd,pe))
                        entry['graph_scores'] = graph_scores(pd,pe,ex['graph'])
                    except ValueError as exc:
                        entry['ir_graph_error'] = str(exc)
                entries[key] = entry
    assert len(entries) == 1250
    assert sum(e['raw_ir'] is not None for e in entries.values()) == 1204
    return sorted(entries.values(), key=lambda e:e['key']), sources, archived


def summarize(records):
    groups = {}
    for source in ['gold', 'nl']:
        rows = [r for r in records if r['source'] == source]
        groups[source] = {
            'n': len(rows), 'success': sum(r['verdict']['success'] for r in rows),
            'failure_categories': dict(Counter(r['failure_category'] for r in rows if not r['verdict']['success'])),
            'solver_statuses': dict(Counter(r['solver']['status'] if r['solver'] else 'missing_ir' for r in rows)),
            'by_size': {str(n): {'n': sum(r['n']==n for r in rows),
                                  'success': sum(r['n']==n and r['verdict']['success'] for r in rows)} for n in [10,30,50,70,100]},
            'by_model': {m: {'n':sum(r['model']==m for r in rows),
                             'success':sum(r['model']==m and r['verdict']['success'] for r in rows)}
                         for m in sorted({r['model'] for r in rows if r['model']})},
        }
    return groups


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--unpatched', type=Path, required=True)
    parser.add_argument('--patched', type=Path, required=True)
    parser.add_argument('--out', type=Path, default=ROOT/'docs/optic_ir_replay_2026-09-19')
    parser.add_argument('--timeout', type=float, default=10)
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    binaries = {'unpatched':args.unpatched.resolve(), 'patched':args.patched.resolve()}
    hashes = {k:sha(p.read_bytes()) for k,p in binaries.items()}
    entries, sources, archived = read_inputs()
    args.out.mkdir(parents=True, exist_ok=True)

    def run(entry, variant):
        work = args.out / variant / entry['key']
        work.mkdir(parents=True, exist_ok=True)
        metadata = {k:entry[k] for k in ['key','source','model','task_id','n','archive_path','archive_record_id',
                                        'original_ir_error','archived_pddl_verdict','archived_cpsat_verdict']}
        metadata.update(variant=variant, binary_sha256=hashes[variant],
                        frozen_ir_sha256=sha(json.dumps(entry['raw_ir'],sort_keys=True).encode()),
                        graph_scores=entry.get('graph_scores'), ir_graph_error=entry.get('ir_graph_error'))
        (work/'input_ir.json').write_text(json.dumps(entry['raw_ir'],indent=2)+'\n')
        result_path = work/'result.json'
        if result_path.exists():
            cached = json.loads(result_path.read_text())
            assert all(cached[k] == v for k,v in metadata.items()), result_path
            if cached['solver']:
                assert cached['solver']['timeout_seconds'] == args.timeout
                for label in ['stdout','stderr']:
                    assert sha((work/f'{label}.txt').read_bytes()) == cached['solver'][f'{label}_sha256']
            return cached
        solver, input_verdict = None, None
        if entry['raw_ir'] is None:
            v = evaluate_schedule([],entry['gold_graph'],entry['gold_seconds'])
            category = 'missing_ir'
        else:
            solver = solve_local(binaries[variant],entry['domain'],entry['problem'],work,timeout=args.timeout)
            scored_plan = solver['plan'] if solver['status'] == 'plan_returned' else []
            v = verdict(scored_plan,entry['gold_graph'],entry['gold_seconds'],entry['n'])
            if entry.get('ir_graph'):
                input_verdict = verdict(scored_plan,entry['ir_graph'],entry['ir_optimum'],entry['n'])
            if v['success']:
                category = None
            elif solver['status'] != 'plan_returned':
                category = 'cyclic_input_ir' if entry.get('ir_graph_error') == 'cyclic graph' else solver['status']
            elif input_verdict and input_verdict['success']:
                category = 'input_ir_error/' + v['error']
            else:
                category = 'backend_schedule/' + v['error']
        result = {**metadata, 'solver':solver, 'verdict':v, 'input_ir_verdict':input_verdict,
                  'failure_category':category,'artifact_dir':str(work.relative_to(ROOT))}
        result_path.write_text(json.dumps(result,indent=2)+'\n')
        return result

    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run,e,v) for e in entries for v in binaries]
        for future in as_completed(futures):
            results.append(future.result())
            if len(results) % 100 == 0:
                print(f'Completed {len(results)}/{len(futures)} record conditions',flush=True)
    results.sort(key=lambda r:(r['variant'],r['key']))
    summary = {v:summarize([r for r in results if r['variant']==v]) for v in binaries}
    out = {'version':'optic-frozen-ir-replay-v1','model_api_calls':0,'remote_solver_calls':0,
           'local_solver_calls':2408,'timeout_seconds':args.timeout,'workers':args.workers,
           'protocol':{'time_units':'original seconds','explicit_makespan_metric':True,
                       'postprocessing':'none','max_solver_retries':0,'timeout_policy':'failure; preserve partial stdout'},
           'binary_sha256':hashes,'sources':sources,'summary':summary,
           'archived_results':archived,'results':results,
           'code_sha256':{p:sha((ROOT/p).read_bytes()) for p in [
               'scripts/replay_common_ir_local.py','src/method/local_pddl_solver.py',
               'src/method/pddl_solver.py','src/experiments/run_common_ir_control.py',
               'src/evaluation/task_graph.py']}}
    (args.out/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(summary,indent=2),flush=True)


if __name__ == '__main__':
    main()
