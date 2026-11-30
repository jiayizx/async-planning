"""Numbers transcribed from the paper's result tables.

Every figure reads from here so that a figure can never disagree with a table.
Each block names the LaTeX label it was transcribed from; if a table changes,
change it here and re-run the figure scripts.
"""

from __future__ import annotations

PIPELINES = ("Planner", "PDDL2.1", "CP-SAT")
MODELS = ("Gemini-3-Flash", "GPT-5-mini", "DeepSeek-V4-Flash", "Qwen3.6-35B")

# Sizes of the 12-size AsyncPlan-XXL sweep, on the grid actually sampled.
SIZES = (5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100)

# Subset of sizes shared by the IR controls and the stronger-model comparison.
IR_SIZES = (10, 30, 50, 70, 100)


# ── tab:asyncplanxxl_scaling_results — plan accuracy (primary metric) ────────
PLAN_ACCURACY = {
    "Planner": {
        "Gemini-3-Flash":   (96.0, 94.0, 100.0, 98.0, 98.0, 94.0, 94.0, 92.0, 84.0, 90.0, 84.0, 80.0),
        "GPT-5-mini":       (98.0, 100.0, 98.0, 96.0, 96.0, 84.0, 66.0, 72.0, 56.0, 52.0, 18.0, 12.0),
        "DeepSeek-V4-Flash":(98.0, 98.0, 100.0, 100.0, 100.0, 92.0, 96.0, 94.0, 74.0, 56.0, 20.0, 10.0),
        "Qwen3.6-35B":  (98.0, 84.0, 98.0, 100.0, 94.0, 86.0, 80.0, 88.0, 82.0, 82.0, 62.0, 76.0),
    },
    "PDDL2.1": {
        "Gemini-3-Flash":   (72.0, 88.0, 80.0, 84.0, 6.0, 42.0, 54.0, 54.0, 34.0, 42.0, 12.0, 10.0),
        "GPT-5-mini":       (42.0, 56.0, 46.0, 36.0, 22.0, 22.0, 30.0, 10.0, 4.0, 0.0, 0.0, 0.0),
        "DeepSeek-V4-Flash":(66.0, 64.0, 60.0, 54.0, 48.0, 48.0, 44.0, 30.0, 34.0, 30.0, 16.0, 26.0),
        "Qwen3.6-35B":  (30.0, 20.0, 18.0, 12.0, 4.0, 4.0, 2.0, 6.0, 4.0, 6.0, 6.0, 0.0),
    },
    "CP-SAT": {
        "Gemini-3-Flash":   (98.0, 100.0, 100.0, 100.0, 100.0, 96.0, 98.0, 100.0, 92.0, 96.0, 94.0, 94.0),
        "GPT-5-mini":       (98.0, 100.0, 100.0, 100.0, 100.0, 96.0, 98.0, 96.0, 82.0, 76.0, 44.0, 40.0),
        "DeepSeek-V4-Flash":(94.0, 100.0, 100.0, 100.0, 100.0, 96.0, 98.0, 98.0, 94.0, 98.0, 92.0, 96.0),
        "Qwen3.6-35B":  (84.0, 98.0, 94.0, 98.0, 98.0, 92.0, 96.0, 100.0, 94.0, 100.0, 94.0, 100.0),
    },
}

# Average rows as printed in the table (not recomputed, so figures match print).
PLAN_ACCURACY_AVG = {
    "Planner": (97.5, 94.0, 99.0, 98.5, 97.0, 89.0, 84.0, 86.5, 74.0, 70.0, 46.0, 44.5),
    "PDDL2.1": (52.5, 57.0, 51.0, 46.5, 20.0, 29.0, 32.5, 25.0, 19.0, 19.5, 8.5, 9.0),
    "CP-SAT":  (93.5, 99.5, 98.5, 99.5, 99.5, 95.0, 97.5, 98.5, 90.5, 92.5, 81.0, 82.5),
}

# 12-size overall averages.
PLAN_ACCURACY_OVERALL = {"Planner": 81.7, "PDDL2.1": 30.8, "CP-SAT": 94.0}


# ── tab:common_ir_control_by_model — plan accuracy, 5 shared sizes ──────────
# "retries" is the solver-feedback retry budget; None = no model in the loop.
# The averages here are over IR_SIZES, so they are comparable to one another
# and to STRONG_MODEL 4-model rows, but not to PLAN_ACCURACY_OVERALL.
IR_CONTROL = {
    "Direct CP-SAT":      {"retries": 0,    "avg": 79.2, "by_size": (99.0, 98.0, 80.5, 64.0, 54.5)},
    "Direct CP-SAT (3r)": {"retries": 3,    "avg": 93.9, "by_size": (99.5, 99.5, 97.5, 90.5, 82.5)},
    "NL IR -> CP-SAT":    {"retries": 0,    "avg": 81.5, "by_size": (83.5, 92.0, 92.0, 84.0, 56.0)},
    "Gold IR -> CP-SAT":  {"retries": None, "avg": 100.0, "by_size": (100.0,) * 5},
    "Direct PDDL2.1":     {"retries": 0,    "avg": 5.4,  "by_size": (26.0, 1.0, 0.0, 0.0, 0.0)},
    "Direct PDDL2.1 (3r)":{"retries": 3,    "avg": 27.5, "by_size": (57.0, 20.0, 32.5, 19.0, 9.0)},
    "NL IR -> OPTIC":     {"retries": 0,    "avg": 81.6, "by_size": (83.5, 92.0, 92.0, 84.5, 56.0)},
    "Gold IR -> OPTIC":   {"retries": None, "avg": 100.0, "by_size": (100.0,) * 5},
    "Gold IR -> POPF":    {"retries": None, "avg": 100.0, "by_size": (100.0,) * 5},
}

