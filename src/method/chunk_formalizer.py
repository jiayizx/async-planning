"""Chunked NL → PDDL generation for large planning problems.

Splits a 100-step problem into chunks of N steps, generates PDDL per chunk
(each chunk aware of previous steps for cross-chunk dependencies), then merges.
"""
from __future__ import annotations

import re
from typing import Optional


# ── Step extraction ──────────────────────────────────────────────────────────

def extract_steps(question: str) -> tuple[str, list[tuple[int, str]]]:
    """Split a planning question into preamble and numbered step descriptions.

    Returns:
        preamble: text before the first numbered step
        steps: list of (step_number, full_step_text) pairs
    """
    # Match "Step N." or "Step N:" at the start of a segment (case-insensitive)
    pattern = re.compile(r'(?=\bStep\s+(\d+)\s*[.:])', re.IGNORECASE)
    positions = [(int(m.group(1)), m.start()) for m in pattern.finditer(question)]

    if not positions:
        return question, []

    preamble = question[:positions[0][1]].strip()
    steps: list[tuple[int, str]] = []
    for i, (step_num, start) in enumerate(positions):
        end = positions[i + 1][1] if i + 1 < len(positions) else len(question)
        step_text = question[start:end].strip()
        steps.append((step_num, step_text))

    return preamble, steps


def build_chunk_question(
    preamble: str,
    chunk_steps: list[tuple[int, str]],
    prev_summaries: list[str] | None = None,
) -> str:
    """Build a sub-question for a chunk of steps.

    Args:
        preamble: problem preamble (text before Step 1)
        chunk_steps: (step_num, full_step_text) pairs for this chunk
        prev_summaries: brief one-line summaries of already-formalized steps,
            e.g. ["Step 1. Buy ingredients (3600s)", "Step 2. Preheat oven (600s)"].
            The model may reference their _done predicates as preconditions.
    """
    parts: list[str] = []

    if preamble:
        parts.append(preamble)
        parts.append("")

    if prev_summaries:
        parts.append(
            "NOTE: The following steps have already been formalized. "
            "You may reference their action_done predicates as preconditions "
            "for steps in this chunk that depend on them — "
            "but do NOT generate new actions for them."
        )
        parts.extend(prev_summaries)
        parts.append("")
        parts.append(
            "Generate PDDL for ONLY the steps listed below "
            "(one :durative-action per step, no more):"
        )

    for _, step_text in chunk_steps:
        parts.append(step_text)

    return "\n".join(parts)


# ── PDDL merging ─────────────────────────────────────────────────────────────

def _find_block_end(text: str, start: int) -> int:
    """Return index of the ')' closing the PDDL block that opens at *start*."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return i
    return len(text) - 1


def _extract_predicates_content(domain: str) -> str:
    m = re.search(r"\(:predicates", domain)
    if not m:
        return ""
    end = _find_block_end(domain, m.start())
    inner = domain[m.start() + len("(:predicates"):end].strip()
    return inner


def _extract_actions(domain: str) -> list[str]:
    actions: list[str] = []
    pos = 0
    while True:
        m = re.search(r"\(:durative-action", domain[pos:])
        if not m:
            break
        start = pos + m.start()
        end = _find_block_end(domain, start)
        actions.append(domain[start:end + 1])
        pos = end + 1
    return actions


def _extract_init_content(problem: str) -> str:
    m = re.search(r"\(:init", problem)
    if not m:
        return ""
    end = _find_block_end(problem, m.start())
    inner = problem[m.start() + len("(:init"):end].strip()
    return inner


def _extract_goal_facts(problem: str) -> str:
    """Extract the facts inside (:goal (and ...)) or (:goal ...)."""
    m = re.search(r"\(:goal\s*\(and", problem)
    if m:
        and_start = problem.find("(and", m.start())
        end = _find_block_end(problem, and_start)
        inner = problem[and_start + len("(and"):end].strip()
        return inner
    m = re.search(r"\(:goal", problem)
    if not m:
        return ""
    end = _find_block_end(problem, m.start())
    inner = problem[m.start() + len("(:goal"):end].strip()
    return inner


def merge_pddl(pairs: list[tuple[str, str]]) -> tuple[str, str]:
    """Merge multiple (domain_pddl, problem_pddl) pairs into one valid pair."""
    all_predicates: list[str] = []
    all_actions: list[str] = []
    all_init: list[str] = []
    all_goal: list[str] = []

    for domain, problem in pairs:
        preds = _extract_predicates_content(domain)
        if preds:
            all_predicates.append(preds)
        all_actions.extend(_extract_actions(domain))
        init = _extract_init_content(problem)
        if init:
            all_init.append(init)
        goal = _extract_goal_facts(problem)
        if goal:
            all_goal.append(goal)

    merged_domain = (
        "(define (domain async-planning)\n"
        "  (:requirements :durative-actions)\n"
        "  (:predicates\n"
        "    " + "\n    ".join(all_predicates) + ")\n\n"
        + "\n\n".join(all_actions) + ")"
    )

    merged_problem = (
        "(define (problem async-problem)\n"
        "  (:domain async-planning)\n"
        "  (:init\n"
        "    " + "\n    ".join(all_init) + ")\n"
        "  (:goal (and\n"
        "    " + "\n    ".join(all_goal) + ")))"
    )

    return merged_domain, merged_problem
