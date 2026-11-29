#!/usr/bin/env python3
"""Attribute archived Gold-IR failures and run a separate local POPF control.

No LLM or remote solver calls. Original records are never edited. The four
historical model-labelled runs share 250 identical compiled problems.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from functools import reduce
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.audit_planner import gold_by_question, load_json_stream
from src.evaluation.pddl_structure import project_pddl
from src.evaluation.task_graph import evaluate_schedule, gold_graph, map_solver_plan
from src.experiments.run_common_ir_control import _gold_ir, _ir_to_pddl
from src.method.pddl_solver import _parse_plan

ARTIFACT = ROOT / 'docs/gold_ir_backend_control_2026-09-19'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def schedule_verdict(plan, example, gold_seconds, n):
    try:
        mapped = map_solver_plan(plan, [f'step{i}' for i in range(1, n+1)])
        return evaluate_schedule(mapped, example['graph'], gold_seconds)
    except (ValueError, TypeError, KeyError) as exc:
        return {'success': False, 'error': str(exc)}


def add_metric(problem):
    assert ':metric' not in problem
    end = problem.rfind(')')
    return problem[:end] + '  (:metric minimize (total-time))\n' + problem[end:]


def normalized_domain(domain, durations):
    """Choose the unit from the IR alone; no gold schedule or objective input."""
    quantum = reduce(math.gcd, durations)
    unit = quantum
    # Bound even a sequential plan well below the legacy signed-ms limit.
    while sum(durations) / unit > 1_000_000:
        unit *= 10
    def replace(m):
        return f':duration (= ?duration {int(m.group(1))/unit:.9f})'
    out, count = re.subn(r':duration\s+\(=\s+\?duration\s+(\d+)\)', replace, domain)
    assert count == len(durations)
    return out, unit, quantum


def quantize_plan(plan, unit, quantum):
    """Remove printing epsilon on the duration lattice, using only input IR.

    When durations are multiples of quantum, flooring all starts to that grid
    preserves precedence: floor(s_b/q) >= floor(s_a/q)+d_a/q. The common gold
    validator still checks the resulting schedule; no gold repairs are made.
    """
    return [(math.floor(s * unit / quantum + 1e-7) * quantum, a, d * unit)
            for s, a, d in plan]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--popf', type=Path)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--timeout', type=float, default=10)
    args = parser.parse_args()
    ARTIFACT.mkdir(parents=True, exist_ok=True)
    sources = {}
    records = []
    unique = {}
    classifications = Counter()
    gold = {n: gold_by_question(n) for n in [10, 30, 50, 70, 100]}
    for n in gold:
        p = ROOT / f'data/async_planning/nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash.json'
        sources[str(p.relative_to(ROOT))] = digest(p.read_bytes())
    paths = sorted((ROOT/'results/gen-data/common_ir_control').glob('*/nodes*_n50*/gold/pddl/full_results.jsonl'))
    assert len(paths) == 20
    for path in paths:
        n = int(path.parts[-4].split('_')[0][5:])
        rows = load_json_stream(path)
        assert len(rows) == 50
        sources[str(path.relative_to(ROOT))] = digest(path.read_bytes())
        for r in rows:
            example = gold[n][r['question']]
            ir = _gold_ir(example, n)
            assert asdict(ir) == r['ir'], (path, r['id'], 'IR mismatch')
            assert _ir_to_pddl(ir, include_makespan_metric=False) == (r['domain_pddl'], r['problem_pddl'])
            projected = project_pddl(r, n)
            gd, ge = gold_graph(example['graph'])
            assert projected['durations'] == gd and projected['edges'] == ge
            assert projected['goal_steps'] == set(gd)
            identity = f"n{n:03d}-q{digest(r['question'].encode())[:16]}"
            entry = {'identity': identity, 'n': n, 'example': example, 'record': r}
            if identity in unique:
                prev = unique[identity]['record']
                assert (prev['domain_pddl'], prev['problem_pddl']) == (r['domain_pddl'], r['problem_pddl'])
            else:
                unique[identity] = entry
            plan = r.get('plan') or []
            verdict = schedule_verdict(plan, example, r['gold_seconds'], n)
            if not plan:
                error = r.get('error') or ''
                if 'container creation failed' in error:
                    category = 'service_container_failure'
                elif error == 'Empty solver output':
                    category = 'empty_output_unresolved'
                else:
                    category = 'other_no_plan'
            elif len(plan) != n:
                category = 'saved_action_coverage_failure'
            elif not verdict['success']:
                category = 'saved_schedule_timing_failure'
            else:
                category = 'success'
            classifications[category] += 1
            found = {int(a[4:]) for s,a,d in plan}
            missing = set(gd) - found
            records.append({
                'identity': identity, 'n': n, 'model_label': path.parts[-5],
                'source': str(path.relative_to(ROOT)), 'record_id': r['id'],
                'category': category, 'verdict': verdict, 'solver_error': r.get('error'),
                'saved_plan_length': len(plan), 'missing_actions': sorted(missing),
                'missing_action_durations': {str(i): gd[i] for i in sorted(missing)},
                'starts_at_647': sum(s == 647 for s,a,d in plan),
                'raw_output_available': bool(r.get('raw_solver_output')),
                'ir_and_compilation_match_gold': True,
            })
    assert len(records) == 1000 and len(unique) == 250
    assert classifications['success'] == 718
    print('Archived outcomes:', dict(classifications), flush=True)
    result = {
        'metric_version': 'gold-ir-backend-audit-v1', 'llm_calls': 0, 'remote_solver_calls': 0,
        'n_archived_runs': 1000, 'n_unique_problems': 250,
        'archived_categories': dict(classifications), 'archived_records': records,
        'sources': sources,
        'limitations': [
            'The archive retains parsed plans and errors, not complete raw solver output or the remote solver binary version.',
            'Empty output cannot distinguish timeout, search, transport and service failures retrospectively.',
            'Local POPF is a different deployment and planner from the historical remote OPTIC service.',
            'The time-unit/grid control exploits fixed-duration precedence-only structure and is not a general PDDL backend.',
        ],
    }
    if args.popf:
        spec = importlib.util.spec_from_file_location('gold_audit_legacy', ARTIFACT/'legacy_pddl_solver.py')
        legacy = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = legacy
        spec.loader.exec_module(legacy)
        variants = ['original_seconds', 'seconds_explicit_metric', 'normalized_explicit_metric']

        def run(entry, variant):
            identity, n, r, example = entry['identity'], entry['n'], entry['record'], entry['example']
            work = ARTIFACT / identity / variant
            work.mkdir(parents=True, exist_ok=True)
            domain, problem = r['domain_pddl'], r['problem_pddl']
            durations = [a['duration'] for a in r['ir']['actions']]
            unit, quantum = 1, reduce(math.gcd, durations)
            if variant != 'original_seconds':
                problem = add_metric(problem)
            if variant == 'normalized_explicit_metric':
                domain, unit, quantum = normalized_domain(domain, durations)
            (work/'domain.pddl').write_text(domain)
            (work/'problem.pddl').write_text(problem)
            t = time.monotonic()
            try:
                proc = subprocess.run([str(args.popf.resolve()), str(work/'domain.pddl'), str(work/'problem.pddl')],
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=args.timeout)
                output = proc.stdout.decode(errors='replace'); code = proc.returncode; timed_out = False
            except subprocess.TimeoutExpired as exc:
                output = (exc.stdout or b'').decode(errors='replace'); code = None; timed_out = True
            elapsed = time.monotonic() - t
            (work/'raw_output.txt').write_text(output)
            parsed, old = _parse_plan(output), legacy._parse_plan(output)
            plan = parsed.plan if parsed and not parsed.error else []
            seconds = [(s*unit,a,d*unit) for s,a,d in plan]
            snapped = quantize_plan(plan, unit, quantum) if variant == 'normalized_explicit_metric' else seconds
            verdict = schedule_verdict(seconds, example, r['gold_seconds'], n)
            post_verdict = schedule_verdict(snapped, example, r['gold_seconds'], n)
            old_plan = old.plan if old else []
            rec = {
                'identity': identity, 'n': n, 'variant': variant, 'exit_code': code,
                'timed_out': timed_out, 'elapsed_seconds': elapsed,
                'seconds_per_unit': unit, 'duration_quantum_seconds': quantum,
                'strict_parser_error': parsed.error if parsed else 'no plan',
                'reported_metric_in_solver_units': parsed.reported_metric if parsed else None,
                'old_parser_plan_length': len(old_plan),
                'old_parser_verdict': schedule_verdict([(s*unit,a,d*unit) for s,a,d in old_plan], example, r['gold_seconds'], n),
                'verdict': verdict, 'grid_canonicalized_verdict': post_verdict,
                'plan_seconds': seconds, 'grid_canonicalized_plan_seconds': snapped,
                'overflow_marker': '-2147483.00-647' in output,
                'artifact_dir': str(work.relative_to(ROOT)),
                'input_sha256': digest((domain+'\0'+problem).encode()), 'output_sha256': digest(output.encode()),
            }
            (work/'result.json').write_text(json.dumps(rec, indent=2)+'\n')
            return rec

        controls = []
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(run, entry, variant) for entry in unique.values() for variant in variants]
            for future in as_completed(futures):
                controls.append(future.result())
                if len(controls) % 50 == 0:
                    print('Local controls completed:',len(controls),'/',len(futures),flush=True)
        controls.sort(key=lambda r:(r['identity'], r['variant']))
        summary = {}
        for variant in variants:
            subset = [r for r in controls if r['variant']==variant]
            summary[variant] = {
                'n':len(subset), 'strict_success':sum(r['verdict']['success'] for r in subset),
                'legacy_parser_success':sum(r['old_parser_verdict']['success'] for r in subset),
                'grid_canonicalized_success':sum(r['grid_canonicalized_verdict']['success'] for r in subset),
                'overflow_marker':sum(r['overflow_marker'] for r in subset),
                'timed_out':sum(r['timed_out'] for r in subset),
                'parser_errors':dict(Counter(r['strict_parser_error'] for r in subset if r['strict_parser_error'])),
            }
        result.update(local_solver_calls=len(controls), local_controls=controls, local_summary=summary,
                      planner_binary_sha256=digest(args.popf.read_bytes()),
                      planner_source=json.loads((ARTIFACT/'popf_source.json').read_text()),
                      timeout_seconds=args.timeout)
        print('Local outcomes:', json.dumps(summary,indent=2), flush=True)
    code_paths = ['scripts/audit_gold_ir_backend.py', 'src/method/pddl_solver.py',
                  'src/experiments/run_common_ir_control.py', 'src/evaluation/pddl_structure.py',
                  'src/evaluation/task_graph.py', 'docs/gold_ir_backend_control_2026-09-19/legacy_pddl_solver.py']
    result['code_sha256'] = {p:digest((ROOT/p).read_bytes()) for p in code_paths}
    out = ROOT / 'docs/gold_ir_backend_audit_2026-09-19.json'
    out.write_text(json.dumps(result,indent=2)+'\n')
    print('Wrote',out,flush=True)


if __name__ == '__main__':
    main()