# Planner on the same five sizes (tab:strong_model_scaling, 4-model row).
# Planner is itself a task-graph pipeline: the model emits the graph and a
# deterministic longest-path scheduler produces the makespan.
PLANNER_IR_SIZES = {"avg": 78.7, "by_size": (94.0, 97.0, 84.0, 74.0, 44.5)}


# ── tab:strong_model_scaling — plan accuracy on IR_SIZES ────────────────────
STRONG_MODEL = {
    "Planner": {"4-model avg.": 78.7, "GPT-5.6 Sol": 98.0},
    "PDDL2.1": {"4-model avg.": 27.5, "GPT-5.6 Sol": 93.2},
    "CP-SAT":  {"4-model avg.": 93.9, "GPT-5.6 Sol": 98.0},
}


# ── tab:robo_challenge_per_split — plan accuracy by split ───────────────────
SPLITS = (
    "Easy",
    "Medium",
    "Hard-Station",
    "Hard-Temporal",
    "Hard-Multi-Agent",
    "Hard-Speedup",
    "Hard-Optimization",
)

ROBO_BY_SPLIT = {
    "offline": {
        "Planner": (100.0, 76.2, 41.2, 58.8, 27.5, 26.2, 3.8),
        "PDDL2.1": (98.8, 97.5, 68.8, 48.8, 6.2, 38.8, 0.0),
        "CP-SAT":  (100.0, 100.0, 97.5, 100.0, 97.5, 96.2, 100.0),
    },
    "online": {
        "Planner": (66.2, 37.5, 18.8, 8.8, 1.2, 8.8, 0.0),
        "PDDL2.1": (0.0, 0.0, 1.2, 1.2, 0.0, 0.0, 0.0),
        "CP-SAT":  (70.0, 57.5, 52.5, 0.0, 56.2, 55.0, 0.0),
    },
}


# ── tab:robo_challenge_combined — per-model offline / online / repair ───────
ROBO_COMBINED = {
    #                     off:  Plan  PDDL   CP   | on:  Plan  PDDL   CP   | repair
    "Gemini-3-Flash":    {"offline": (40.7, 52.9, 100.0), "online": (15.0, 1.4, 71.4), "repair": 82.9},
    "GPT-5-mini":        {"offline": (73.6, 55.7, 99.3),  "online": (33.6, 0.0, 25.0), "repair": 80.7},
    "DeepSeek-V4-Flash": {"offline": (17.1, 27.9, 97.9),  "online": (4.3, 0.0, 3.6),   "repair": 80.7},
    "Qwen3.6-35B":   {"offline": (59.3, 68.6, 97.9),  "online": (27.9, 0.0, 66.4), "repair": 82.1},
}

ROBO_AVG = {
    "offline": {"Planner": 47.7, "PDDL2.1": 51.2, "CP-SAT": 98.8},
    "online":  {"Planner": 20.2, "PDDL2.1": 0.4,  "CP-SAT": 41.6},
    "repair":  81.6,
}


# ── tab:uncertainty — task-cluster bootstrap, 95% CI in percentage points ───
CI = {
    "AsyncPlan-XXL": {
        "Planner": (81.7, 80.2, 83.0),
        "PDDL2.1": (30.8, 29.2, 32.4),
        "CP-SAT":  (94.0, 92.8, 95.1),
    },
    "Robo Challenge": {
        "Planner": (47.7, 45.5, 49.8),
        "PDDL2.1": (51.2, 49.3, 53.2),
        "CP-SAT":  (98.8, 97.9, 99.5),
    },
    "Online Robo Challenge": {
        "Planner":            (20.2, 17.9, 22.7),
        "PDDL2.1":            (0.4, 0.0, 0.9),
        "CP-SAT":             (41.6, 39.6, 43.6),
        "State-aware repair": (81.6, 78.8, 84.1),
    },
}


# ── AsyncHow makespan accuracy (tab:async_robo_full_results) ────────────────
ASYNCHOW_MAKESPAN = {"Planner": 94.4, "PDDL2.1": 79.2, "CP-SAT": 97.5}


def check() -> None:
    """Assert the transcribed per-model cells reproduce the printed averages."""
    for pipe, avg_row in PLAN_ACCURACY_AVG.items():
        for i, size in enumerate(SIZES):
            cells = [PLAN_ACCURACY[pipe][m][i] for m in MODELS]
            got = sum(cells) / len(cells)
            assert abs(got - avg_row[i]) < 0.051, (pipe, size, got, avg_row[i])
        got = sum(avg_row) / len(avg_row)
        assert abs(got - PLAN_ACCURACY_OVERALL[pipe]) < 0.051, (pipe, got)

    # Robo averages are printed to one decimal from the 140-task pool, so
    # re-averaging the rounded split cells lands within one rounding step.
    for phase in ("offline", "online"):
        for pipe, row in ROBO_BY_SPLIT[phase].items():
            got = sum(row) / len(row)
            assert abs(got - ROBO_AVG[phase][pipe]) < 0.08, (phase, pipe, got)
        for i, pipe in enumerate(PIPELINES):
            got = sum(ROBO_COMBINED[m][phase][i] for m in MODELS) / len(MODELS)
            assert abs(got - ROBO_AVG[phase][pipe]) < 0.08, (phase, pipe, got)

    for name, d in IR_CONTROL.items():
        got = sum(d["by_size"]) / len(d["by_size"])
        assert abs(got - d["avg"]) < 0.051, (name, got, d["avg"])
    got = sum(PLANNER_IR_SIZES["by_size"]) / 5
    assert abs(got - PLANNER_IR_SIZES["avg"]) < 0.051, got

    print("paperdata: all internal checks pass")


if __name__ == "__main__":
    check()
