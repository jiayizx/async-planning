#!/usr/bin/env python3
"""Propose action->step mappings for records the evaluator leaves unscorable.

The evaluator is name-invariant: when a model names its durative-actions
semantically instead of binding them to stepN objects, it reports
missing_action_mapping and leaves the record unscored, which is why several
reported cells carry bounds instead of a value. This script proposes the
missing mappings so a human can review them; it writes a review file, never
the manifest.

Method. Each gold step description and each action name is reduced to content
words, and steps are assigned to actions greedily by overlap. File order is
deliberately not used: the benchmark lists gold steps in shuffled order while
models tend to write actions in logical order, so the k-th action is usually
not step k.

Calibration. Run against the 87 entries already in the manifest, the proposal
reproduces the reviewed mapping exactly for 81. Every one of the 6 misses left
at least one step unassigned, while all 81 records whose steps were fully
assigned were correct. Entries are therefore split into 'clean' (every step
assigned, every step sharing a content word with its action, no ties at the
top score) and 'review'. Clean is an aid to reviewing, not a substitute:
0 errors in 81 bounds the error rate at roughly 3.6% at 95%.

No model or solver is called.
"""
import glob, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.audit_planner import load_json_stream

MANIFEST = ROOT / 'data/evaluation/pddl_action_mappings_2026-09-19.json'
SCORING = 'docs/optic_pddl_replay_2026-09-19/scoring.json'
OUT = ROOT / 'docs/action_mapping_proposals_2026-09-20.json'
STOP = {'a','an','the','to','and','of','for','your','you','with','on','in','at',
        'from','it','that','this','is','be'}

def tokens(s):
    return {w for w in re.findall(r'[a-z]+', s.lower()) if w not in STOP and len(w) > 2}

def gold_steps(question):
    return [(int(m.group(1)), m.group(2).strip())
            for m in re.finditer(r'Step\s+(\d+)\.\s*(.+?)\s*\(([^)]*)\)', question or '')]

def propose(steps, actions):
    """Greedy overlap assignment plus the three signals used for triage."""
    scored = [(len(tokens(a) & tokens(d)), i, a) for i, d in steps for a in actions]
    pairs, free = {}, list(actions)
    for score, i, a in sorted(scored, key=lambda x: (-x[0], x[1], x[2])):
        if score == 0 or i in pairs or a not in free:
            continue
        pairs[i] = a
        free.remove(a)
    ranked = {i: sorted(((len(tokens(a) & tokens(d)), a) for a in actions), reverse=True)
              for i, d in steps}
    unassigned = [i for i, _ in steps if pairs.get(i) is None]
    zero = [i for i, _ in steps if ranked[i] and ranked[i][0][0] == 0]
    ties = [i for i, _ in steps
            if len(ranked[i]) > 1 and ranked[i][0][0] == ranked[i][1][0] > 0]
    return [pairs.get(i) for i, _ in steps], unassigned, zero, ties

def main():
    scoring = json.load(open(glob.glob(str(ROOT / SCORING))[0]))
    todo = [r for r in scoring['records'] if r.get('anytime_incumbent', {}).get('success') is None]
    existing = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    out, clean = {}, 0
    for r in todo:
        path, index = r['key'].rsplit('#', 1)
        rec = load_json_stream(ROOT / path)[int(index)]
        question, domain = rec.get('question') or '', rec.get('domain_pddl') or ''
        steps = gold_steps(question)
        actions = re.findall(r':durative-action\s+([^\s()]+)', domain.lower())
        mapping, unassigned, zero, ties = propose(steps, actions)
        is_clean = not unassigned and not zero and not ties and len(actions) == len(steps)
        clean += is_clean
        key = hashlib.sha256(question.encode()).hexdigest() + ':' + hashlib.sha256(domain.encode()).hexdigest()
        out[key] = {
            "_record": r['key'], "_group": r.get('group'), "_model": r.get('model'), "_n": r.get('n'),
            "_error": r['anytime_incumbent'].get('error'),
            "_status": "clean" if is_clean else "review",
            "_already_in_manifest": key in existing,
            "_n_steps": len(steps), "_n_actions": len(actions),
            "_unassigned_steps": unassigned, "_no_overlap_steps": zero, "_tied_steps": ties,
            "step_actions": mapping if is_clean else None,
            "evidence": [{"step": i, "description": d, "schema": m}
                         for (i, d), m in zip(steps, mapping)],
        }
    OUT.write_text(json.dumps(out, indent=1) + '\n')
    print(f"records needing a mapping : {len(todo)}")
    print(f"  clean  (confirm)        : {clean}")
    print(f"  review (decide)         : {len(todo) - clean}")
    print(f"written to {OUT.relative_to(ROOT)}")

if __name__ == '__main__':
    main()
