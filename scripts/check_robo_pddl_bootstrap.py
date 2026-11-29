#!/usr/bin/env python3
"""Independently verify the paired Robo PDDL bootstrap from frozen outcomes."""
from pathlib import Path
import hashlib,json
import numpy as np
root=Path(__file__).resolve().parents[1]
paths={'original_records':'docs/robo_offline_audit_2026-09-19.json','repaired_records':'docs/optic_pddl_replay_2026-09-19/scoring.json','original_summary':'docs/paper_evaluation_stats_2026-09-19.json','paper_summary':'docs/pddl_replay_paper_2026-09-19.json'}
loaded={k:json.loads((root/p).read_text()) for k,p in paths.items()}
old=[r for r in loaded['original_records']['records'] if r['method']=='PDDL2.1']
new=[r for r in loaded['repaired_records']['records'] if r['group']=='robo_offline']
prior={(r['id'],r['model']):r for r in old}
after={(r['record_id'],r['model']):r for r in new}
assert prior.keys()==after.keys() and len(prior)==560
changes=[{'task_id':k[0],'model':k[1],'before':prior[k]['corrected_success'],'after':after[k]['anytime_incumbent']['success']} for k in sorted(prior) if prior[k]['corrected_success'] != after[k]['anytime_incumbent']['success']]
models=sorted({r['model'] for r in old})
rng=np.random.default_rng(42)
points=[]; draws=[]
for split in sorted({r['split'] for r in old}):
 ids=sorted({r['id'] for r in old if r['split']==split})
 assert len(ids)==20
 array=np.array([[[prior[i,m]['corrected_success'],after[i,m]['anytime_incumbent']['success']] for m in models] for i in ids],dtype=float)
 tasks=array.mean(axis=1)
 sampled=tasks[rng.integers(0,len(tasks),(10000,len(tasks)))].mean(axis=1)
 points.append(tasks.mean(axis=0));draws.append(sampled)
point=100*np.mean(points,axis=0); samples=100*np.mean(draws,axis=0)
results={name:{'estimate':float(point[i]),'ci95':np.quantile(samples[:,i],[.025,.975]).tolist(),'se':float(samples[:,i].std(ddof=1))} for i,name in enumerate(['original','repaired'])}
expected=[loaded['original_summary']['offline']['aggregate']['PDDL2.1'],loaded['paper_summary']['robo_primary_statistics']['aggregate']['PDDL2.1']]
for result,ref in zip(results.values(),expected):
 for key in ['estimate','ci95','se']: assert np.allclose(result[key],ref[key],atol=1e-10,rtol=0), (key,result,ref)
assert len(changes)==1 and changes[0]['before'] is False and changes[0]['after'] is True
report={'independent_recomputation_passed':True,'seed':42,'replicates':10000,'sampling_unit':'task, stratified by seven splits; four models and both conditions paired','results':results,'changed_records':changes,'source_sha256':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths.values()},'model_api_calls':0,'solver_calls':0}
(root/'docs/robo_pddl_bootstrap_check_2026-09-19.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='source_sha256'},indent=2))
