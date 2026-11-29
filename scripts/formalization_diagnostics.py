#!/usr/bin/env python3
"""Post-hoc diagnostics for synthetic formalization outputs.

Computes structural quality metrics from generated PDDL or CP-SAT schedule JSON:
  - dependency-edge precision / recall / F1
  - goal completeness (or schedule coverage completeness for CP-SAT)
  - action-count match
  - duration exact match
  - missing / extra action rate

The script is designed to work on existing result directories containing
`full_results.jsonl` produced by:
  - src.experiments.run_formalizer
  - src.experiments.run_cpsat_formalizer
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation.pddl_structure import project_pddl
from src.evaluation.task_graph import closure, gold_graph, graph_scores, parse_graph


def load_json_stream(path: Path) -> list[dict[str, Any]]:
    text = path.read_text(encoding="utf-8")
    decoder = json.JSONDecoder()
    idx = 0
    records = []
    n = len(text)
    while idx < n:
        while idx < n and text[idx].isspace():
            idx += 1
        if idx >= n:
            break
        obj, end = decoder.raw_decode(text, idx)
        records.append(obj)
        idx = end
    return records


def normalize_step_graph(graph: dict[str, Any]) -> tuple[set[tuple[int, int]], dict[int, int]]:
    durations = graph["durations"]
    raw_step_to_node = graph.get("step_to_node") or {str(i + 1): i for i in range(len(durations))}
    step_to_node = {int(step): int(node) for step, node in raw_step_to_node.items()}
    node_to_step = {node: step for step, node in step_to_node.items()}
    edges = {(node_to_step[int(u)], node_to_step[int(v)]) for u, v in graph["edges"]}
    durations_by_step = {step: int(durations[node]) for step, node in step_to_node.items()}
    return edges, durations_by_step


def infer_method_label(result_path: Path, record: dict[str, Any]) -> str:
    parts = set(result_path.parts)
    # Matches baselines, baselines_add and the matched-budget re-run directories.
    if any(p == "baselines_add" or p == "baselines" or p.startswith("baselines-") for p in parts):
        return "Planner"
    if "schedule_json" in record or "cpsat_formalizer" in parts:
        return "CP-SAT Formalizer"
    if "formalizer_plus" in parts:
        return "Formalizer+"
    return "Formalizer"


def infer_model_label(result_path: Path) -> str:
    for part in result_path.parts[::-1]:
        # Skip the result filename, the per-size directory, and the decoding-mode
        # directory: without this every run collapses onto one "full_results.jsonl"
        # key and the per-model breakdown is lost.
        if part.endswith(".jsonl") or part.startswith("nodes") or part in {"pddl", "schedules"}:
            continue
        if part.startswith("cot") or part.startswith("no_cot") or part == "nocot":
            continue
        if part in {
            "formalizer_origin_add",
            "formalizer",
            "formalizer_plus",
            "cpsat_formalizer",
            "results",
            "gen-data-modified",
            "gen-data",
            "baselines",
            "baselines-matched-budget",
            "explicit",
        }:
            continue
        return part
    return "unknown"


def infer_data_path(result_dir: Path, data_dir: Path) -> Path | None:
    stem = result_dir.name
    if (
        (stem in {"cot", "nocot", "no_cot", "pddl", "schedules"})
        or stem.startswith("cot_")
        or stem.startswith("no_cot_")
    ) and result_dir.parent != result_dir:
        stem = result_dir.parent.name
    candidate = data_dir / f"{stem}.json"
    if candidate.exists():
        return candidate
    matches = list(data_dir.rglob(f"{stem}.json"))
    return matches[0] if matches else None


def has_formal_representation(record: dict[str, Any]) -> bool:
    return bool(
        record.get("domain_pddl")
        or record.get("problem_pddl")
        or record.get("schedule_json")
        or record.get("planner_json") is not None
        or record.get("structured_output")
    )


def compute_overlap_metrics(gold: set[Any], pred: set[Any]) -> dict[str, float]:
    intersection = len(gold & pred)
    precision = intersection / len(pred) if pred else 0.0
    recall = intersection / len(gold) if gold else 0.0
    f1 = 0.0 if precision + recall == 0 else (2 * precision * recall) / (precision + recall)
    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "intersection": intersection,
        "gold_count": len(gold),
        "pred_count": len(pred),
    }


def compute_pddl_diagnostics(record: dict[str, Any], gold_example: dict[str, Any]) -> dict[str, Any]:
    gold = gold_example["graph"]
    gd, ge = gold_graph(gold)
    projection = project_pddl(record, len(gd))
    keys = ["dep_precision", "dep_recall", "dep_f1", "goal_completeness",
            "action_count_match", "duration_match", "missing_action_rate",
            "extra_action_rate", "invalid_dependency_ref_rate", "correct",
            "taxonomy_missing_dependency", "taxonomy_incomplete_goal",
            "taxonomy_predicate_binding_error", "taxonomy_action_effect_mismatch",
            "taxonomy_wrong_duration", "taxonomy_syntax_solver_error"]
    result = {key: None for key in keys}
    result.update(n_steps=len(gd), diagnostic_status={k:v for k,v in projection.items() if k.endswith("status")})
    if projection["action_count"] is not None:
        result["action_count_match"] = int(projection["action_count"] == len(gd))
    durations = projection["durations"]
    edges = projection["edges"]
    if durations is not None:
        result["duration_match"] = sum(abs(durations.get(i, float("inf"))-d) <= 1e-6 for i,d in gd.items()) / len(gd)
        result["taxonomy_wrong_duration"] = int(result["duration_match"] < 1)
        result["missing_action_rate"] = len(set(gd)-set(durations))/len(gd)
        result["extra_action_rate"] = len(set(durations)-set(gd))/len(durations)
    if edges is not None:
        pred, target = closure(durations, edges), closure(gd, ge)
        overlap = compute_overlap_metrics(target, pred)
        for key in ["precision", "recall", "f1"]:
            result["dep_"+key] = overlap[key]
        result["taxonomy_missing_dependency"] = int(not target <= pred)
    if projection["goal_steps"] is not None:
        result["goal_completeness"] = len(projection["goal_steps"] & set(gd))/len(gd)
        result["taxonomy_incomplete_goal"] = int(result["goal_completeness"] < 1)
    return result


def _json_diagnostics(spec, gold_example):
    gd, ge = gold_graph(gold_example["graph"])
    keys = ["dep_precision", "dep_recall", "dep_f1", "goal_completeness", "action_count_match",
            "duration_match", "missing_action_rate", "extra_action_rate", "invalid_dependency_ref_rate", "correct",
            "taxonomy_missing_dependency", "taxonomy_incomplete_goal", "taxonomy_predicate_binding_error",
            "taxonomy_action_effect_mismatch", "taxonomy_wrong_duration", "taxonomy_syntax_solver_error"]
    result = {k: None for k in keys}
    result["n_steps"] = len(gd)
    try:
        durations, edges = parse_graph(spec)
        scores = graph_scores(durations, edges, gold_example["graph"])
        result.update({k:scores[k] for k in ["dep_precision", "dep_recall", "duration_match", "action_count_match"]})
        p, r = scores["dep_precision"], scores["dep_recall"]
        result.update(dep_f1=2*p*r/(p+r) if p+r else 0.0,
                      goal_completeness=len(set(durations)&set(gd))/len(gd),
                      missing_action_rate=len(set(gd)-set(durations))/len(gd),
                      extra_action_rate=len(set(durations)-set(gd))/len(durations),
                      invalid_dependency_ref_rate=0.0,
                      taxonomy_missing_dependency=int(r<1),
                      taxonomy_incomplete_goal=int(not set(gd)<=set(durations)),
                      taxonomy_wrong_duration=int(scores["duration_match"]<1),
                      diagnostic_status={"parse_status":"ok"})
    except (ValueError, TypeError, KeyError, OverflowError) as exc:
        result["diagnostic_status"] = {"parse_status":str(exc)}
    return result


def compute_cpsat_diagnostics(record, gold_example):
    return _json_diagnostics(record.get("schedule_json"), gold_example)


def compute_planner_diagnostics(record, gold_example):
    return _json_diagnostics(record.get("planner_json"), gold_example)


def mean(values: list[float]) -> float:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def format_pct(x: float) -> str:
    return "N/A" if x is None else f"{100.0 * x:.2f}"


def print_markdown_table(title: str, rows: list[dict[str, str]], columns: list[str]) -> None:
    print(f"\n{title}")
    print("| " + " | ".join(columns) + " |")
    print("| " + " | ".join(["---"] * len(columns)) + " |")
    for row in rows:
        print("| " + " | ".join(row[col] for col in columns) + " |")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute formalization diagnostics from saved result files.")
    parser.add_argument(
        "--results-root",
        nargs="+",
        required=True,
        help="One or more roots to scan recursively for full_results.jsonl",
    )
    parser.add_argument(
        "--data-dir",
        default="data/async_planning",
        help="Directory containing synthetic data JSON files",
    )
    parser.add_argument(
        "--output",
        default="results/formalization_diagnostics_summary.json",
        help="Path to save the aggregated diagnostics JSON",
    )
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    grouped_metrics: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    planner_records_by_model: dict[str, list[dict[str, Any]]] = defaultdict(list)
    skipped_runs = []

    result_files = []
    for root in args.results_root:
        result_files.extend(sorted(Path(root).rglob("full_results.jsonl")))

    for result_file in result_files:
        result_dir = result_file.parent
        data_path = infer_data_path(result_dir, data_dir)
        if data_path is None:
            skipped_runs.append({"results": str(result_dir), "reason": "missing_data_file"})
            continue

        dataset = json.loads(data_path.read_text(encoding="utf-8"))
        by_question = {example["question"]: example for example in dataset}
        records = load_json_stream(result_file)
        if not records:
            skipped_runs.append({"results": str(result_dir), "reason": "empty_results"})
            continue
        method0 = infer_method_label(result_file, records[0])
        if not any(has_formal_representation(record) for record in records):
            skipped_runs.append(
                {
                    "results": str(result_dir),
                    "reason": "missing_formal_representation",
                    "method": method0,
                }
            )
            continue

        for record in records:
            gold_example = by_question.get(record.get("question"))
            if not gold_example or "graph" not in gold_example:
                continue
            method = infer_method_label(result_file, record)
            model = infer_model_label(result_file)
            if method == "Planner":
                metrics = compute_planner_diagnostics(record, gold_example)
            elif method == "CP-SAT Formalizer":
                metrics = compute_cpsat_diagnostics(record, gold_example)
            else:
                metrics = compute_pddl_diagnostics(record, gold_example)
            grouped_metrics[(method, model)].append(metrics)

    summary: dict[str, Any] = {"by_method_model": {}, "by_method": {}, "skipped_runs": skipped_runs}

    for (method, model), rows in sorted(grouped_metrics.items()):
        summary["by_method_model"][f"{method}::{model}"] = {
            "method": method,
            "model": model,
            "n_examples": len(rows),
            "dep_precision": mean([r["dep_precision"] for r in rows]),
            "dep_recall": mean([r["dep_recall"] for r in rows]),
            "dep_f1": mean([r["dep_f1"] for r in rows]),
            "goal_completeness": mean([r["goal_completeness"] for r in rows]),
            "action_count_match": mean([r["action_count_match"] for r in rows]),
            "duration_match": mean([r["duration_match"] for r in rows]),
            "missing_action_rate": mean([r["missing_action_rate"] for r in rows]),
            "extra_action_rate": mean([r["extra_action_rate"] for r in rows]),
            "invalid_dependency_ref_rate": mean([r["invalid_dependency_ref_rate"] for r in rows]),
            "plan_accuracy": mean([r["correct"] for r in rows]),
        }

    by_method_accum: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for (method, _model), rows in grouped_metrics.items():
        by_method_accum[method].extend(rows)

    for method, rows in sorted(by_method_accum.items()):
        summary["by_method"][method] = {
            "method": method,
            "n_examples": len(rows),
            "dep_precision": mean([r["dep_precision"] for r in rows]),
            "dep_recall": mean([r["dep_recall"] for r in rows]),
            "dep_f1": mean([r["dep_f1"] for r in rows]),
            "goal_completeness": mean([r["goal_completeness"] for r in rows]),
            "action_count_match": mean([r["action_count_match"] for r in rows]),
            "duration_match": mean([r["duration_match"] for r in rows]),
            "missing_action_rate": mean([r["missing_action_rate"] for r in rows]),
            "extra_action_rate": mean([r["extra_action_rate"] for r in rows]),
            "invalid_dependency_ref_rate": mean([r["invalid_dependency_ref_rate"] for r in rows]),
            "plan_accuracy": mean([r["correct"] for r in rows]),
        }

    metric_keys = ["dep_precision", "dep_recall", "dep_f1", "goal_completeness", "duration_match", "action_count_match"]
    for (method, model), rows in grouped_metrics.items():
        summary["by_method_model"][f"{method}::{model}"]["metric_denominators"] = {k: sum(r.get(k) is not None for r in rows) for k in metric_keys}
    for method, rows in by_method_accum.items():
        summary["by_method"][method]["metric_denominators"] = {k: sum(r.get(k) is not None for r in rows) for k in metric_keys}
    summary["diagnostic_definition"] = "PDDL structural projection; unreachable/ambiguous/unsupported cases are unscorable, not semantic failures. PDDL dependencies compare transitive closures."

    if planner_records_by_model:
        planner_rows = []
        for model, records in planner_records_by_model.items():
            n = len(records)
            acc = mean([int(bool(r.get("correct"))) for r in records])
            summary["by_method_model"][f"Planner::{model}"] = {
                "method": "Planner",
                "model": model,
                "n_examples": n,
                "plan_accuracy": acc,
            }
            planner_rows.extend(records)
        summary["by_method"]["Planner"] = {
            "method": "Planner",
            "n_examples": len(planner_rows),
            "plan_accuracy": mean([int(bool(r.get("correct"))) for r in planner_rows]),
        }

    taxonomy_keys = [
        ("Missing dependency", "taxonomy_missing_dependency"),
        ("Incomplete goal", "taxonomy_incomplete_goal"),
        ("Predicate binding error", "taxonomy_predicate_binding_error"),
        ("Action-effect mismatch", "taxonomy_action_effect_mismatch"),
        ("Wrong duration", "taxonomy_wrong_duration"),
        ("Syntax/solver error", "taxonomy_syntax_solver_error"),
    ]
    summary["error_taxonomy"] = {}
    for method, rows in sorted(by_method_accum.items()):
        taxonomy_summary = {}
        for label, key in taxonomy_keys:
            vals = [row[key] for row in rows if row.get(key) is not None]
            taxonomy_summary[label] = None if not vals else mean(vals)
        summary["error_taxonomy"][method] = taxonomy_summary
    if "Planner" in summary["by_method"] and "Planner" not in summary["error_taxonomy"]:
        summary["error_taxonomy"]["Planner"] = {label: None for label, _ in taxonomy_keys}

    result_a_rows = []
    ordered_methods = ["Formalizer", "Formalizer+", "CP-SAT Formalizer", "Planner"]
    for method in ordered_methods:
        stats = summary["by_method"].get(method)
        if not stats:
            continue
        result_a_rows.append(
            {
                "Method": method,
                "Dep. Precision": format_pct(stats["dep_precision"]) if "dep_precision" in stats else "-",
                "Dep. Recall": format_pct(stats["dep_recall"]) if "dep_recall" in stats else "-",
                "Goal Complete": format_pct(stats["goal_completeness"]) if "goal_completeness" in stats else "-",
                "Action Count Match": format_pct(stats["action_count_match"]) if "action_count_match" in stats else "-",
                "Duration Match": format_pct(stats["duration_match"]) if "duration_match" in stats else "-",
                "Plan Accuracy": format_pct(stats["plan_accuracy"]),
            }
        )
    summary["result_a_table"] = result_a_rows

    result_b_rows = []
    for label, _key in taxonomy_keys:
        row = {"Error Type": label}
        for method in ordered_methods:
            val = summary["error_taxonomy"].get(method, {}).get(label)
            row[method] = "-" if val is None else format_pct(val)
        result_b_rows.append(row)
    summary["result_b_table"] = result_b_rows

    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    structure_rows = []
    for method, stats in summary["by_method"].items():
        if "dep_precision" not in stats:
            continue
        structure_rows.append(
            {
                "Method": method,
                "Dep. Precision": format_pct(stats["dep_precision"]),
                "Dep. Recall": format_pct(stats["dep_recall"]),
                "Dep. F1": format_pct(stats["dep_f1"]),
                "Goal Completeness": format_pct(stats["goal_completeness"]),
                "Plan Acc.": format_pct(stats["plan_accuracy"]),
            }
        )
    print_markdown_table(
        "Structure / Dependency Quality",
        structure_rows,
        ["Method", "Dep. Precision", "Dep. Recall", "Dep. F1", "Goal Completeness", "Plan Acc."],
    )

    basic_rows = []
    for method, stats in summary["by_method"].items():
        if "action_count_match" not in stats:
            continue
        basic_rows.append(
            {
                "Method": method,
                "Action Count Match": format_pct(stats["action_count_match"]),
                "Duration Match": format_pct(stats["duration_match"]),
                "Missing Action Rate": format_pct(stats["missing_action_rate"]),
                "Extra Action Rate": format_pct(stats["extra_action_rate"]),
                "Dep. Recall": format_pct(stats["dep_recall"]),
            }
        )
    print_markdown_table(
        "Basic Consistency Diagnostics",
        basic_rows,
        ["Method", "Action Count Match", "Duration Match", "Missing Action Rate", "Extra Action Rate", "Dep. Recall"],
    )

    print_markdown_table(
        "Result A: Formalization Structural Diagnostics",
        summary["result_a_table"],
        ["Method", "Dep. Precision", "Dep. Recall", "Goal Complete", "Action Count Match", "Duration Match", "Plan Accuracy"],
    )

    print_markdown_table(
        "Result B: Error Taxonomy",
        summary["result_b_table"],
        ["Error Type", "Formalizer", "Formalizer+", "CP-SAT Formalizer", "Planner"],
    )

    print(f"\nSaved diagnostics summary to {output_path}")


if __name__ == "__main__":
    main()
