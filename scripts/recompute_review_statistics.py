#!/usr/bin/env python3
"""Regrade saved review results and bootstrap tasks, retaining model/method pairs.

Run with ``venv/bin/python scripts/recompute_review_statistics.py``. No model or
solver calls are made. This preserves the manuscript's existing evaluators; it
does not establish equivalence between graph matching and schedule validation.
Intervals describe task sampling conditional on the fixed models, prompts,
budgets, and validators, not model sampling or repeated-generation variability.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_planner import RUN_TEMPLATE, gold_by_question, load_json_stream
from scripts.build_planner_table import SIZES, SOURCES
from scripts.recompute_plan_accuracy import (
    MODELS, _cpsat_direct_step_actions, _pddl_direct_step_actions,
)
from scripts.audit_strong_model import PLANNER_DIR, CPSAT_DIR, PDDL_DIR
from src.evaluation.planner_schedule import grade_plan
from src.evaluation.plan_validity import check_plan_validity

METHODS = ["Planner", "PDDL2.1", "CP-SAT"]
PROVENANCE = {}
REPLICATES = 10000
SEED = 42


def read(path, key):
    path = ROOT / path
    records = load_json_stream(path)
    indexed = {r[key]: r for r in records}
    assert len(records) == len(indexed), f"Duplicate task in {path}"
    PROVENANCE[str(path.relative_to(ROOT))] = {
        "records": len(records), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    return indexed


def judge(record, example, method):
    graph = example["graph"]
    if method == "Planner":
        return grade_plan(record.get("planner_json"), record.get("gold_seconds"), graph)["plan_correct"]
    if not record.get("correct") or not record.get("plan"):
        return False
    fn = _cpsat_direct_step_actions if method == "CP-SAT" else _pddl_direct_step_actions
    return check_plan_validity(record["plan"], graph, step_actions=fn(record, graph))[0]


def async_results(strong=False):
    strata = {}
    sizes = [10, 30, 50, 70, 100] if strong else SIZES
    for n in sizes:
        gold = gold_by_question(n)
        assert len(gold) == 50
        by_model = []
        for idx, model in enumerate(["Sol"] if strong else MODELS.values()):
            if strong:
                paths = [PLANNER_DIR.format(n=n), PDDL_DIR.format(n=n), CPSAT_DIR.format(n=n)]
            else:
                _, root, planner_dir, _, _ = SOURCES[idx]
                suffix = f"nodes{n}_n50_s42_nlrewrite_openrouter-gemini-3-flash"
                paths = [f"{root}/{planner_dir}/{RUN_TEMPLATE.format(n=n)}",
                         f"results/gen-data/pddl_formalizer/{model}/{suffix}",
                         f"results/gen-data/cpsat_formalizer/{model}/{suffix}"]
            columns = []
            for method, path in zip(METHODS, paths):
                records = read(f"{path}/full_results.jsonl", "question")
                assert records.keys() == gold.keys(), f"Task mismatch: {path}"
                columns.append([judge(records[q], ex, method) for q, ex in gold.items()])
            by_model.append(np.array(columns).T)
        strata[str(n)] = np.stack(by_model, axis=1).astype(float)
    return strata


def robo_results(online=False):
    name = "robo_async_online" if online else "robo_async_challenge"
    models = list(MODELS.values())
    models[0] = "gemini-3-flash" if online else "openrouter_gemini-3-flash"
    methods = METHODS + (["State-aware repair"] if online else [])
    method_dirs = ["planner", "formalizer", "cpsat_formalizer"] + (["state_aware_cpsat_repair"] if online else [])
    task_ids = None
    difficulty = {}
    columns = []
    for i, model in enumerate(models):
        scores = []
        for method in method_dirs:
            use_rerun = method == "planner" and (i == 2 or (not online and i == 1))
            root = f"results/{name}" + ("-matched-budget" if use_rerun else "")
            path = f"{root}/{method}/{model}/explicit/full_results.jsonl"
            records = read(path, "id")
            if task_ids is None:
                task_ids = sorted(records)
                difficulty = {k: r["difficulty"] for k, r in records.items()}
            assert set(records) == set(task_ids) and len(records) == 140, path
            assert all(records[k]["difficulty"] == difficulty[k] for k in task_ids), path
            scores.append([bool(records[k]["success"]) for k in task_ids])
        columns.append(np.array(scores).T)
    array = np.stack(columns, axis=1).astype(float)
    # Offline "difficulty" only distinguishes easy/medium/hard; task IDs carry
    # the five hard constraint splits used by the manuscript.
    split = {k: re.split(r"_\d+_", k, maxsplit=1)[0] for k in task_ids}
    strata = {d: array[[split[k] == d for k in task_ids]] for d in sorted(set(split.values()))}
    assert len(strata) == 7 and all(len(a) == 20 for a in strata.values())
    return strata, methods


def estimate(point, samples):
    low, high = np.quantile(samples * 100, [0.025, 0.975])
    return {"estimate": float(point * 100), "ci95": [float(low), float(high)],
            "se": float(np.std(samples * 100, ddof=1))}


def summarize(strata, methods):
    rng = np.random.default_rng(SEED)
    boot = []
    points = []
    splits = {}
    for label, values in strata.items():
        # Average fixed models within a task; all models/methods stay paired.
        tasks = values.mean(axis=1)
        sampled = tasks[rng.integers(0, len(tasks), size=(REPLICATES, len(tasks)))].mean(axis=1)
        point = tasks.mean(axis=0)
        points.append(point)
        boot.append(sampled)
        splits[label] = {m: estimate(point[j], sampled[:, j]) for j, m in enumerate(methods)}
    # All strata in each benchmark have the same size, as in the main tables.
    point = np.mean(points, axis=0)
    samples = np.mean(boot, axis=0)
    differences = {}
    for a, b in [(2, 1), (2, 0), (1, 0)] + ([(3, 2)] if len(methods) == 4 else []):
        differences[f"{methods[a]} - {methods[b]}"] = estimate(point[a] - point[b], samples[:, a] - samples[:, b])
    return {"task_clusters": sum(len(v) for v in strata.values()),
            "models": next(iter(strata.values())).shape[1],
            "aggregate": {m: estimate(point[j], samples[:, j]) for j, m in enumerate(methods)},
            "differences": differences, "by_stratum": splits,
            "by_model": {m: (np.concatenate(list(strata.values())).mean(axis=0)[:, j] * 100).tolist()
                         for j, m in enumerate(methods)}}


def main():
    main_async = async_results()
    robo, robo_methods = robo_results()
    online, online_methods = robo_results(online=True)
    result = {"seed": SEED, "replicates": REPLICATES,
              "method": "Percentile task-cluster bootstrap stratified by size/split; models fixed",
              "AsyncPlan-XXL": summarize(main_async, METHODS),
              "AsyncPlan-XXL five-size baseline": summarize({str(n): main_async[str(n)] for n in [10,30,50,70,100]}, METHODS),
              "Strong model": summarize(async_results(strong=True), METHODS),
              "Robo Challenge": summarize(robo, robo_methods),
              "Online Robo Challenge": summarize(online, online_methods),
              "sources": PROVENANCE}
    result["code_sha256"] = {
        name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        for name in ["scripts/recompute_review_statistics.py", "scripts/audit_planner.py",
                     "scripts/build_planner_table.py", "scripts/recompute_plan_accuracy.py",
                     "scripts/audit_strong_model.py", "src/evaluation/planner_schedule.py",
                     "src/evaluation/plan_validity.py", "src/method/nl_to_pddl.py"]
    }
    output = ROOT / "docs/review_statistics_2026-09-19.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    for name, entry in result.items():
        if isinstance(entry, dict) and "aggregate" in entry:
            print(name)
            for section in ["aggregate", "differences"]:
                for method, s in entry[section].items():
                    print(f"  {method}: {s['estimate']:.3f} [{s['ci95'][0]:.3f}, {s['ci95'][1]:.3f}], SE {s['se']:.3f}")
    print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
