#!/usr/bin/env python3
"""Independently verify inventory coverage, provenance, and scoring accounting."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    base = ROOT/'docs/optic_pddl_replay_2026-09-19'
    inventory = json.loads((ROOT/'docs/pddl_replay_inventory_2026-09-19.json').read_text())
    manifest = json.loads((base/'manifest.json').read_text())
    replay = json.loads((base/'summary.json').read_text())
    scoring = json.loads((base/'scoring.json').read_text())
    assert replay['local_solver_calls'] == 6586
    assert replay['model_api_calls'] == scoring['model_api_calls'] == 0
    assert replay['remote_solver_calls'] == scoring['additional_solver_calls'] == 0
    assert replay['inventory_sha256'] == sha(ROOT/'docs/pddl_replay_inventory_2026-09-19.json')
    assert replay['binary_sha256'] == sha(ROOT/'docs/optic_ir_replay_2026-09-19/bin/optic-clp-patched')
    assert scoring['replay_summary_sha256'] == sha(base/'summary.json')
    for source, fingerprint in {**replay['sources'], **scoring['sources'],
                                **replay['code_sha256'], **scoring['code_sha256']}.items():
        assert sha(ROOT/source) == fingerprint, source
    for name, fingerprint in manifest['runtime_libraries_sha256'].items():
        assert sha(ROOT/'docs/optic_ir_replay_2026-09-19/lib'/name) == fingerprint
    expected = {r['key']: r for r in inventory['records'] if r['has_pddl']}
    actual = {r['key']: r for r in replay['results']}
    assert len(expected) == len(actual) == 6586 and expected.keys() == actual.keys()
    manifest_hash = sha(base/'manifest.json')
    for key, result in actual.items():
        assert result['configuration_sha256'] == manifest_hash
        solver = result['solver']
        work = ROOT/result['artifact_dir']
        assert json.loads((work/'result.json').read_text()) == result
        fingerprint = hashlib.sha256((work/'domain.pddl').read_bytes()+b'\0'+(work/'problem.pddl').read_bytes()).hexdigest()
        assert fingerprint == expected[key]['pddl_sha256'] == solver['input_sha256']
        assert solver['timeout_seconds'] == manifest['protocol']['timeout_seconds']
        for name in ['stdout', 'stderr']:
            assert sha(work/f'{name}.txt') == solver[f'{name}_sha256']
        if solver['status'] == 'plan_returned':
            assert solver['returncode'] == 0 and not solver['timed_out'] and not solver['parser_error']
            assert solver['plan']
        if solver['plan']:
            assert max(t+d for t, _, d in solver['plan']) == solver['makespan_seconds']
    for group, metrics in replay['summary'].items():
        selected = [r for r in actual.values() if r['group'] == group]
        assert len(selected) == inventory['summary'][group]['saved_pddl_artifacts'] == metrics['completed']
        assert dict(Counter(r['solver']['status'] for r in selected)) == metrics['statuses']
    records, stages = scoring['records'], scoring['online_stages']
    assert len(records) == 6880 and len(stages) == 714
    assert len({r['key'] for r in records+stages}) == len(inventory['records']) == 7594
    assert sum(r['solver_status'] == 'missing_pddl' for r in records) == 896
    assert sum(r['solver_status'] == 'missing_pddl' for r in stages) == 112
    for r in records:
        if r['solver_status'] != 'plan_returned':
            assert r['clean_exit']['success'] is False
        if r['solver_status'] not in {'plan_returned', 'timeout'}:
            assert r['anytime_incumbent']['success'] is False
        if r['clean_exit']['success'] is True:
            assert r['anytime_incumbent']['success'] is True
        if r['solver_status'] == 'missing_pddl':
            assert r['artifact_dir'] is None
    for group, summary in scoring['summary'].items():
        subset = [r for r in records if r['group'] == group]
        assert len(subset) == inventory['summary'][group]['records']
        for field in ['archived', 'clean_exit', 'anytime_incumbent']:
            success = sum(r[field]['success'] is True for r in subset)
            unknown = sum(r[field]['success'] is None for r in subset)
            assert success == summary[field]['success']
            assert unknown == summary[field]['unscorable']
            assert summary[field]['n'] == len(subset)
    # Reproduce archived schedule metrics independently. AsyncHow's manuscript
    # instead used the stored scalar; verify that separate metric below as well.
    # Pinned on 2026-09-20 after 114 reviewed action mappings were added to the
    # manifest. Only the two groups that carried unscorable archived records moved:
    # direct_zero_retry (18, 26) -> (43, 0) and fewshot (417, 64) -> (472, 3), the
    # remaining three being records whose action identity cannot be established.
    # Every changed verdict across all 6,880 records was None -> True/False; no
    # decided verdict flipped.
    expected_archived = {
        'xxl_main': (663, 0), 'strong': (205, 0), 'direct_zero_retry': (43, 0),
        'fewshot': (472, 3), 'asynchow': (929, 0), 'robotouille': (7, 0),
        'robo_offline': (286, 0),
    }
    for group, (success, unknown) in expected_archived.items():
        value = scoring['summary'][group]['archived']
        assert (value['success'], value['unscorable']) == (success, unknown), (group, value)
    ah = [r for r in records if r['group'] == 'asynchow']
    assert len(ah) == 1280
    assert sum(r['archived_reported_objective']['success'] for r in ah) == 1015
    assert scoring['summary']['asynchow']['archived_reported_objective']['success'] == 1015
    assert all(r['archived_reported_correct_flag'] == r['archived_reported_objective']['success'] for r in ah)
    discrepant = [r for r in ah if r['archived_reported_objective']['success'] and not r['archived']['success']]
    assert len(discrepant) == 86
    assert all(r['archived_overflow_marker'] and r['anytime_incumbent']['success'] for r in discrepant)
    assert set(scoring['asynchow_metric_accounting']['mismatch_keys']) == {r['key'] for r in discrepant}
    assert all(s['episode_success'] is None for s in stages)
    output = {'passed': True, 'solver_input_output_bundles_checked': len(actual),
              'static_scoring_records_checked': len(records), 'online_stages_checked': len(stages),
              'archived_manuscript_baselines_reproduced': list(expected_archived),
              'asynchow_separate_metrics_verified': {'manuscript_reported_scalar': 1015,
                                                      'archived_schedule_makespan': 929,
                                                      'overflow_discrepancies': 86},
              'model_api_calls': 0, 'additional_solver_calls': 0,
              'input_artifacts_sha256': {name: sha(base/name) for name in ['manifest.json', 'summary.json', 'scoring.json']},
              'verifier_sha256': sha(Path(__file__))}
    (base/'verification.json').write_text(json.dumps(output, indent=2)+'\n')
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
