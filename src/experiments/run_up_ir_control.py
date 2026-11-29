"""Unified-Planning-backed IR control for AsyncPlan-XXL (rebuttal, Reviewer V2QC S1).

The LLM fills a restricted, serializable schema whose fields mirror a UP
``SchedulingProblem``: activities with integer durations, temporal constraints
of the form ``end(a) <= start(b)``, and a makespan quality metric.  It never
writes UP Python code.  A deterministic program then

  1. builds the UP ``SchedulingProblem`` from the schema,
  2. reads the task graph back from that UP object (the UP object is the single
     source of truth), and
  3. compiles the graph with the same CP-SAT and PDDL2.1 compilers used by the
     Common IR control (``run_common_ir_control``), and optionally solves the UP
     problem directly with a UP engine (Aries).

Every backend's schedule is scored with the shared gold-graph validator
(``task_graph.evaluate_schedule``), so this row is directly comparable with the
edge-list / action-centric / tabular IR rows.  ``--ir-source gold`` serializes
the gold graph into the same schema and must reach 100% on every backend; it is
the losslessness check for the UP round trip.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

try:
    from tqdm import tqdm
except ImportError:  # pragma: no cover
    def tqdm(iterable, **_kwargs):
        return iterable

load_dotenv()

from src.evaluation.accuracy_metrics import parse_gold_seconds
from src.evaluation.task_graph import evaluate_schedule, gold_graph, graph_scores, map_solver_plan
from src.experiments.run_common_ir_control import (
    AsyncTaskIR,
    IRAction,
    IRDependency,
    _extract_json,
    _gold_ir,
    _infer_n_steps,
    _ir_to_pddl,
    _load_dataset,
    _normalize_ir,
    _solve_cpsat,
    clean_question,
)

SCHEMA_VERSION = "up-scheduling-restricted-v1"

SYSTEM_PROMPT = """\
You extract a Unified-Planning (UP) scheduling problem from natural language.

Fill the fixed fields of the restricted UP schema below. Do not write Python,
PDDL, or solver code. Return ONLY valid JSON:
{
  "problem_class": "scheduling",
  "activities": [
    {"name": "step1", "duration": 120},
    {"name": "step2", "duration": 300}
  ],
  "constraints": [
    {"lhs": "end(step1)", "rhs": "start(step2)"}
  ],
  "quality_metric": "minimize_makespan"
}

Rules:
1. Each numbered step becomes exactly one activity.
2. Activity names must be exactly step1, step2, ..., stepN.
3. Durations must be integer seconds.
4. Each constraint means lhs <= rhs. Use only the form
   {"lhs": "end(stepA)", "rhs": "start(stepB)"}, meaning stepA must finish
   before stepB starts. Add one only when the problem states that stepA must
   precede stepB.
5. The task has no resources, fluents, or deadlines; do not add other fields.
"""

USER_TEMPLATE = """\
Extract the restricted UP scheduling problem for this asynchronous planning problem.

Problem:
{question}

