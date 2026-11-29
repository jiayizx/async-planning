#!/usr/bin/env python3
"""Identify consumed historical solver feedback, without any API/solver calls.

Assistant turns alone can include few-shot demonstrations. A terminal error
message not followed by a model response is not counted as consumed feedback.
These counts locate trajectories to audit; they do not count fresh model calls.
"""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.audit_planner import load_json_stream


def classify(text):
    if text.startswith('Your PDDL was syntactically valid'):
        return 'makespan_feedback'
    if not text.startswith('The PDDL you generated caused the following error'):
        return None
    lower = text.lower()
    if any(s in lower for s in ['container creation failed', 'failed to find loop device', 'apptainer', 'fatal:']):
        return 'infrastructure_error_feedback'
    if 'empty solver output' in lower:
        return 'empty_output_feedback'
    if any(s in lower for s in ['malformed temporal', 'invalid temporal plan', '-2147483.00-647']):
        return 'numeric_output_feedback'
    if any(s in lower for s in ['could not parse', 'failed to parse', 'json object matching the schema', 'not valid json']):
        return 'response_parse_feedback'
    return 'other_solver_or_parse_feedback'


def main():
    inventory_path = ROOT/'docs/pddl_replay_inventory_2026-09-19.json'
    inventory = json.loads(inventory_path.read_text())
    sources = defaultdict(list)
    for item in inventory['records']:
        if item['group'] != 'robo_online':
            source, index = item['key'].rsplit('#', 1)
            sources[source].append((item, int(index)))
    records, summary = [], defaultdict(Counter)
    for source, items in sources.items():
        path = ROOT/source
        assert hashlib.sha256(path.read_bytes()).hexdigest() == inventory['sources'][source]
        rows = load_json_stream(path)
        for item, index in items:
            history = rows[index].get('chat_history') or []
            last_assistant = max((i for i, m in enumerate(history) if m.get('role') == 'assistant'), default=-1)
            messages = []
            for i, message in enumerate(history):
                if message.get('role') != 'user' or not isinstance(message.get('content'), str):
                    continue
                category = classify(message['content'])
                if category:
                    messages.append({'index': i, 'category': category, 'consumed': i < last_assistant,
                                     'sha256': hashlib.sha256(message['content'].encode()).hexdigest()})
            consumed = [m for m in messages if m['consumed']]
            counts = summary[item['group']]
            counts['records'] += 1
            counts['records_with_saved_history'] += bool(history)
            counts['records_with_consumed_feedback'] += bool(consumed)
            counts['consumed_feedback_messages'] += len(consumed)
            counts['unconsumed_terminal_feedback_messages'] += sum(not m['consumed'] for m in messages)
            for category in set(m['category'] for m in consumed):
                counts['records/' + category] += 1
            for m in consumed:
                counts['messages/' + m['category']] += 1
            records.append({'group': item['group'], 'key': item['key'], 'messages': messages})
    output = {'version': 'archived-pddl-feedback-scope-v1', 'model_api_calls': 0, 'solver_calls': 0,
              'inventory_sha256': hashlib.sha256(inventory_path.read_bytes()).hexdigest(),
              'summary': {k: dict(v) for k, v in summary.items()}, 'records': records,
              'notes': ['Only recognized actual retry templates followed by an assistant response are counted.',
                        'Few-shot examples and unconsumed terminal error messages are excluded.',
                        'Absent saved histories do not prove the absence of earlier repair attempts.',
                        'A changed feedback message may change a later prediction; exact fresh-call counts still require replaying earlier attempts.']}
    out = ROOT/'docs/optic_pddl_replay_2026-09-19/feedback_scope.json'
    out.write_text(json.dumps(output, indent=2)+'\n')
    print(json.dumps(output['summary'], indent=2))


if __name__ == '__main__':
    main()
