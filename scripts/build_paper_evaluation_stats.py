#!/usr/bin/env python3
"""Assemble manuscript statistics exclusively from versioned re-evaluations."""
import hashlib
import json
from pathlib import Path
import re
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.recompute_review_statistics import summarize
from scripts.audit_planner import gold_by_question,load_json_stream,RUN_TEMPLATE
from scripts.build_planner_table import SIZES,SOURCES
from scripts.recompute_plan_accuracy import MODELS
from src.evaluation.planner_schedule import grade_plan
from src.evaluation.task_graph import number,OBJECTIVE_TOLERANCE


def main():
    online=json.loads((ROOT/'docs/online_truth_audit_2026-09-19.json').read_text())
    offline=json.loads((ROOT/'docs/robo_offline_audit_2026-09-19.json').read_text())
    assert all('protocol_complete' in r for r in online['records']), 'online audit still running'
    labels=['Planner','PDDL2.1','CP-SAT','State-aware repair']
    methods=['planner','formalizer','cpsat_formalizer','state_aware_cpsat_repair']
    models=['gemini-3-flash','openai_gpt-5-mini','deepseek_deepseek-v4-flash','qwen3.6-35b-a3b']
    ids=sorted({r['id'] for r in online['records']})
    lookup={(r['id'],r['model'],r['method']):r for r in online['records']}
    strata={}
    for split in sorted({re.split(r'_\d+_',i,maxsplit=1)[0] for i in ids}):
        tasks=[i for i in ids if re.split(r'_\d+_',i,maxsplit=1)[0]==split]
        assert len(tasks)==20
        values=[[[lookup[i,model,m]['corrected_success'] for m in methods] for model in models] for i in tasks]
        assert all(v is not None for task in values for model in task for v in model)
        strata[split]=np.array(values,dtype=float)
    makespan={};sources={}
    for n in SIZES:
        gold=gold_by_question(n)
        for mi,model in enumerate(MODELS.values()):
            _,root,planner_model,_,_=SOURCES[mi]
            suffix=f'nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash'
            paths=[f'{root}/{planner_model}/{RUN_TEMPLATE.format(n=n)}',
                   f'results/gen-data/pddl_formalizer/{model}/{suffix}',
                   f'results/gen-data/cpsat_formalizer/{model}/{suffix}']
            for label,path in zip(labels,paths):
                p=ROOT/path/'full_results.jsonl';rows=load_json_stream(p)
                sources[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
                scores=[]
                for r in rows:
                    if label=='Planner':
                        ok=grade_plan(r.get('planner_json'),r['gold_seconds'],gold[r['question']]['graph'])['script_correct']
                    else:
                        try:
                            actual=max(number(t)+number(d) for t,_,d in r.get('plan') or [])
                            ok=abs(actual-number(r['gold_seconds']))<OBJECTIVE_TOLERANCE
                        except (ValueError,TypeError):
                            ok=False
                    scores.append(ok)
                makespan[f'{label}/{model}/{n}']=100*sum(scores)/len(scores)
    inputs=['docs/evaluation_v2_2026-09-19.json','docs/online_truth_audit_2026-09-19.json',
            'docs/fewshot_evaluation_v2_2026-09-19.json','docs/robo_offline_audit_2026-09-19.json']
    ir_replay_path='docs/optic_ir_replay_2026-09-19/summary.json'
    ir_replay=json.loads((ROOT/ir_replay_path).read_text())
    inputs.append(ir_replay_path)
    result={'offline':offline['statistics'],'online':summarize(strata,labels),'makespan':makespan,'sources':sources,
            'ir_backend_replay':{'version':ir_replay['version'],'summary':ir_replay['summary'],
                                 'protocol':ir_replay['protocol'],'binary_sha256':ir_replay['binary_sha256']},
            'input_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in inputs}}
    out=ROOT/'docs/paper_evaluation_stats_2026-09-19.json'
    out.write_text(json.dumps(result,indent=2)+'\n')
    print('Wrote',out)


if __name__=='__main__':
    main()
