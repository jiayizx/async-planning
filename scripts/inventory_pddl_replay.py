#!/usr/bin/env python3
"""Inventory exactly the retained manuscript PDDL runs; no API/solver calls."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.audit_planner import load_json_stream
from scripts.recompute_plan_accuracy import MODELS
from scripts.audit_strong_model import PDDL_DIR
from scripts.build_planner_table import SIZES
from src.method.pddl_solver import _parse_plan


def main():
    groups={k:[] for k in ['xxl_main','strong','direct_zero_retry','fewshot','asynchow','robotouille','robo_offline','robo_online']}
    for model in MODELS.values():
        for n in SIZES:
            groups['xxl_main'].append(ROOT/f'results/gen-data/pddl_formalizer/{model}/nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash/full_results.jsonl')
        for n in [10,30,50,70,100]:
            groups['direct_zero_retry'].append(ROOT/f'results/gen-data/common_ir_control/{model}/nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash/direct/pddl/full_results.jsonl')
        groups['asynchow'].append(ROOT/f'results/asynchow/formalizer/{model}_0shot/full_results.jsonl')
        groups['robotouille'].append(ROOT/f'results/robotouille/formalizer/{model}_json_raw_base/full_results.jsonl')
        groups['robo_offline'].append(ROOT/f'results/robo_async_challenge/formalizer/{model}/explicit/full_results.jsonl')
        online_model='gemini-3-flash' if model=='openrouter_gemini-3-flash' else model
        groups['robo_online'].append(ROOT/f'results/robo_async_online/formalizer/{online_model}/explicit/full_results.jsonl')
    for n in [10,30,50,70,100]:
        groups['strong'].append(ROOT/PDDL_DIR.format(n=n)/'full_results.jsonl')
    for model in ['gemini-3-flash','openai_gpt-5-mini','deepseek_deepseek-v4-flash']:
        for n in [10,50,100]:
            for shot in [0,1,2]:
                directory='formalizer-rerun' if shot==0 else 'formalizer-fewshot'
                suffix='' if shot==0 else f'_{shot}shot'
                groups['fewshot'].append(ROOT/f'results/gen-data/{directory}/formalizer/{model}/nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash{suffix}/full_results.jsonl')
    allpaths=[p for paths in groups.values() for p in paths]
    assert len(allpaths)==len(set(allpaths))
    sources={};summary={};records=[];payloads={}
    for group,paths in groups.items():
        counts=Counter(files=len(paths))
        for p in paths:
            rows=load_json_stream(p)
            sources[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
            for index,r in enumerate(rows):
                counts['records']+=1
                artifacts=r.get('stage_records',[]) if group=='robo_online' else [r]
                if group=='robo_online':
                    counts['recorded_stages']+=len(artifacts)
                    counts['expected_stages']+=int(r['n_events'])+1
                n_pddl=0
                for si,stage in enumerate(artifacts):
                    domain,problem=stage.get('domain_pddl'),stage.get('problem_pddl')
                    has_pddl=isinstance(domain,str) and bool(domain.strip()) and isinstance(problem,str) and bool(problem.strip())
                    raw=stage.get('raw_solver_output')
                    has_raw=isinstance(raw,str) and bool(raw.strip())
                    parsed=_parse_plan(raw) if has_raw else None
                    parseable=bool(parsed and not parsed.error and parsed.plan)
                    key=f'{p.relative_to(ROOT)}#{index}'+(f'/stage{si}' if group=='robo_online' else '')
                    fingerprint=hashlib.sha256((domain+'\0'+problem).encode()).hexdigest() if has_pddl else None
                    if has_pddl:
                        n_pddl+=1;counts['saved_pddl_artifacts']+=1
                        payloads.setdefault(fingerprint,[]).append(key)
                    counts['raw_stdout_available']+=has_raw
                    counts['raw_plan_parseable']+=parseable
                    counts['overflow_marker']+=has_raw and '-2147483.00-647' in raw
                    counts['saved_pddl_without_parseable_raw']+=has_pddl and not parseable
                    counts['raw_malformed_numeric']+=bool(parsed and parsed.error)
                    counts['has_retry_history']+=sum(m.get('role')=='assistant' for m in stage.get('chat_history',[]) if isinstance(m,dict))>1
                    records.append({'group':group,'key':key,'record_id':r.get('id',index),
                                    'has_pddl':has_pddl,'pddl_sha256':fingerprint,'has_raw_stdout':has_raw,
                                    'raw_plan_parseable':parseable,'raw_parser_error':parsed.error if parsed else None,
                                    'original_error_type':stage.get('error_type'),
                                    'original_error_prefix':str(stage.get('error') or '')[:160]})
                if n_pddl==0:counts['records_without_saved_pddl']+=1
        summary[group]=dict(counts)
        print(group,json.dumps(summary[group]),flush=True)
    output={'scope':'retained manuscript PDDL records; Gold/NL IR already replayed separately',
            'model_api_calls':0,'solver_calls':0,'summary':summary,
            'total_records':sum(s['records'] for s in summary.values()),
            'total_saved_pddl_artifacts':sum(s['saved_pddl_artifacts'] for s in summary.values()),
            'distinct_pddl_payloads':len(payloads),
            'sources':sources,'records':records,
            'notes':['Direct three-retry control rows are a subset of xxl_main and are not counted twice.',
                     'Robotouille raw runs reproduce the manuscript simulator successes 2,2,2,1 out of 10.',
                     'A parseable stdout is a candidate for re-parsing/regrading, not proof that a whole feedback trajectory is unaffected.',
                     'Exact model-regeneration counts require comparing solver feedback and subsequent online inputs after backend replay.']}
    path=ROOT/'docs/pddl_replay_inventory_2026-09-19.json'
    path.write_text(json.dumps(output,indent=2)+'\n')
    print('TOTAL',output['total_records'],'records;',output['total_saved_pddl_artifacts'],'saved PDDL artifacts;',len(payloads),'distinct payloads')


if __name__=='__main__':main()
