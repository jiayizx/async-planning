#!/usr/bin/env python3
"""Regrade archived few-shot conditions with the common schedule validator."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.audit_evaluation_v2 import grade_formalizer
from scripts.audit_planner import load_json_stream, gold_by_question
from src.evaluation.pddl_structure import MAPPING_MANIFEST


def main():
    rows, sources, summary = [], {}, {}
    for model in ['gemini-3-flash','openai_gpt-5-mini','deepseek_deepseek-v4-flash']:
        for n in [10,50,100]:
            gold = gold_by_question(n)
            for shot in [0,1,2]:
                directory = 'formalizer-rerun' if shot == 0 else 'formalizer-fewshot'
                suffix = '' if shot == 0 else f'_{shot}shot'
                path = ROOT/f'results/gen-data/{directory}/formalizer/{model}/nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash{suffix}/full_results.jsonl'
                data = load_json_stream(path)
                assert len(data) == 50 and {r['question'] for r in data} == set(gold)
                sources[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
                results = []
                for r in data:
                    verdict = grade_formalizer(r, gold[r['question']], 'PDDL2.1', n)
                    results.append(verdict['success'])
                    rows.append({'model':model,'n':n,'shots':shot,
                                 'question_sha256':hashlib.sha256(r['question'].encode()).hexdigest(),
                                 'success':verdict['success'],'error':verdict.get('error')})
                low = 100 * sum(r is True for r in results)/50
                unknown = sum(r is None for r in results)
                summary[f'{model}/{n}/{shot}'] = {'lower':low,'upper':low+2*unknown,'unscorable':unknown}
    output = ROOT/'docs/fewshot_evaluation_v2_2026-09-19.json'
    sources[str(MAPPING_MANIFEST.relative_to(ROOT))] = hashlib.sha256(MAPPING_MANIFEST.read_bytes()).hexdigest()
    code=[Path(__file__).resolve(),ROOT/'scripts/audit_evaluation_v2.py',ROOT/'src/evaluation/task_graph.py',ROOT/'src/evaluation/pddl_structure.py']
    output.write_text(json.dumps({'metric_version':'schedule-v2','summary':summary,'records':rows,'sources':sources,
                                 'code_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in code}},indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__ == '__main__':
    main()
