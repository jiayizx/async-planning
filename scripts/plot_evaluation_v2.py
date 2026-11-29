#!/usr/bin/env python3
"""Plot schedule-v2 scores and paired task-cluster confidence intervals."""
import csv
import json
import os
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR','/tmp/async-planning-mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'docs/evaluation_v2_2026-09-19.json').read_text())
assert data['metric_version']=='schedule-v2'
records=[r for r in data['records'] if r['condition']=='main']
sizes=sorted({r['n'] for r in records})
fig,ax=plt.subplots(figsize=(6.2,3.5))
table=[]
for method,color in [('Planner','#75828b'),('PDDL2.1','#db7b26'),('CP-SAT','#2476aa')]:
    lower=[];upper=[];ci_low=[];ci_high=[]
    for n in sizes:
        rows=[r for r in records if r['n']==n and r['method']==method]
        assert len(rows)==200
        lo=100*sum(r['success'] is True for r in rows)/len(rows)
        hi=lo+100*sum(r['success'] is None for r in rows)/len(rows)
        lower.append(lo);upper.append(hi)
        ci = data['summary']['main']['lower']['by_stratum'][str(n)][method]['ci95']
        ci_low.append(ci[0]);ci_high.append(ci[1])
        table.append({'method':method,'steps':n,'lower_percent':lo,'upper_percent':hi,'unscorable':sum(r['success'] is None for r in rows)})
    ax.plot(sizes,lower,color=color,marker='o',markersize=3,label=method,linewidth=1.5)
    ax.fill_between(sizes,ci_low,ci_high,color=color,alpha=.13)
    if lower!=upper:
        ax.fill_between(sizes,lower,upper,color=color,alpha=.22)
        ax.plot(sizes,upper,color=color,linestyle='--',linewidth=1)
ax.set(xlabel='Number of actions',ylabel='Common schedule success (%)',ylim=(0,103),xticks=sizes)
ax.spines[['right','top']].set_visible(False)
ax.grid(axis='y',alpha=.2)
ax.legend(frameon=False,loc='lower left')
fig.text(.5,.015,'Four-model means; shaded bands are task-cluster bootstrap 95% intervals.',ha='center',fontsize=8)
fig.tight_layout(rect=(0,.055,1,1))
for suffix in ['pdf','png']:
    fig.savefig(ROOT/f'docs/evaluation_v2_scaling.{suffix}',dpi=180)
with (ROOT/'docs/evaluation_v2_scaling.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=list(table[0]));writer.writeheader();writer.writerows(table)
print('Wrote docs/evaluation_v2_scaling.{pdf,png,csv}')
