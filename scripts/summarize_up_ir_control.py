#!/usr/bin/env python3
"""Summarize the UP-backed IR control into the rebuttal table row format.

Prints, per model: Parse | Graph exact | CP-SAT | OPTIC | Aries | max |CP-SAT - OPTIC|
(percent over all tasks), and writes error signatures for the cross-IR
persistence analysis (same semantic error in several IRs).

    python3 scripts/summarize_up_ir_control.py [--root results/gen-data/up_ir_control]
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_rows(root: Path) -> dict[str, list[dict]]:
    by_model: dict[str, list[dict]] = defaultdict(list)
    for path in sorted(root.glob("*/nodes*/*/full_results.jsonl")):
        model, source = path.parts[-4], path.parts[-2]
        key = "gold" if source == "gold" else model
        with path.open(encoding="utf-8") as f:
            by_model[key].extend(json.loads(line) for line in f if line.strip())
    return by_model


def pct(rows: list[dict], fn) -> float:
    return 100.0 * sum(bool(fn(r)) for r in rows) / len(rows) if rows else float("nan")


def backend_pct(rows: list[dict], backend: str) -> float | None:
    """None when the backend was skipped for this run."""
    if all(r[backend].get("error") == "skipped" for r in rows if r["parsed"]):
        return None
    return pct(rows, lambda r: r[backend].get("success"))


def fmt(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1f}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(ROOT / "results/gen-data/up_ir_control"))
    args = parser.parse_args()
    root = Path(args.root)
    by_model = load_rows(root)
    if not by_model:
        raise SystemExit(f"no results under {root}")

    print("|Model/IR|n|Parse|Graph exact|CP-SAT|OPTIC|Aries|max |CP-SAT-OPTIC| per size|")
    print("|-|-|-|-|-|-|-|-|")
    signatures = []
    for model, rows in sorted(by_model.items()):
        by_size: dict[int, list[dict]] = defaultdict(list)
        for r in rows:
            by_size[r["n_steps"]].append(r)
        gaps = [(backend_pct(rs, "cpsat"), backend_pct(rs, "pddl")) for rs in by_size.values()]
        gap = None if any(p is None for _, p in gaps) else max(abs(c - p) for c, p in gaps)
        print(f"|{model}/UP|{len(rows)}|{pct(rows, lambda r: r['parsed']):.1f}"
              f"|{pct(rows, lambda r: r.get('graph_exact')):.1f}"
              f"|{fmt(backend_pct(rows, 'cpsat'))}|{fmt(backend_pct(rows, 'pddl'))}"
              f"|{fmt(backend_pct(rows, 'up_engine'))}|{'n/a' if gap is None else f'{gap:.2f}'}|")
        if model == "gold":
            continue
        for r in rows:
            if r["parsed"]:
                signatures.append({
                    "model": model, "ir_variant": "up_backed", "n_steps": r["n_steps"], "task_key": r["task_key"],
                    "duration_errors": r["duration_errors"], "missing_edges": r["missing_edges"],
                    "extra_edges": r["extra_edges"], "graph_exact": r["graph_exact"],
                })

    out = root / "error_signatures.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for s in signatures:
            f.write(json.dumps(s) + "\n")
    print(f"\nwrote {len(signatures)} error signatures to {out}")


if __name__ == "__main__":
    main()
