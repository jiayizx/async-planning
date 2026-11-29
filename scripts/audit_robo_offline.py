#!/usr/bin/env python3
"""Re-evaluate the paper's saved 1,680 offline plans; no model or solver calls."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_planner import load_json_stream
from scripts.recompute_review_statistics import METHODS, MODELS, summarize
from src.envs.robo_async.engine import (
    EVALUATION_VERSION, Task, check_plan_timing, evaluate_from_text, parse_optic_plan,
)
from src.envs.robo_async.nl_generator import task_to_nl


def main():
    sources = {}

    def read(path):
        path = ROOT / path
        sources[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
        return path

    # These v2 files reproduce the NL saved in the paper's historical result
    # directories named robo_async_challenge; the older 60-task files do not.
    task_paths = sorted((ROOT / 'data/robo_async_challenge_v2/tasks').glob('*.json'))
    tasks = {}
    for path in task_paths:
        td = json.loads(read(path).read_text())
        tasks[td['id']] = td
    assert len(tasks) == 140
    models = list(MODELS.values())
    models[0] = 'openrouter_gemini-3-flash'
    records = []
    for mi, model in enumerate(models):
        for method, directory in zip(METHODS, ['planner', 'formalizer', 'cpsat_formalizer']):
            rerun = directory == 'planner' and mi in [1, 2]
            root = 'results/robo_async_challenge' + ('-matched-budget' if rerun else '')
            path = read(f'{root}/{directory}/{model}/explicit/full_results.jsonl')
            rows = load_json_stream(path)
            assert len(rows) == 140 and {r['id'] for r in rows} == set(tasks), path
            for r in rows:
                td = tasks[r['id']]
                assert r['nl'] == task_to_nl(td, implicit=False), (path, r['id'], 'NL differs')
                assert r['optimal_makespan'] == td['optimal_makespan']
                task = Task.from_dict(td)
                text = r.get('llm_plan' if directory == 'planner' else 'solver_plan') or ''
                steps = parse_optic_plan(text)
                timing_ok, timing_error = check_plan_timing(steps, task)
                result = evaluate_from_text(text, task)
                protocol = bool(steps) and r.get('error_type') not in {
                    'parse_error', 'llm_error', 'spec_error', 'solver_error', 'pddl_error'}
                success = bool(protocol and result.success)
                records.append({
                    'id': r['id'], 'split': re.split(r'_\d+_', r['id'], maxsplit=1)[0],
                    'model': model, 'method': method, 'source': str(path.relative_to(ROOT)),
                    'reported_success': bool(r['success']),
                    'reported_success_after_duration_check': bool(r['success'] and timing_ok),
                    'protocol_complete': protocol, 'corrected_success': success,
                    'timing_valid': timing_ok, 'timing_error': timing_error,
                    'error': result.error if protocol else r.get('error') or 'no final plan',
                    'makespan': result.makespan if timing_ok and steps else None,
                    'selected_reward': result.selected_reward,
                    'inventory_usage': result.inventory_usage,
                    'optimal_reward': task.optimal_reward,
                    'makespan_ratio': result.makespan_ratio if success else None,
                })
    lookup = {(r['id'], r['model'], r['method']): r for r in records}
    assert len(lookup) == 1680
    strata = {}
    for split in sorted({r['split'] for r in records}):
        ids = sorted({r['id'] for r in records if r['split'] == split})
        assert len(ids) == 20
        strata[split] = np.array([[[lookup[i, m, method]['corrected_success']
                                   for method in METHODS] for m in models] for i in ids], dtype=float)
    changes = {}
    for method in METHODS:
        subset = [r for r in records if r['method'] == method]
        changes[method] = {
            'n': len(subset),
            'reported_success': sum(r['reported_success'] for r in subset),
            'duration_only_success': sum(r['reported_success_after_duration_check'] for r in subset),
            'corrected_success': sum(r['corrected_success'] for r in subset),
            'success_to_failure': sum(r['reported_success'] and not r['corrected_success'] for r in subset),
            'failure_to_success': sum(not r['reported_success'] and r['corrected_success'] for r in subset),
            'new_failure_errors': dict(Counter(r['error'] for r in subset
                                               if r['reported_success'] and not r['corrected_success'])),
        }
    witnesses = []
    for td in tasks.values():
        result = evaluate_from_text(td['witness_plan'], Task.from_dict(td))
        witnesses.append({'id': td['id'], 'feasible': result.success, 'error': result.error,
                          'recorded_solver_status': td.get('groundtruth_solver_status'),
                          'makespan_matches': abs(result.makespan - td['optimal_makespan']) < 1e-6,
                          'reward': result.selected_reward})
    assert all(w['feasible'] and w['makespan_matches'] for w in witnesses), [w for w in witnesses if not w['feasible'] or not w['makespan_matches']]
    code = ['scripts/audit_robo_offline.py', 'scripts/recompute_review_statistics.py',
            'scripts/audit_planner.py', 'src/envs/robo_async/engine.py', 'src/envs/robo_async/nl_generator.py']
    out = {
        'metric_version': EVALUATION_VERSION, 'llm_calls': 0, 'solver_calls': 0,
        'models': models, 'methods': METHODS, 'changes': changes,
        'statistics': summarize(strata, METHODS), 'records': records,
        'gold_witness_checks': witnesses, 'sources': sources,
        'code_sha256': {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in code},
        'notes': [
            'Same retained outputs and task set as the manuscript; all 1,680 saved NL prompts match task_to_nl exactly.',
            'Optimization accepts any inventory-feasible goal set attaining recorded gold reward; witness-set equality is not required.',
            'Candidate costs apply to completed rewards as stated in the task; no new resource-consumption semantics are inferred.',
            'Gold witnesses are revalidated; optimality metadata is retained, not newly proved by solver runs.',
            'Makespan ratios are efficiency diagnostics, not universal success requirements.',
        ],
    }
    output = ROOT / 'docs/robo_offline_audit_2026-09-19.json'
    output.write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(changes, indent=2))
    print('Witnesses validated:', len(witnesses))
    print('Wrote', output)


if __name__ == '__main__':
    main()
