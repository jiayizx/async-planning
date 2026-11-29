#!/usr/bin/env python3
"""Score frozen-PDDL replays without model calls or additional solver calls.

Report both the predeclared clean-exit protocol and, separately, an anytime
diagnostic using a parsed incumbent captured before the same timeout. Neither
measure regenerates feedback-conditioned predictions or online episodes.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.audit_planner import DATA_TEMPLATE, gold_by_question, load_json_stream
from scripts.audit_evaluation_v2 import grade_formalizer
from src.evaluation.task_graph import OBJECTIVE_TOLERANCE, earliest_schedule, gold_graph, number
from src.evaluation.pddl_structure import MAPPING_MANIFEST
from src.envs.robo_async.engine import Task, evaluate_from_text, parse_optic_plan
from src.envs.robo_async.nl_generator import task_to_nl
from src.method.pddl_solver import _parse_plan
from src.method.linearize_optic_plan import linearize_optic_plan
from src.evaluation.robotouille.eval import evaluate_record

DAG_GROUPS = {'xxl_main', 'strong', 'direct_zero_retry', 'fewshot'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def render_plan(plan):
    return '\n'.join(f'{t:.3f}: ({action}) [{duration:.3f}]' for t, action, duration in plan)


def makespan_verdict(plan, target):
    try:
        actual = max(number(t)+number(d) for t, _, d in plan)
        success = abs(actual-number(target)) < OBJECTIVE_TOLERANCE
        return {'success': success, 'makespan': actual,
                'error': None if success else 'nonoptimal makespan'}
    except (ValueError, TypeError, KeyError):
        return {'success': False, 'error': 'no valid schedule'}


def reported_objective_verdict(row):
    """Reproduce the historical scalar metric without certifying its schedule."""
    try:
        reported = number(row.get('pred_seconds'))
        success = abs(reported-number(row['gold_seconds'])) < OBJECTIVE_TOLERANCE
        return {'success': success, 'reported_seconds': reported,
                'error': None if success else 'reported objective mismatch'}
    except (ValueError, TypeError, KeyError):
        return {'success': False, 'reported_seconds': None, 'error': 'missing reported objective'}


def select_plan(solver, *, allow_timeout=False):
    if solver and (solver['status'] == 'plan_returned' or
                   allow_timeout and solver['status'] == 'timeout' and not solver['parser_error']):
        return solver['plan']
    return []


def grade(group, row, plan, context, *, archived=False):
    if group in DAG_GROUPS:
        return grade_formalizer({**row, 'plan': plan}, context['example'], 'PDDL2.1', context['n'])
    if group == 'asynchow':
        return makespan_verdict(plan, row['gold_seconds'])
    if group == 'robo_offline':
        text = (row.get('solver_plan') or '') if archived else render_plan(plan)
        evaluation = asdict(evaluate_from_text(text, context['task']))
        protocol = bool(parse_optic_plan(text))
        if archived:
            protocol = protocol and row.get('error_type') not in {
                'parse_error', 'llm_error', 'spec_error', 'solver_error', 'pddl_error'}
        return {**evaluation, 'success': bool(protocol and evaluation['success']),
                'error': evaluation['error'] if protocol else 'no completed solver plan'}
    if group == 'robotouille':
        # Historical records already store the sequential simulator plan.
        sim_plan = plan if archived else linearize_optic_plan(plan, row.get('original_json') or {})
        ev = evaluate_record(row.get('problem_pddl'), sim_plan or None, row.get('original_json'),
                             None, row.get('domain_pddl'), row['id'])
        return {'success': bool(ev.get('env_simulation_success')),
                'error': ev.get('env_simulation_error') if sim_plan else 'no solver plan',
                'evaluation': ev}
    raise ValueError(group)


def counts(rows, field):
    successes = sum(r[field]['success'] is True for r in rows)
    unknown = sum(r[field]['success'] is None for r in rows)
    return {'n': len(rows), 'success': successes, 'unscorable': unknown,
            'lower_percent': 100*successes/len(rows),
            'upper_percent': 100*(successes+unknown)/len(rows),
            'errors': dict(Counter(r[field].get('error') for r in rows if r[field]['success'] is not True))}


def aggregate(rows):
    out = {field: counts(rows, field) for field in ['archived', 'clean_exit', 'anytime_incumbent']}
    out['solver_statuses'] = dict(Counter(r['solver_status'] for r in rows))
    for field in ['clean_exit', 'anytime_incumbent']:
        out[field]['failure_to_success'] = sum(r['archived']['success'] is False and
                                               r[field]['success'] is True for r in rows)
        out[field]['success_to_failure'] = sum(r['archived']['success'] is True and
                                               r[field]['success'] is False for r in rows)
    if all(r.get('archived_reported_objective') is not None for r in rows):
        out['archived_reported_objective'] = counts(rows, 'archived_reported_objective')
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--replay', type=Path, default=ROOT/'docs/optic_pddl_replay_2026-09-19')
    args = parser.parse_args()
    replay = json.loads((args.replay/'summary.json').read_text())
    inventory_path = ROOT/'docs/pddl_replay_inventory_2026-09-19.json'
    assert sha(inventory_path.read_bytes()) == replay['inventory_sha256']
    inventory = json.loads(inventory_path.read_text())
    result_by_key = {r['key']: r for r in replay['results']}
    assert len(result_by_key) == 6586
    by_source = defaultdict(list)
    for item in inventory['records']:
        source, locator = item['key'].rsplit('#', 1)
        by_source[source].append((item, locator))
    sources = dict(inventory['sources'])
    sources[str(MAPPING_MANIFEST.relative_to(ROOT))] = sha(MAPPING_MANIFEST.read_bytes())
    offline_tasks = {}
    for path in sorted((ROOT/'data/robo_async_challenge_v2/tasks').glob('*.json')):
        td = json.loads(path.read_text())
        offline_tasks[td['id']] = td
        sources[str(path.relative_to(ROOT))] = sha(path.read_bytes())
    assert len(offline_tasks) == 140
    records, stages = [], []
    for source, items in by_source.items():
        path = ROOT/source
        assert sha(path.read_bytes()) == sources[source], source
        rows = load_json_stream(path)
        for item, locator in items:
            idx, _, stage_idx = locator.partition('/stage')
            row = rows[int(idx)]
            group = item['group']
            stage = row['stage_records'][int(stage_idx)] if stage_idx else row
            result = result_by_key.get(item['key'])
            solver = result['solver'] if result else None
            assert bool(solver) == item['has_pddl']
            if solver:
                work = ROOT/result['artifact_dir']
                domain, problem = (work/'domain.pddl').read_text(), (work/'problem.pddl').read_text()
                assert domain == stage['domain_pddl'] and problem == stage['problem_pddl']
                assert sha((domain+'\0'+problem).encode()) == item['pddl_sha256'] == solver['input_sha256']
                for name in ['stdout', 'stderr']:
                    assert sha((work/f'{name}.txt').read_bytes()) == solver[f'{name}_sha256']
                parsed = _parse_plan((work/'stdout.txt').read_text(errors='replace'))
                parsed_plan = [list(p) for p in parsed.plan] if parsed else []
                assert parsed_plan == solver['plan']
                assert (parsed.error if parsed else None) == solver['parser_error']
            clean = select_plan(solver)
            anytime = select_plan(solver, allow_timeout=True)
            info = {'group': group, 'key': item['key'], 'record_id': item['record_id'],
                    'solver_status': solver['status'] if solver else 'missing_pddl',
                    'artifact_dir': result['artifact_dir'] if result else None,
                    'archived_overflow_marker': bool(stage.get('raw_solver_output') and
                                                    '-2147483.00-647' in stage['raw_solver_output']),
                    'assistant_turns': sum(m.get('role') == 'assistant' for m in stage.get('chat_history', []))}
            if group == 'robo_online':
                old_parsed = _parse_plan(stage.get('solver_plan') or '')
                old_plan = old_parsed.plan if old_parsed and not old_parsed.error else []
                def signature(plan):
                    return sorted((round(t, 6), ' '.join(a.lower().split()), round(d, 6)) for t, a, d in plan)
                stages.append({**info, 'model': path.parts[-3], 'stage': stage['stage'],
                               'time': stage['time'], 'episode_id': row['id'],
                               'old_has_plan': bool(old_plan), 'new_clean_exit_has_plan': bool(clean),
                               'new_anytime_has_plan': bool(anytime),
                               'clean_plan_changed': signature(old_plan) != signature(clean),
                               'anytime_plan_changed': signature(old_plan) != signature(anytime),
                               'has_later_archived_stage': int(stage_idx)+1 < len(row['stage_records']),
                               'episode_success': None,
                               'note': 'Fixed stage input only; episode success requires causal trajectory replay.'})
                continue
            context = {}
            if group in DAG_GROUPS:
                n = int(re.search(r'/nodes(\d+)_', source).group(1))
                context = {'n': n, 'example': gold_by_question(n)[row['question']]}
                durations, edges = gold_graph(context['example']['graph'])
                objective = max(t+d for t, _, d in earliest_schedule(durations, edges))
                assert objective == row['gold_seconds']
                data_path = DATA_TEMPLATE.format(n=n)
                sources[data_path] = sha((ROOT/data_path).read_bytes())
                model = path.parts[path.parts.index('common_ir_control')+1] if group == 'direct_zero_retry' else path.parts[-3]
                info.update(n=n, model=model, shots=0)
                shot_match = re.search(r'_(\d+)shot/', source)
                if shot_match:
                    info['shots'] = int(shot_match.group(1))
            elif group == 'robo_offline':
                td = offline_tasks[row['id']]
                assert row['nl'] == task_to_nl(td, implicit=False)
                assert row['optimal_makespan'] == td['optimal_makespan']
                context = {'task': Task.from_dict(td)}
                info['model'] = path.parts[-3]
            else:
                info['model'] = path.parts[-2]
            archived_plan = row.get('plan') or []
            archived = grade(group, row, archived_plan, context, archived=True)
            reported = reported_objective_verdict(row) if group == 'asynchow' else None
            if reported is not None:
                assert reported['success'] == bool(row['correct']), item['key']
            clean_v = grade(group, row, clean, context)
            anytime_v = clean_v if anytime == clean else grade(group, row, anytime, context)
            records.append({**info, 'archived': archived, 'clean_exit': clean_v,
                            'archived_reported_objective': reported,
                            'archived_reported_correct_flag': bool(row['correct']) if group == 'asynchow' else None,
                            'anytime_incumbent': anytime_v,
                            'clean_exit_makespan': makespan_verdict(clean, row['gold_seconds'])
                                if 'gold_seconds' in row else None,
                            'anytime_makespan': makespan_verdict(anytime, row['gold_seconds'])
                                if 'gold_seconds' in row else None})
        print('Scored', source, flush=True)
    assert len(records) == 6880 and len(stages) == 714
    summaries, cells = {}, {}
    for group in sorted({r['group'] for r in records}):
        subset = [r for r in records if r['group'] == group]
        summaries[group] = aggregate(subset)
        buckets = defaultdict(list)
        for r in subset:
            key = '/'.join(str(r.get(k, '-')) for k in ['model', 'n', 'shots'])
            buckets[key].append(r)
        cells[group] = {key: aggregate(value) for key, value in buckets.items()}
    online = {'episodes': inventory['summary']['robo_online']['records'], 'recorded_stages': len(stages),
              'expected_protocol_stages': inventory['summary']['robo_online']['expected_stages'],
              'solver_statuses': dict(Counter(r['solver_status'] for r in stages)),
              'clean_exit_plans': sum(r['new_clean_exit_has_plan'] for r in stages),
              'anytime_plans': sum(r['new_anytime_has_plan'] for r in stages),
              'changed_clean_plans': sum(r['clean_plan_changed'] for r in stages),
              'changed_anytime_plans': sum(r['anytime_plan_changed'] for r in stages),
              'episode_success': None}
    ah = [r for r in records if r['group'] == 'asynchow']
    mismatched = [r for r in ah if r['archived_reported_objective']['success'] and not r['archived']['success']]
    ah_accounting = {
        'n': len(ah),
        'reported_objective_correct': sum(r['archived_reported_objective']['success'] for r in ah),
        'saved_schedule_makespan_correct': sum(r['archived']['success'] for r in ah),
        'reported_correct_but_saved_schedule_mismatch': len(mismatched),
        'mismatches_with_overflow_marker': sum(r['archived_overflow_marker'] for r in mismatched),
        'mismatches_restored_in_anytime_diagnostic': sum(r['anytime_incumbent']['success'] for r in mismatched),
        'reported_success_to_anytime_failure': sum(r['archived_reported_objective']['success'] and not r['anytime_incumbent']['success'] for r in ah),
        'reported_failure_to_anytime_success': sum(not r['archived_reported_objective']['success'] and r['anytime_incumbent']['success'] for r in ah),
        'mismatch_keys': [r['key'] for r in mismatched],
    }
    code = [Path(__file__), ROOT/'scripts/audit_evaluation_v2.py', ROOT/'src/evaluation/task_graph.py',
            ROOT/'src/evaluation/pddl_structure.py', ROOT/'src/envs/robo_async/engine.py',
            ROOT/'src/method/linearize_optic_plan.py', ROOT/'src/evaluation/robotouille/eval.py']
    output = {'version': 'frozen-pddl-score-v2', 'model_api_calls': 0, 'additional_solver_calls': 0,
              'replay_summary_sha256': sha((args.replay/'summary.json').read_bytes()),
              'summary': summaries, 'cells': cells, 'online': online, 'records': records,
              'asynchow_metric_accounting': ah_accounting,
              'online_stages': stages, 'sources': sources,
              'code_sha256': {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in code},
              'notes': ['All static denominators include missing PDDL.',
                        'Clean-exit scoring follows the execution manifest: timeout/nonzero exit fails.',
                        'Anytime incumbent is a separate post-run diagnostic including parsed timeout plans; nonzero exits are excluded.',
                        'Both scoring views use the same captured 10-second calls, with no reruns or postprocessing of DAG schedules.',
                        'AsyncHow measures makespan agreement, not verified task-graph feasibility.',
                        'AsyncHow historical reported objective (1015/1280) is distinct from the makespan recomputed from archived schedules (929/1280); both are retained.',
                        'Robotouille uses the existing temporal-to-simulator adapter; historical TFD fallback is not rerun.',
                        'Archived raw plans or old plan fields may not be byte-equivalent to new output; archived success is recomputed with the same benchmark grader.',
                        'Feedback-conditioned final PDDL and online stages are frozen; fresh end-to-end scores are not claimed.']}
    (args.replay/'scoring.json').write_text(json.dumps(output, indent=2, allow_nan=False)+'\n')
    print('SUMMARY', json.dumps({g: {f: s[f]['success'] for f in ['archived', 'clean_exit', 'anytime_incumbent']}
                                for g, s in summaries.items()}), flush=True)
    print('ONLINE', json.dumps(online), flush=True)


if __name__ == '__main__':
    main()
