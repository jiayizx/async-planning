"""Conservative, name-invariant diagnostics for the benchmark's PDDL subset.

This is not a general PDDL validator. Unsupported constructs, ambiguous producers,
missing mappings, and malformed files produce explicit unscorable diagnostics.
Only unconditional positive end effects establish completion dependencies. No
gold graph or duration is used to infer an action's identity or its semantics.
"""
from __future__ import annotations

import itertools
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path
from collections import defaultdict

from src.evaluation.task_graph import closure, number

MAPPING_MANIFEST = Path(__file__).resolve().parents[2] / 'data/evaluation/pddl_action_mappings_2026-09-20.json'


@lru_cache(maxsize=1)
def reviewed_mappings():
    return json.loads(MAPPING_MANIFEST.read_text()) if MAPPING_MANIFEST.exists() else {}


def parse_sexpr(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("missing_pddl")
    tokens = re.findall(r"\(|\)|[^\s()]+", re.sub(r";[^\n]*", "", text).lower())
    stack, roots = [], []
    for token in tokens:
        if token == "(":
            node = []
            (stack[-1] if stack else roots).append(node)
            stack.append(node)
        elif token == ")":
            if not stack:
                raise ValueError("unbalanced_pddl")
            stack.pop()
        elif stack:
            stack[-1].append(token)
        else:
            raise ValueError("text_outside_pddl")
    if stack or len(roots) != 1 or not roots[0] or roots[0][0] != "define":
        raise ValueError("unbalanced_or_invalid_pddl")
    return roots[0]


def typed_names(tokens):
    output, pending = {}, []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if not isinstance(token, str):
            raise ValueError("unsupported_type_expression")
        if token == "-":
            if not pending or i+1 == len(tokens) or not isinstance(tokens[i+1], str):
                raise ValueError("invalid_type_declaration")
            for name in pending:
                output[name] = tokens[i+1]
            pending = []
            i += 2
        else:
            pending.append(token)
            i += 1
    output.update({name: "object" for name in pending})
    return output


def literals(expr, phase=None, negative=False):
    if not isinstance(expr, list) or not expr:
        if expr == []:
            return []
        raise ValueError("invalid_expression")
    op = expr[0]
    if op == "and":
        return [lit for child in expr[1:] for lit in literals(child, phase, negative)]
    if op == "at" and len(expr) == 3 and expr[1] in {"start", "end"}:
        return literals(expr[2], expr[1], negative)
    if op == "over" and len(expr) == 3 and expr[1] == "all":
        return literals(expr[2], "all", negative)
    if op == "not" and len(expr) == 2:
        return literals(expr[1], phase, not negative)
    if op in {"or", "exists", "forall", "when", "imply", "increase", "decrease", "assign", "=", ">", "<", ">=", "<="}:
        raise ValueError("unsupported_expression:" + op)
    if any(not isinstance(x, str) for x in expr):
        raise ValueError("unsupported_nested_atom")
    return [(phase, negative, tuple(expr))]


def parse_domain(text):
    root = parse_sexpr(text)
    actions, constants, predicates = [], {}, {}
    for block in root[1:]:
        if not isinstance(block, list) or not block:
            continue
        if block[0] == ":constants":
            constants.update(typed_names(block[1:]))
        elif block[0] == ":predicates":
            for pred in block[1:]:
                predicates[pred[0]] = len(typed_names(pred[1:]))
        elif block[0] in {":derived", ":action", ":functions"}:
            raise ValueError("unsupported_domain_construct:" + block[0])
        elif block[0] == ":durative-action":
            if len(block[2:]) % 2:
                raise ValueError("invalid_action_fields")
            fields = dict(zip(block[2::2], block[3::2]))
            if not {":parameters", ":duration", ":condition", ":effect"} <= fields.keys():
                raise ValueError("missing_action_fields")
            duration = fields[":duration"]
            if not isinstance(duration, list) or len(duration) != 3 or duration[:2] != ["=", "?duration"]:
                raise ValueError("unsupported_duration")
            d = number(duration[2])
            if d <= 0:
                raise ValueError("nonpositive_duration")
            actions.append({"name": block[1], "parameters": typed_names(fields[":parameters"]),
                            "duration": d, "conditions": literals(fields[":condition"]),
                            "effects": literals(fields[":effect"])})
    if not actions or len({a["name"] for a in actions}) != len(actions):
        raise ValueError("missing_or_duplicate_actions")
    for action in actions:
        for _, _, atom in action["conditions"] + action["effects"]:
            if atom[0] not in predicates or len(atom)-1 != predicates[atom[0]]:
                raise ValueError("undeclared_predicate_or_wrong_arity")
    return actions, constants, predicates


def response_payloads(value):
    if isinstance(value, str):
        decoder = json.JSONDecoder()
        # Skip a reasoning preamble without greedily joining separate JSON blocks.
        for match in re.finditer(r"\{", value):
            try:
                parsed, _ = decoder.raw_decode(value[match.start():].replace("\\\n", ""))
            except ValueError:
                continue
            yield from response_payloads(parsed)
            return
    elif isinstance(value, dict):
        if "domain_pddl" in value:
            yield value
        responses = value.get("responses")
        if isinstance(responses, dict):
            yield from response_payloads(responses)
        elif isinstance(responses, list):
            for row in responses:
                yield from response_payloads(row)


def _canonical(text):
    return re.sub(r"\s+", "", re.sub(r";[^\n]*", "", text or "")).lower()


def recover_step_actions(record, n_steps):
    """Read matching saved payloads; reject stale retry mappings and conflicts."""
    domain = record.get("domain_pddl", "")
    problem = record.get("problem_pddl", "")
    names = re.findall(r"\(:durative-action\s+([^\s()]+)", re.sub(r";[^\n]*", "", domain or "").lower())
    known = set(names)
    candidates = []
    if record.get("step_actions"):
        candidates.append(record["step_actions"])
    values = [record.get("llm_response")]
    for msg in record.get("chat_history") or []:
        if isinstance(msg, dict) and msg.get("role") == "assistant":
            values.append(msg.get("content"))
    for value in values:
        for payload in response_payloads(value):
            if domain and _canonical(payload.get("domain_pddl")) != _canonical(domain):
                continue
            if problem and _canonical(payload.get("problem_pddl")) != _canonical(problem):
                continue
            if payload.get("step_actions"):
                candidates.append(payload["step_actions"])
    valid = set()
    for row in candidates:
        if not isinstance(row,list):
            continue
        if len(row)==n_steps and all(isinstance(v,str) and v.lower() in known for v in row) and len(set(row))==n_steps:
            valid.add(tuple(v.lower() for v in row))
            continue
        # Some responses place explanatory prose beside explicit "Step i: name"
        # entries. Use the explicit labels, never narrative order or gold text.
        indexed = {}
        for value in row:
            if not isinstance(value,str):
                continue
            match = re.match(r"\s*step\s+([0-9]+)\s*[:=-]\s*([\w-]+)\b",value,re.I)
            if match and match.group(2).lower() in known:
                key,name=int(match.group(1)),match.group(2).lower()
                if key in indexed and indexed[key]!=name:
                    indexed={};break
                indexed[key]=name
        if set(indexed)==set(range(1,n_steps+1)) and len(set(indexed.values()))==n_steps:
            valid.add(tuple(indexed[i] for i in range(1,n_steps+1)))
    if len(valid) > 1:
        return None, "conflicting_action_mappings"
    if valid:
        return list(next(iter(valid))), "saved_mapping"
    # An explicit step number in a schema name is independent of gold semantics.
    indexed = {}
    for name in names:
        m = re.fullmatch(r"(?:(?:do|execute|perform)[_-]?)?(?:step[_-]?|s)([0-9]+)(?:[_-].*)?", name)
        if m:
            key = int(m.group(1))
            if key in indexed:
                return None, "ambiguous_schema_identifiers"
            indexed[key] = name
    if set(indexed) == set(range(1,n_steps+1)):
        return [indexed[i] for i in range(1,n_steps+1)], "schema_identifiers"
    # Dedicated singleton parameter types or explicit step constants in end
    # effects identify a schema without relying on a solver's chosen binding.
    try:
        actions,constants,_=parse_domain(domain)
        prob=parse_sexpr(problem)
        blocks={b[0]:b[1:] for b in prob[1:] if isinstance(b,list) and b}
        objects={**constants,**typed_names(blocks.get(':objects',[]))}
        initial = {atom for expr in blocks.get(':init', [])
                   for _, neg, atom in literals(expr) if not neg}
        mutable = {atom[0] for a in actions for _, _, atom in a['effects']}
        bound={}
        for action in actions:
            step_objects=set()
            for _,neg,atom in action['effects']:
                if not neg:
                    step_objects.update(x for x in atom[1:] if re.fullmatch(r'step[_-]?[0-9]+',x))
                    # An explicit indexed completion label is recorded evidence,
                    # unlike an arbitrary action's position or its duration.
                    if len(atom) == 1:
                        label = re.fullmatch(r'(?:s|step)[_-]?([0-9]+)[_-](?:done|finished|complete|completed)', atom[0])
                        reverse = re.fullmatch(r'(?:done|finished|complete|completed)[_-]step[_-]?([0-9]+)', atom[0])
                        if label or reverse:
                            step_objects.add('step' + (label or reverse).group(1))
            for parameter, typ in action['parameters'].items():
                candidates=[o for o,t in objects.items() if t==typ or typ=='object']
                for _, neg, atom in action['conditions']:
                    if not neg and len(atom) == 2 and atom[1] == parameter and atom[0] not in mutable:
                        candidates = [o for o in candidates if (atom[0], o) in initial]
                if len(candidates)==1 and re.fullmatch(r'step[_-]?[0-9]+',candidates[0]):
                    step_objects.add(candidates[0])
            if len(step_objects)!=1:
                continue
            key=int(re.search(r'[0-9]+',next(iter(step_objects))).group())
            if key in bound and bound[key]!=action['name']:
                return None,'ambiguous_schema_bindings'
            bound[key]=action['name']
        if set(bound)==set(range(1,n_steps+1)):
            return [bound[i] for i in range(1,n_steps+1)],'explicit_schema_bindings'
    except (ValueError,TypeError,KeyError,IndexError):
        pass
    if isinstance(record.get('question'), str) and isinstance(domain, str):
        key = hashlib.sha256(record['question'].encode()).hexdigest() + ':' + hashlib.sha256(domain.encode()).hexdigest()
        reviewed = reviewed_mappings().get(key, {}).get('step_actions')
        if reviewed and len(reviewed) == n_steps and len(set(reviewed)) == n_steps and set(reviewed) <= known:
            return reviewed, 'reviewed_semantic_mapping'
    return None, "missing_action_mapping"


def project_pddl(record, n_steps):
    result = {"parse_status": "unavailable", "mapping_status": None, "dependency_status": "unavailable",
              "goal_status": "unavailable", "durations": None, "edges": None,
              "goal_steps": None, "action_count": None, "step_actions": None}
    try:
        actions, constants, predicates = parse_domain(record.get("domain_pddl"))
        problem = parse_sexpr(record.get("problem_pddl"))
        result.update(parse_status="ok", action_count=len(actions))
        mapping, status = recover_step_actions(record, n_steps)
        result.update(mapping_status=status, step_actions=mapping)
        if mapping is None:
            return result
        index = {name:i+1 for i,name in enumerate(mapping)}
        if any(a["name"] not in index for a in actions) or set(index) != {a["name"] for a in actions}:
            result["mapping_status"] = "action_set_mismatch"
            return result
        durations = {index[a["name"]]:a["duration"] for a in actions}
        result["durations"] = durations
        blocks = {b[0]:b[1:] for b in problem[1:] if isinstance(b,list) and b}
        objects = {**constants, **typed_names(blocks.get(":objects", []))}
        initial = literals(["and", *blocks.get(":init", [])])
        goals = literals(blocks.get(":goal", [[]])[0])
        if any(neg for _,neg,_ in initial+goals):
            raise ValueError("unsupported_negative_init_or_goal")
        initial = {atom for _,_,atom in initial}
        for atom in list(initial)+[a for _,_,a in goals]:
            if atom[0] not in predicates or predicates[atom[0]] != len(atom)-1:
                raise ValueError("undeclared_problem_predicate_or_wrong_arity")
        grounded = []
        for action in actions:
            if any(neg or phase not in {"start", "all"} for phase,neg,_ in action["conditions"]):
                raise ValueError("unsupported_condition_timing_or_negation")
            domains = [[o for o,t in objects.items() if t == typ or typ == "object"] for typ in action["parameters"].values()]
            if domains and any(not d for d in domains):
                raise ValueError("empty_parameter_domain")
            count = 1
            for domain in domains:
                count *= len(domain)
            if count > 20000 or len(grounded)+count > 100000:
                raise ValueError("grounding_limit")
            for values in itertools.product(*domains):
                env = dict(zip(action["parameters"], values))
                def bind(atom):
                    bound = tuple(env.get(x,x) for x in atom)
                    if any(x.startswith("?") for x in bound):
                        raise ValueError("unbound_variable")
                    if any(x not in objects for x in bound[1:]):
                        raise ValueError("undeclared_object")
                    return bound
                grounded.append((index[action["name"]],
                    {bind(atom) for _,_,atom in action["conditions"]},
                    {bind(atom) for phase,neg,atom in action["effects"] if phase == "end" and not neg},
                    {bind(atom) for _,neg,atom in action["effects"] if neg},
                    {bind(atom) for phase,neg,atom in action["effects"] if phase != "end" and not neg}))
        producers, deleted, early = defaultdict(set), set(), set()
        for step,conditions,effects,neg,start in grounded:
            deleted.update(neg)
            early.update(start)
            for atom in effects:
                producers[atom].add(step)
        edges, dep_errors = set(), set()
        per_schema = defaultdict(set)
        for step,conditions,effects,neg,start in grounded:
            deps = set()
            for atom in conditions:
                if atom in initial:
                    # A consumed initial token can encode shared resources; only
                    # ignore it when the same action consumes its own gate.
                    if atom in deleted and atom not in neg:
                        dep_errors.add("shared_mutable_initial_fact")
                    continue
                if atom in early or atom in deleted:
                    dep_errors.add("nonmonotone_or_early_dependency")
                elif len(producers[atom]) != 1:
                    dep_errors.add("ambiguous_or_unreachable_precondition")
                else:
                    deps.add(next(iter(producers[atom])))
            per_schema[step].add(tuple(sorted(deps)))
        for step, variants in per_schema.items():
            if len(variants) != 1:
                dep_errors.add("binding_dependent_precedence")
            else:
                edges.update((p,step) for p in next(iter(variants)))
        if dep_errors:
            result["dependency_status"] = ";".join(sorted(dep_errors))
        else:
            try:
                reach = closure(durations, edges)
                result.update(edges=edges, dependency_status="ok")
            except ValueError:
                result["dependency_status"] = "cyclic_precedence"
        required, goal_errors = set(), set()
        for _,_,atom in goals:
            if atom in initial and atom not in deleted:
                continue
            if atom in deleted or atom in early:
                goal_errors.add("nonmonotone_or_early_goal")
            elif len(producers[atom]) != 1:
                goal_errors.add("ambiguous_or_unreachable_goal_producer")
            else:
                required.update(producers[atom])
        if goal_errors:
            result["goal_status"] = ";".join(sorted(goal_errors))
        elif result["edges"] is None:
            result["goal_status"] = "unresolved_goal_ancestors"
        else:
            required.update(a for a,b in reach if b in set(required))
            result.update(goal_steps=required, goal_status="ok")
    except (ValueError, TypeError, KeyError, IndexError) as exc:
        if result["parse_status"] != "ok":
            result["parse_status"] = str(exc)
        else:
            result["dependency_status"] = str(exc)
            result["goal_status"] = str(exc)
    return result
