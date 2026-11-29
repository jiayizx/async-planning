#!/usr/bin/env python3
"""Backend control using fixed archived predictions; never calls a model API.

Changed prompts are logged and require fresh model responses for an end-to-end
experiment. Results here must not replace the archived generation experiment.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.audit_planner import load_json_stream
from scripts.audit_online_truth import MODELS
from src.envs.robo_async.engine import parse_optic_plan
from src.experiments.robo_async import run_online_state_aware_cpsat_repair as repair


class MissingPrediction(ValueError):
    pass


class CachedPredictions:
    def __init__(self, record):
        self.record = record
        self.calls = 0

    def chat(self, messages):
        self.calls += 1
        stages = self.record.get('stage_records', [])
        if messages[0]['content'] == repair.DELTA_SYSTEM_PROMPT:
            payload = messages[-1]['content'].split('New online event:\n', 1)[1]
            event, _ = json.JSONDecoder().raw_decode(payload.lstrip())
            stage = next((s for s in stages if s.get('event', {}).get('id') == event['id']), {})
            value = stage.get('delta_response')
        else:
            value = stages[0].get('llm_response') if stages else None
        if not value:
            raise MissingPrediction('the archived run has no prediction for this stage')
        return value


def prefix_signature(plan, now):
    return sorted((s.action, tuple(s.args), s.t_start, s.duration)
                  for s in parse_optic_plan(plan or '') if s.t_start < now - 1e-9)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int)
    parser.add_argument('--episode')
    parser.add_argument('--solver-timeout', type=float, default=5)
    args = parser.parse_args()
    episodes = {e['id']: e for p in (ROOT/'data/robo_async_online/episodes').glob('*.json')
                for e in [json.loads(p.read_text())]}
    records, summary, sources = [], {}, {}
    for model in MODELS:
        source = ROOT/'results/robo_async_online/state_aware_cpsat_repair'/model/'explicit/full_results.jsonl'
        sources[str(source.relative_to(ROOT))] = hashlib.sha256(source.read_bytes()).hexdigest()
        rows = [r for r in load_json_stream(source) if not args.episode or r['id'] == args.episode]
        if args.limit:
            rows = rows[:args.limit]
        counts = Counter()
        for old in rows:
            episode = episodes[old['id']]
            cache = CachedPredictions(old)
            counts['n'] += 1
            try:
                new = repair._run_episode(episode, cache, solver_timeout=args.solver_timeout, implicit=False, max_llm_attempts=3)
                changed_events = [ev['id'] for ev in episode['events']
                                  if prefix_signature(old.get('final_plan'), ev['trigger_time']) !=
                                  prefix_signature(new.get('final_plan'), ev['trigger_time'])]
                counts['backend_success'] += bool(new['success'])
                counts['changed_event_context'] += bool(changed_events)
                records.append({'model': model, 'id': old['id'], 'old_success': bool(old.get('success')),
                                'changed_event_context': changed_events, 'cached_prediction_reads': cache.calls,
                                'result': new})
            except MissingPrediction as exc:
                counts['missing_cached_prediction'] += 1
                records.append({'model':model, 'id':old['id'], 'error':str(exc), 'requires_model_rerun':True})
            if counts['n'] % 20 == 0:
                print(model, 'processed', counts['n'], flush=True)
        summary[model] = dict(counts)
        print(model, dict(counts), flush=True)
    name = 'online_cached_backend_smoke' if args.limit or args.episode else 'online_cached_backend_2026-09-19'
    output = ROOT/'docs'/f'{name}.json'
    output.write_text(json.dumps({'condition':'fixed archived model predictions with repaired backend',
                                 'llm_api_calls':0, 'solver_timeout_seconds':args.solver_timeout,
                                 'summary':summary, 'records':records, 'sources':sources,
                                 'code_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                                for p in [Path(__file__).resolve(), ROOT/'src/method/online_schedule.py',
                                                          ROOT/'src/method/cpsat_scheduler.py', Path(repair.__file__),
                                                          ROOT/'src/experiments/robo_async/run_online_planner.py',
                                                          ROOT/'src/evaluation/online_truth.py']}},indent=2)+'\n')
    print('Wrote', output, flush=True)


if __name__ == '__main__':
    main()