The problem contains exactly {n_steps} numbered steps.
Use exactly these activity names: {step_ids}
Return only JSON.
"""

_TIMEPOINT = re.compile(r"^\s*(start|end)\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)\s*$", re.I)


# --------------------------------------------------------------------------- #
# Schema <-> UP problem <-> Common IR
# --------------------------------------------------------------------------- #

def _parse_timepoint(text: Any) -> tuple[str, str]:
    match = _TIMEPOINT.match(str(text))
    if not match:
        raise ValueError(f"unsupported timepoint expression: {text!r}")
    return match.group(1).lower(), match.group(2)


def validate_schema(obj: dict[str, Any] | None, n_steps: int) -> dict[str, Any]:
    """Check the restricted schema and return a canonical copy.

    Raises ValueError on any violation; the caller counts that as a parse failure,
    mirroring how the Common IR control treats invalid IR.
    """
    if obj is None:
        raise ValueError("JSON parse failed")
    if obj.get("problem_class", "scheduling") != "scheduling":
        raise ValueError("problem_class must be 'scheduling'")
    if obj.get("quality_metric", "minimize_makespan") != "minimize_makespan":
        raise ValueError("quality_metric must be 'minimize_makespan'")
    activities = obj.get("activities")
    constraints = obj.get("constraints", [])
    if not isinstance(activities, list) or not activities:
        raise ValueError("activities must be a non-empty list")
    if not isinstance(constraints, list):
        raise ValueError("constraints must be a list")

    expected = [f"step{i}" for i in range(1, n_steps + 1)]
    durations: dict[str, int] = {}
    for raw in activities:
        if not isinstance(raw, dict):
            raise ValueError(f"invalid activity: {raw!r}")
        name = str(raw.get("name", "")).strip()
        duration = raw.get("duration")
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or int(duration) != duration:
            raise ValueError(f"{name}: duration must be an integer number of seconds")
        if name in durations:
            raise ValueError(f"duplicate activity {name}")
        durations[name] = int(duration)
    if set(durations) != set(expected):
        raise ValueError(f"activities must be exactly step1..step{n_steps}")

    edges: list[tuple[str, str]] = []
    for raw in constraints:
        if not isinstance(raw, dict) or set(raw) - {"lhs", "rhs"}:
            raise ValueError(f"invalid constraint: {raw!r}")
        lhs_kind, before = _parse_timepoint(raw.get("lhs"))
        rhs_kind, after = _parse_timepoint(raw.get("rhs"))
        if (lhs_kind, rhs_kind) != ("end", "start"):
            raise ValueError(f"only end(a) <= start(b) is allowed, got {raw!r}")
        if before not in durations or after not in durations:
            raise ValueError(f"constraint references unknown activity: {raw!r}")
        if before == after:
            raise ValueError(f"self constraint on {before}")
        if (before, after) not in edges:
            edges.append((before, after))

    return {
        "problem_class": "scheduling",
        "activities": [{"name": a, "duration": durations[a]} for a in expected],
        "constraints": [{"lhs": f"end({a})", "rhs": f"start({b})"} for a, b in edges],
        "quality_metric": "minimize_makespan",
    }


def build_up_problem(schema: dict[str, Any], name: str = "asyncplan_xxl"):
    """Deterministically construct a UP SchedulingProblem from a validated schema."""
    from unified_planning.model.metrics import MinimizeMakespan
    from unified_planning.model.scheduling import SchedulingProblem
    from unified_planning.shortcuts import LE

    problem = SchedulingProblem(name)
    activity = {a["name"]: problem.add_activity(a["name"], a["duration"]) for a in schema["activities"]}
    for c in schema["constraints"]:
        _, before = _parse_timepoint(c["lhs"])
        _, after = _parse_timepoint(c["rhs"])
        problem.add_constraint(LE(activity[before].end, activity[after].start))
    problem.add_quality_metric(MinimizeMakespan())
    return problem


def up_problem_to_ir(problem, n_steps: int) -> AsyncTaskIR:
    """Read the task graph back from the UP object, not from the schema."""
    from unified_planning.model.timing import TimepointKind

    actions = []
    for act in problem.activities:
        lower, upper = act.duration.lower, act.duration.upper
        if lower != upper:
            raise ValueError(f"{act.name}: non-fixed duration [{lower}, {upper}]")
        value = lower.constant_value() if hasattr(lower, "constant_value") else lower
        actions.append(IRAction(id=act.name, duration=int(value)))
    precedence = []
    for expr, scope in problem.all_constraints():
        if scope is not None or not expr.is_le():
            raise ValueError(f"unsupported UP constraint: {expr}")
        lhs, rhs = (arg.timing() for arg in expr.args)
        if (lhs.timepoint.kind, rhs.timepoint.kind) != (TimepointKind.END, TimepointKind.START) or lhs.delay or rhs.delay:
            raise ValueError(f"unsupported UP constraint: {expr}")
        precedence.append(IRDependency(before=str(lhs.timepoint.container), after=str(rhs.timepoint.container)))
    return _normalize_ir(AsyncTaskIR(actions=actions, precedence=precedence), n_steps)


def ir_to_schema(ir: AsyncTaskIR) -> dict[str, Any]:
    return {
        "problem_class": "scheduling",
        "activities": [{"name": a.id, "duration": int(a.duration)} for a in ir.actions],
        "constraints": [{"lhs": f"end({d.before})", "rhs": f"start({d.after})"} for d in ir.precedence],
        "quality_metric": "minimize_makespan",
    }


# --------------------------------------------------------------------------- #
# Scoring helpers
# --------------------------------------------------------------------------- #

def _step(sid: str) -> int:
    return int(sid.removeprefix("step"))


def graph_diagnostics(ir: AsyncTaskIR, graph: dict[str, Any]) -> dict[str, Any]:
    """Graph exact match plus the error signature used for cross-IR persistence."""
    durations = {_step(a.id): float(a.duration) for a in ir.actions}
    edges = {(_step(d.before), _step(d.after)) for d in ir.precedence}
    gd, ge = gold_graph(graph)
    out: dict[str, Any] = {
        "duration_errors": {str(i): [durations.get(i), d] for i, d in sorted(gd.items()) if durations.get(i) != d},
        "missing_edges": sorted(map(list, ge - edges)),
        "extra_edges": sorted(map(list, edges - ge)),
    }
    try:
        out.update(graph_scores(durations, edges, graph))
        out["cyclic"] = False
    except ValueError:  # cycle in the extracted graph
        out.update(graph_exact=False, graph_equivalent=False, cyclic=True)
    return out


def score_cpsat(ir: AsyncTaskIR, graph: dict, gold_seconds: int, timeout: float) -> dict[str, Any]:
    _, result, error = _solve_cpsat(ir, timeout)
    if error:
        return {"success": False, "valid": False, "error": error, "status": getattr(result, "status", None)}
    verdict = evaluate_schedule(result.plan, graph, gold_seconds)
    return {**verdict, "status": result.status, "plan": result.plan}


def score_pddl(ir: AsyncTaskIR, graph: dict, gold_seconds: int, *, backend: str,
               binary: Path | None, timeout: float, work_dir: Path) -> dict[str, Any]:
    domain, problem = _ir_to_pddl(ir)
    if backend == "local":
        from src.method.local_pddl_solver import solve_local

        out = solve_local(binary, domain, problem, work_dir, timeout=timeout)
        plan, status = out["plan"], out["status"]
    else:
        from src.method.pddl_solver import solve

        out = solve(domain, problem, timeout=timeout, max_retries=1, solver="optic")
        plan = out.plan if out and not out.error else []
        status = "plan_returned" if plan else (out.error if out else "no_result")
    if not plan:
        return {"success": False, "valid": False, "error": status, "status": status}
    try:
        mapped = map_solver_plan(plan, [a.id for a in ir.actions])
    except ValueError as exc:
        return {"success": False, "valid": False, "error": str(exc), "status": status}
    return {**evaluate_schedule(mapped, graph, gold_seconds), "status": status}


def score_up_engine(problem, graph: dict, gold_seconds: int, *, engine: str, timeout: float) -> dict[str, Any]:
    from unified_planning.shortcuts import OneshotPlanner, get_environment

    get_environment().credits_stream = None
    with OneshotPlanner(name=engine) as planner:
        result = planner.solve(problem, timeout=timeout)
    schedule = result.plan
    if schedule is None:
        return {"success": False, "valid": False, "error": str(result.status), "status": str(result.status)}
    def value(timepoint) -> float:
        v = schedule.get(timepoint)
        return float(v.constant_value() if hasattr(v, "constant_value") else v)

    plan = [(value(a.start), a.name, value(a.end) - value(a.start)) for a in problem.activities]
    return {**evaluate_schedule(plan, graph, gold_seconds), "status": str(result.status)}


# --------------------------------------------------------------------------- #
# Experiment driver
# --------------------------------------------------------------------------- #

def _messages(question: str, n_steps: int) -> list[dict[str, str]]:
    step_ids = ", ".join(f"step{k}" for k in range(1, n_steps + 1))
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_TEMPLATE.format(question=question, n_steps=n_steps, step_ids=step_ids)},
    ]


# GPT-5-mini through OpenRouter, mirroring the paper's direct OpenAI client
# (src/llms/openai.py): no temperature, reasoning_effort="low", completion cap =
# --max-tokens, same retry schedule. Pinned to OpenAI with no provider fallback.
OPENROUTER_EXTRA_BODY = {
    "openai/gpt-5-mini": {"reasoning": {"effort": "low"},
                          "provider": {"order": ["openai"], "allow_fallbacks": False}},
}


def openrouter_batch_chat(model: str, messages_list: list, max_tokens: int,
                          num_workers: int) -> tuple[list[str | None], list[dict[str, Any]]]:
    import os
    import time
    from concurrent.futures import ThreadPoolExecutor

    from openai import OpenAI

    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])

    def call(messages):
        wait = 5
        for attempt in range(6):
            try:
                r = client.chat.completions.create(model=model, messages=messages, max_tokens=max_tokens,
                                                   extra_body=OPENROUTER_EXTRA_BODY[model])
                details = getattr(r.usage, "completion_tokens_details", None)
                return r.choices[0].message.content, {
                    "provider": (r.model_extra or {}).get("provider"),
                    "finish_reason": r.choices[0].finish_reason,
                    "prompt_tokens": r.usage.prompt_tokens,
                    "completion_tokens": r.usage.completion_tokens,
                    "reasoning_tokens": getattr(details, "reasoning_tokens", 0) or 0,
                }
            except Exception as exc:
                if attempt == 5:
                    return None, {"error": f"{type(exc).__name__}: {exc}"}
                time.sleep(wait)
                wait *= 2

    with ThreadPoolExecutor(num_workers) as pool:
        results = list(tqdm(pool.map(call, messages_list), total=len(messages_list), desc="OpenRouter"))
    return [text for text, _ in results], [meta for _, meta in results]


def run(args: argparse.Namespace) -> dict[str, Any]:
    data_path = Path(args.data_path)
    records = _load_dataset(data_path, args.max_examples)
    out_dir = Path(args.out) / args.ir_source
    out_dir.mkdir(parents=True, exist_ok=True)
    questions = [clean_question(ex["question"]) for ex in records]
    n_steps = [_infer_n_steps(ex, q) for ex, q in zip(records, questions)]

    llm_client, responses, call_meta = None, [None] * len(records), [None] * len(records)
    if args.ir_source == "nl" and args.model_name.startswith("openrouter/"):
        responses, call_meta = openrouter_batch_chat(args.model_name[len("openrouter/"):],
                                                     [_messages(q, n) for q, n in zip(questions, n_steps)],
                                                     args.max_tokens, args.num_workers)
    elif args.ir_source == "nl":
        from src.experiments.utils import build_llm_client

        llm_client = build_llm_client(args.model_name, args.temperature, args.max_tokens,
                                      num_workers=args.num_workers, strict_json=True)
        responses = llm_client.batch_chat([_messages(q, n) for q, n in zip(questions, n_steps)],
                                          desc="Extracting UP-backed IR")

    binary = Path(args.optic_binary) if args.optic_binary else None
    if args.pddl_backend == "local" and (binary is None or not binary.exists()):
        raise FileNotFoundError(f"local OPTIC binary not found: {binary}")

    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, ex in enumerate(tqdm(records, desc=f"Scoring {args.ir_source} UP IR")):
            graph, gold_seconds = ex["graph"], parse_gold_seconds(ex["answer"])
            row: dict[str, Any] = {
                "id": ex.get("id", i),
                "task_key": hashlib.sha256(ex["question"].encode()).hexdigest()[:16],
                "n_steps": n_steps[i],
                "ir_variant": "up_backed",
                "schema_version": SCHEMA_VERSION,
                "ir_source": args.ir_source,
                "gold_seconds": gold_seconds,
                "llm_response": responses[i],
                "llm_call": call_meta[i],
            }
            try:
                if args.ir_source == "gold":
                    obj = ir_to_schema(_gold_ir(ex, n_steps[i]))
                else:
                    obj = _extract_json(responses[i])
                schema = validate_schema(obj, n_steps[i])
                problem = build_up_problem(schema)
                ir = up_problem_to_ir(problem, n_steps[i])
            except Exception as exc:  # any failure before a UP problem exists = parse failure
                row.update(parsed=False, parse_error=f"{type(exc).__name__}: {exc}", graph_exact=False)
                for backend in ["cpsat", "pddl", "up_engine"]:
                    row[backend] = {"success": False, "valid": False, "error": "no IR"}
                rows.append(row)
                continue

            row.update(parsed=True, parse_error="", schema=schema, ir=asdict(ir))
            row.update(graph_diagnostics(ir, graph))
            row["cpsat"] = score_cpsat(ir, graph, gold_seconds, args.timeout)
            row["pddl"] = (
                score_pddl(ir, graph, gold_seconds, backend=args.pddl_backend, binary=binary,
                           timeout=args.pddl_timeout, work_dir=Path(tmp) / f"pddl_{i}")
                if args.pddl_backend != "none" else {"success": None, "error": "skipped"}
            )
            row["up_engine"] = (
                score_up_engine(problem, graph, gold_seconds, engine=args.up_engine, timeout=args.timeout)
                if args.up_engine != "none" else {"success": None, "error": "skipped"}
            )
            rows.append(row)

    n = len(rows)
    rate = lambda key: sum(bool(r[key]) for r in rows) / n if n else 0.0
    success = lambda backend: sum(r[backend].get("success") is True for r in rows) / n if n else 0.0
    summary = {
        "benchmark": "AsyncPlan-XXL",
        "data_path": str(data_path),
        "ir_variant": "up_backed",
        "schema_version": SCHEMA_VERSION,
        "ir_source": args.ir_source,
        "model_name": args.model_name if args.ir_source == "nl" else None,
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "num_data_points": n,
        "parse_rate": rate("parsed"),
        "graph_exact": rate("graph_exact"),
        "cpsat_plan_accuracy": success("cpsat"),
        "pddl_plan_accuracy": success("pddl") if args.pddl_backend != "none" else None,
        "pddl_backend": args.pddl_backend,
        "up_engine": args.up_engine,
        "up_engine_plan_accuracy": success("up_engine") if args.up_engine != "none" else None,
    }
    if llm_client is not None:
        from src.experiments.utils import summarize_token_usage

        summary["token_usage"] = summarize_token_usage(llm_client)
    elif any(call_meta):
        metas = [m for m in call_meta if m]
        summary["token_usage"] = {
            "num_calls": len(metas),
            "num_errors": sum("error" in m for m in metas),
            "providers": sorted({str(m.get("provider")) for m in metas if "error" not in m}),
            "num_length_truncated": sum(m.get("finish_reason") == "length" for m in metas),
            **{f"total_{k}": sum(m.get(k) or 0 for m in metas)
               for k in ["prompt_tokens", "completion_tokens", "reasoning_tokens"]},
        }

    with (out_dir / "full_results.jsonl").open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    (out_dir / "summary_results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ["ir_source", "num_data_points", "parse_rate", "graph_exact",
                                              "cpsat_plan_accuracy", "pddl_plan_accuracy",
                                              "up_engine_plan_accuracy"]}))
    return summary


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="UP-backed restricted IR control on AsyncPlan-XXL.")
    parser.add_argument("--data-path", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--ir-source", choices=["nl", "gold"], required=True)
    parser.add_argument("--model-name", default="openai/gpt-5-mini")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=32768)
    parser.add_argument("--max-examples", type=int, default=0, help="0 means all examples")
    parser.add_argument("--num-workers", type=int, default=8)
    parser.add_argument("--timeout", type=float, default=120.0, help="CP-SAT / UP engine time limit")
    parser.add_argument("--pddl-backend", choices=["local", "api", "none"], default="local")
    parser.add_argument("--optic-binary", default="docs/optic_ir_replay_2026-09-19/bin/optic-clp-patched")
    parser.add_argument("--pddl-timeout", type=float, default=10.0)
    parser.add_argument("--up-engine", default="aries", help="UP OneshotPlanner name, or 'none'")
    return parser.parse_args(argv)


if __name__ == "__main__":
    run(parse_args())
