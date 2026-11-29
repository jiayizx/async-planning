#!/usr/bin/env python3
"""Replay the retained PDDL inventory verbatim with local OPTIC; no model calls.

This is a fixed-input backend control, not a regenerated feedback trajectory.
Per-input durable results permit interruption/resumption without duplicate calls.
Benchmark scoring is deliberately separate from solver execution.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import resource
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.audit_planner import load_json_stream
from src.method.local_pddl_solver import solve_local


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    temporary.replace(path)


def load_entries(inventory):
    by_source = defaultdict(list)
    for item in inventory['records']:
        if item['has_pddl']:
            source, locator = item['key'].rsplit('#', 1)
            by_source[source].append((item, locator))
    entries = []
    # Check every inventory source, including records without PDDL.
    for source, fingerprint in inventory['sources'].items():
        path = ROOT / source
        assert sha(path.read_bytes()) == fingerprint, ('source changed', source)
        if source not in by_source:
            continue
        rows = load_json_stream(path)
        for item, locator in by_source[source]:
            index, _, stage = locator.partition('/stage')
            row = rows[int(index)]
            artifact = row['stage_records'][int(stage)] if stage else row
            domain, problem = artifact['domain_pddl'], artifact['problem_pddl']
            assert sha((domain + '\0' + problem).encode()) == item['pddl_sha256']
            entries.append({**item, 'source_sha256': fingerprint,
                            'domain': domain, 'problem': problem})
    assert len(entries) == inventory['total_saved_pddl_artifacts'] == 6586
    assert len({e['pddl_sha256'] for e in entries}) == len(entries)
    # Interleave groups so early progress checks cover every benchmark.
    groups = defaultdict(deque)
    for entry in entries:
        groups[entry['group']].append(entry)
    ordered = []
    while any(groups.values()):
        for queue in groups.values():
            if queue:
                ordered.append(queue.popleft())
    return ordered


def summarize(results):
    groups = {}
    for group in sorted({r['group'] for r in results}):
        selected = [r for r in results if r['group'] == group]
        groups[group] = {
            'completed': len(selected),
            'statuses': dict(Counter(r['solver']['status'] for r in selected)),
            'returncodes': dict(Counter(str(r['solver']['returncode']) for r in selected)),
            'overflow_markers': sum(r['solver']['overflow_marker'] for r in selected),
            'elapsed_solver_seconds': sum(r['solver']['elapsed_seconds'] for r in selected),
        }
    return groups


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--inventory', type=Path, default=ROOT/'docs/pddl_replay_inventory_2026-09-19.json')
    parser.add_argument('--binary', type=Path, default=ROOT/'docs/optic_ir_replay_2026-09-19/bin/optic-clp-patched')
    parser.add_argument('--out', type=Path, default=ROOT/'docs/optic_pddl_replay_2026-09-19')
    parser.add_argument('--timeout', type=float, default=10)
    parser.add_argument('--workers', type=int, default=6)
    args = parser.parse_args()
    assert args.timeout > 0 and args.workers > 0
    args.out = args.out.resolve()
    args.out.relative_to(ROOT)
    args.out.mkdir(parents=True, exist_ok=True)
    # Some invalid generated domains crash OPTIC; retain stderr/returncode,
    # without producing large core dumps in the shared workspace.
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    started = time.monotonic()
    inventory = json.loads(args.inventory.read_text())
    entries = load_entries(inventory)
    code_paths = [Path(__file__), ROOT/'src/method/local_pddl_solver.py', ROOT/'src/method/pddl_solver.py']
    configuration = {
        'version': 'optic-frozen-pddl-replay-v1',
        'inventory_sha256': sha(args.inventory.read_bytes()),
        'binary_sha256': sha(args.binary.read_bytes()),
        'code_sha256': {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in code_paths},
        'runtime_libraries_sha256': {p.name: sha(p.read_bytes()) for p in
                                    sorted((args.binary.parent.parent/'lib').glob('*')) if p.is_file()},
        'protocol': {'time_units': 'original seconds', 'pddl_modifications': 'none',
                     'plan_postprocessing': 'none', 'timeout_seconds': args.timeout,
                     'timeout_policy': 'failure; partial stdout retained for diagnostics',
                     'solver_retries': 0, 'fallback_solvers': [], 'workers': args.workers},
        'model_api_calls': 0, 'remote_solver_calls': 0, 'expected_solver_inputs': len(entries),
    }
    manifest_path = args.out/'manifest.json'
    if manifest_path.exists():
        assert json.loads(manifest_path.read_text()) == configuration, 'incompatible replay cache'
    else:
        write_json(manifest_path, configuration)
    configuration_sha = sha(manifest_path.read_bytes())
    print(f'Inputs verified: {len(entries)}; workers={args.workers}; timeout={args.timeout}s', flush=True)

    def run(entry):
        relative = Path(entry['group']) / sha(entry['key'].encode())[:24]
        work = args.out / relative
        work.mkdir(parents=True, exist_ok=True)
        result_path = work/'result.json'
        metadata = {k: entry[k] for k in ['group', 'key', 'record_id', 'pddl_sha256', 'source_sha256']}
        metadata.update(configuration_sha256=configuration_sha, artifact_dir=str(work.relative_to(ROOT)))
        if result_path.exists():
            cached = json.loads(result_path.read_text())
            assert all(cached[k] == v for k, v in metadata.items()), result_path
            for name in ['stdout', 'stderr']:
                assert sha((work/f'{name}.txt').read_bytes()) == cached['solver'][f'{name}_sha256']
            assert (work/'domain.pddl').read_text() == entry['domain']
            assert (work/'problem.pddl').read_text() == entry['problem']
            return cached, True
        solver = solve_local(args.binary, entry['domain'], entry['problem'], work, timeout=args.timeout)
        assert solver['input_sha256'] == entry['pddl_sha256']
        result = {**metadata, 'solver': solver}
        write_json(result_path, result)
        return result, False

    results, cache_hits = [], 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run, entry) for entry in entries]
        for future in as_completed(futures):
            result, cached = future.result()
            results.append(result)
            cache_hits += cached
            if len(results) <= 8 or len(results) % 50 == 0 or len(results) == len(entries):
                progress = {'completed': len(results), 'total': len(entries), 'cache_hits': cache_hits,
                            'new_solver_calls': len(results)-cache_hits, 'model_api_calls': 0,
                            'wall_seconds': time.monotonic()-started,
                            'updated_utc': datetime.now(timezone.utc).isoformat(),
                            'groups': summarize(results)}
                write_json(args.out/'progress.json', progress)
                print(f"Completed {len(results)}/{len(entries)}; "
                      f"statuses={dict(Counter(r['solver']['status'] for r in results))}", flush=True)
    results.sort(key=lambda r: r['key'])
    summary = {**configuration, 'local_solver_calls': len(results),
               'new_solver_calls_this_invocation': len(results)-cache_hits, 'cache_hits': cache_hits,
               'sources': inventory['sources'], 'summary': summarize(results), 'results': results,
               'notes': ['All input PDDL is byte-for-byte identical to the retained archive.',
                         'This is a fixed-final-PDDL/stage control, not a new end-to-end model experiment.',
                         'Missing PDDL remains in benchmark denominators and is not regenerated.',
                         'Online stage replay does not establish full episode success.',
                         'Robotouille OPTIC-only results do not rerun the historical TFD fallback.']}
    write_json(args.out/'summary.json', summary)
    print(json.dumps(summary['summary'], indent=2), flush=True)
    print('Complete:', args.out/'summary.json', flush=True)


if __name__ == '__main__':
    main()
