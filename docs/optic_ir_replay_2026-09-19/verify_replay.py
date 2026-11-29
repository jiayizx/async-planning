from pathlib import Path
import hashlib
import json
import math
import re
import sys
import time

root = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root))
from scripts.audit_planner import DATA_TEMPLATE, gold_by_question, load_json_stream
from src.method.pddl_solver import _parse_plan

artifact = root/'docs/optic_ir_replay_2026-09-19'
data = json.loads((artifact/'summary.json').read_text())
sha = lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for rel,expected in {**data['sources'],**data['code_sha256']}.items():
    assert sha(root/rel)==expected,rel
for variant,expected in data['binary_sha256'].items():
    assert sha(artifact/'bin'/f'optic-clp-{variant}')==expected

original = {}
for rel in data['sources']:
    if rel.endswith('/pddl/full_results.jsonl'):
        for row in load_json_stream(root/rel):original[(rel,row['id'])]=row

counts, checked_plans = {}, 0
for r in data['results']:
    work = root/r['artifact_dir']
    assert json.loads((work/'result.json').read_text())==r
    source = original[(r['archive_path'],r['archive_record_id'])]
    ir = json.loads((work/'input_ir.json').read_text())
    assert ir==source['ir']
    assert hashlib.sha256(json.dumps(ir,sort_keys=True).encode()).hexdigest()==r['frozen_ir_sha256']
    s = r['solver']
    if s:
        for label in ['stdout','stderr']:assert sha(work/f'{label}.txt')==s[f'{label}_sha256']
        domain=(work/'domain.pddl').read_text();problem=(work/'problem.pddl').read_text()
        assert hashlib.sha256((domain+'\0'+problem).encode()).hexdigest()==s['input_sha256']
        assert domain==source['domain_pddl']
        assert problem.replace('  (:metric minimize (total-time))\n','')==source['problem_pddl']
        parsed = _parse_plan((work/'stdout.txt').read_text())
        assert json.loads(json.dumps(parsed.plan if parsed else []))==s['plan']
    success = False
    if s and s['status']=='plan_returned':
        # Independent direct check of action coverage, duration, original edges,
        # and gold makespan. No use of the replay script's verdict helper.
        ex=gold_by_question(r['n'])[source['question']]
        graph=ex['graph'];mapping=graph.get('step_to_node') or {str(i+1):i for i in range(r['n'])}
        node_to_step={v:int(k) for k,v in mapping.items()}
        times={};good=True
        for start,name,duration in s['plan']:
            match=re.fullmatch(r'step([1-9][0-9]*)',name)
            assert match
            step=int(match.group(1))
            if step in times or str(step) not in mapping:good=False;break
            gold_d=graph['durations'][mapping[str(step)]]
            if not(math.isfinite(start) and math.isfinite(duration) and start>=0 and duration>0 and abs(duration-gold_d)<=1e-6):good=False
            times[step]=(start,start+duration)
        good = good and set(times)==set(range(1,r['n']+1))
        if good:
            good=all(times[node_to_step[b]][0]+1e-6>=times[node_to_step[a]][1] for a,b in graph['edges'])
        success=good and abs(max(t[1] for t in times.values())-source['gold_seconds'])<.5
        checked_plans+=1
        if r['variant']=='patched':
            # Every returned patched schedule also satisfies all frozen IR
            # duration and precedence constraints, without retiming.
            by_name={name:(start,d) for start,name,d in s['plan']}
            assert set(by_name)=={a['id'] for a in ir['actions']}
            assert all(abs(by_name[a['id']][1]-a['duration'])<=1e-6 for a in ir['actions'])
            assert all(by_name[e['after']][0]+1e-6>=sum(by_name[e['before']]) for e in ir['precedence'])
    assert bool(success)==r['verdict']['success'],r['key']
    counts[(r['variant'],r['source'])]=counts.get((r['variant'],r['source']),0)+int(success)
assert len(data['results'])==2500 and sum(r['solver'] is not None for r in data['results'])==2408
verification={'verified_record_conditions':2500,'verified_solver_bundles':2408,
              'independently_checked_returned_plans':checked_plans,
              'source_and_code_hashes_verified':len(data['sources'])+len(data['code_sha256']),
              'all_success_labels_agree':True,
              'success_counts':{f'{v}/{s}':n for (v,s),n in counts.items()}}
(artifact/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps(verification,indent=2))
