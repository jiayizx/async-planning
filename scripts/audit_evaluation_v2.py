#!/usr/bin/env python3
"""Offline re-evaluation with common schedule validation and scoped diagnostics.

No LLM or planning solver calls. Outputs a new, versioned artifact; saved model
results and prior audit artifacts are never overwritten. Unrecoverable PDDL
action mappings are reported as unscorable with accuracy bounds, not failures.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
from scripts.audit_planner import RUN_TEMPLATE, gold_by_question, load_json_stream
from scripts.build_planner_table import SOURCES, SIZES
from scripts.recompute_plan_accuracy import MODELS, ROWS
from scripts.audit_strong_model import PLANNER_DIR, PDDL_DIR, CPSAT_DIR
from scripts.formalization_diagnostics import compute_pddl_diagnostics, compute_cpsat_diagnostics, compute_planner_diagnostics
from scripts.recompute_review_statistics import summarize
from src.evaluation.planner_schedule import grade_plan
from src.evaluation.pddl_structure import recover_step_actions, MAPPING_MANIFEST
from src.evaluation.task_graph import evaluate_schedule, map_solver_plan, number, OBJECTIVE_TOLERANCE, gold_graph, earliest_schedule

METHODS = ["Planner","PDDL2.1","CP-SAT"]


def grade_formalizer(record, example, method, n):
    if not record.get("plan"):
        return {"success":False,"error":"no_schedule"}
    if len(record['plan']) != n:
        return {'success':False,'error':'action coverage mismatch'}
    try:
        makespan=max(number(start)+number(duration) for start,_,duration in record['plan'])
        if abs(makespan-number(record.get('gold_seconds'))) >= OBJECTIVE_TOLERANCE:
            return {'success':False,'error':'nonoptimal makespan'}
    except (ValueError,TypeError,KeyError):
        return {'success':False,'error':'invalid schedule serialization'}
    if method == "CP-SAT":
        mapping, status = [f"step{i}" for i in range(1,n+1)], "schema"
    else:
        mapping, status = recover_step_actions(record,n)
        if mapping is None:
            return {"success":None,"error":status}
    try:
        plan = map_solver_plan(record["plan"],mapping)
    except (ValueError,TypeError,KeyError) as exc:
        return {"success":False,"error":str(exc)}
    return evaluate_schedule(plan,example["graph"],record.get("gold_seconds"))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--controls',action='store_true')
    args=parser.parse_args()
    output=ROOT/'docs/evaluation_v2_2026-09-19.json'
    rows=[];provenance={};arrays={};diagnostic_counts=defaultdict(Counter)
    provenance[str(MAPPING_MANIFEST.relative_to(ROOT))] = {'sha256':hashlib.sha256(MAPPING_MANIFEST.read_bytes()).hexdigest(), 'kind':'reviewed_mapping_manifest'}
    conditions=[('main',SIZES),('strong',[10,30,50,70,100])]
    if args.controls:
        conditions += [(f'control:{label}:{target}',[10,30,50,70,100]) for label,target,_,_ in ROWS]
    for condition,sizes in conditions:
        strata={};unknown_strata={}
        for n in sizes:
            gold=gold_by_question(n);tasks=list(gold)
            models=['Sol'] if condition=='strong' else list(MODELS.values())
            methods=METHODS if not condition.startswith('control:') else [condition.rsplit(':',1)[-1]]
            values=np.zeros((len(tasks),len(models),len(methods)))
            unknown=np.zeros_like(values)
            for mi,model in enumerate(models):
                if condition=='strong':
                    paths=[p.format(n=n) for p in [PLANNER_DIR,PDDL_DIR,CPSAT_DIR]]
                elif condition=='main':
                    _,root,planner_model,_,_=SOURCES[mi]
                    suffix=f'nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash'
                    paths=[f'{root}/{planner_model}/{RUN_TEMPLATE.format(n=n)}',
                           f'results/gen-data/pddl_formalizer/{model}/{suffix}',
                           f'results/gen-data/cpsat_formalizer/{model}/{suffix}']
                else:
                    label,target=condition[len('control:'):].rsplit(':',1)
                    template=next(p for l,t,p,_ in ROWS if l==label and t==target)
                    paths=[template.format(model=model,n=n)]
                for ji,(method,path) in enumerate(zip(methods,paths)):
                    path=ROOT/path/'full_results.jsonl'
                    records=load_json_stream(path);by_question={r['question']:r for r in records}
                    assert len(records)==len(by_question)==50 and by_question.keys()==gold.keys(),path
                    provenance[str(path.relative_to(ROOT))]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'n':len(records)}
                    for ti,q in enumerate(tasks):
                        r=by_question[q];example=gold[q]
                        gd,ge=gold_graph(example['graph'])
                        true_makespan=max(start+duration for start,_,duration in earliest_schedule(gd,ge))
                        assert abs(number(r['gold_seconds'])-true_makespan)<1e-6, (path,ti,'gold mismatch')
                        if method=='Planner':
                            verdict=grade_plan(r.get('planner_json'),r.get('gold_seconds'),example['graph'])
                            success=verdict['plan_correct']
                            diag=compute_planner_diagnostics(r,example)
                            semantic=verdict['graph_equivalent']
                        else:
                            actual='CP-SAT' if method in {'CP-SAT','cpsat'} else 'PDDL2.1'
                            # IR-generated PDDL explicitly uses step1..stepN.
                            record=r
                            if condition.startswith('control:') and ':Direct ' not in condition:
                                record={**r,'step_actions':[f'step{i}' for i in range(1,n+1)]}
                            verdict=grade_formalizer(record,example,actual,n)
                            success=verdict['success']
                            diag=(compute_cpsat_diagnostics(record,example) if actual=='CP-SAT' else compute_pddl_diagnostics(record,example))
                            semantic=None
                        values[ti,mi,ji]=float(success is True)
                        unknown[ti,mi,ji]=float(success is None)
                        row={'condition':condition,'n':n,'model':model,'method':method,'task_index':ti,
                             'question_sha256':hashlib.sha256(q.encode()).hexdigest(),'success':success,
                             'error':verdict.get('error'),'graph_equivalent':semantic,'diagnostics':diag}
                        rows.append(row)
                        for k,v in diag.get('diagnostic_status',{}).items():
                            diagnostic_counts[(condition,method,k)][v]+=1
            strata[str(n)]=values
            unknown_strata[str(n)]=unknown
            print(condition,n,'verified success %',np.round(values.mean(axis=(0,1))*100,2),'unscorable',unknown.sum(axis=(0,1)),flush=True)
        arrays[condition]=(strata,unknown_strata,methods)
    summary={}
    for condition,(strata,unknown,methods) in arrays.items():
        # Existing summarizer expects >=3 methods; pad controls only internally.
        if len(methods)==3:
            lower=summarize(strata,methods)
            upper=summarize({k:v+unknown[k] for k,v in strata.items()},methods)
        else:
            lower={'by_stratum':{k:float(v.mean()*100) for k,v in strata.items()}}
            upper={'by_stratum':{k:float((v+unknown[k]).mean()*100) for k,v in strata.items()}}
        summary[condition]={'lower':lower,'upper':upper,'unscorable_count':int(sum(v.sum() for v in unknown.values()))}
    diagnostic_summary={}
    for condition,method in sorted({(r['condition'],r['method']) for r in rows}):
        selected=[r['diagnostics'] for r in rows if r['condition']==condition and r['method']==method]
        metrics={}
        for key in ['dep_precision','dep_recall','goal_completeness','duration_match','action_count_match']:
            vals=[r[key] for r in selected if r.get(key) is not None]
            metrics[key]={'n_scorable':len(vals),'n_total':len(selected),'mean_percent':float(np.mean(vals)*100) if vals else None}
        diagnostic_summary[f'{condition}/{method}']=metrics
    result={'metric_version':'schedule-v2','summary':summary,'diagnostics':diagnostic_summary,
            'diagnostic_status_counts':{'/'.join(k):dict(v) for k,v in diagnostic_counts.items()},
            'records':rows,'sources':provenance,'code_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__).resolve(),ROOT/'src/evaluation/task_graph.py',ROOT/'src/evaluation/pddl_structure.py',ROOT/'src/evaluation/planner_schedule.py',ROOT/'scripts/formalization_diagnostics.py']}}
    output.write_text(json.dumps(result,indent=2)+'\n')
    print('Wrote',output,flush=True)
    for condition,entry in summary.items():
        if 'aggregate' in entry['lower']:
            print(condition,{m:(round(v['estimate'],3),round(entry['upper']['aggregate'][m]['estimate'],3)) for m,v in entry['lower']['aggregate'].items()},flush=True)


if __name__=='__main__':
    main()
