#!/usr/bin/env python3
"""Regenerate Figure 1/3: plan accuracy on AsyncPlan-XXL against graph size.

The submitted figures/fig1_scaling.pdf has no plotting script in the repository,
so this reproduces its style from the PDF itself and redraws it from the audited
result files.  Style recovered from the original (matplotlib 3.10.8):

  canvas        352.27 x 194.80 pt  =  4.892 x 2.706 in
  serif face    Times New Roman; STIXGeneral is substituted here because it is
                Times-metric-compatible and ships with matplotlib, so the figure
                renders identically on any machine without font installation
  type sizes    10 pt axis labels, 9 pt ticks and legend
  series        LLM-as-Planner       #7f8b8d
                PDDL 2.1 Formalizer  #e57e21
                CP-SAT Formalizer    #287fb9
  lines         1.4 pt, min/max band at alpha 0.15

Planner numbers come from the matched-budget re-runs where the submitted run was
budget-bound, and from the submitted run where it was not; provenance is defined
once in scripts/build_planner_table.py and imported rather than duplicated.
CP-SAT and PDDL2.1 numbers come from the Table 7 audit unchanged -- their output
budgets never bound them, so those runs stand.

Usage:
    python3 scripts/plot_fig1_scaling.py
    python3 scripts/plot_fig1_scaling.py --models two     # the submitted 2-model average
    python3 scripts/plot_fig1_scaling.py --out /tmp/fig.pdf --metric submitted
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from scripts.build_planner_table import SIZES, SOURCES, read_row  # noqa: E402

# Recovered from the submitted PDF.
FIGSIZE = (352.2690625 / 72, 194.80376 / 72)
GREY, ORANGE, BLUE = "#7f8b8d", "#e57e21", "#287fb9"
LW, BAND_ALPHA = 1.4, 0.15
# Recovered from the marker XObjects in the submitted PDF: the marker path has
# radius 1.75 pt, and its form BBox of +/-6.75 solves ms/2 + 5*mew for mew = 1.0.
MS, MEW = 3.5, 1.0
LABEL_PT, TICK_PT = 10, 9

TABLE7 = "results/gen-data/table7_plan_accuracy_audit.json"
# audit label -> the four-model key used in this script
AUDIT_MODELS = ["Gemini", "GPT-5-mini", "DeepSeek", "Qwen"]
# The submitted figure averaged these two: one closed-source, one open-weight.
TWO = {"Gemini-3-flash": "Gemini", "DeepSeek-V4-Flash": "DeepSeek"}

# The submitted Planner rows, for --metric submitted (Table 7 as printed).
SUBMITTED_PLANNER = {
    "Gemini-3-flash":    [94, 52, 22, 18, 4, 12, 0, 0, 4, 0, 0, 0],
    "GPT-5-mini":        [96, 100, 94, 94, 60, 34, 8, 4, 2, 0, 0, 0],
    "DeepSeek-V4-Flash": [96, 96, 94, 68, 6, 0, 0, 0, 0, 0, 0, 0],
    "Qwen3.6 35B A3B":   [98, 84, 98, 100, 90, 84, 68, 76, 62, 38, 26, 20],
}


def planner_series(metric: str) -> dict[str, list[float]]:
    """Per-model Planner plan accuracy (%) across SIZES."""
    if metric == "submitted":
        return dict(SUBMITTED_PLANNER)
    out = {}
    for label, root, model_dir, _budget, _why in SOURCES:
        row = read_row(root, model_dir)
        if row is None:
            sys.exit(f"Missing Planner run for {label}: {root}/{model_dir}")
        out[label] = [100 * row[n]["plan_accuracy"] for n in SIZES]
    return out


def formalizer_series() -> dict[str, dict[str, list[float]]]:
    """Per-model CP-SAT and PDDL2.1 plan accuracy (%), from the Table 7 audit."""
    audit = json.loads((ROOT / TABLE7).read_text(encoding="utf-8"))
    keys = {"cpsat": "Table 7: CP-SAT Formalizer -> cpsat",
            "pddl": "Table 7: PDDL2.1 Formalizer -> pddl"}
    out = {}
    for target, key in keys.items():
        cells = audit[key]
        out[target] = {
            m: [100 * cells[m][str(n)]["recomputed_plan_accuracy"] for n in SIZES]
            for m in AUDIT_MODELS
        }
    return out


def band(series: list[list[float]]) -> tuple[list[float], list[float], list[float]]:
    """Mean, min and max across models at each graph size."""
    mean = [sum(col) / len(col) for col in zip(*series)]
    lo = [min(col) for col in zip(*series)]
    hi = [max(col) for col in zip(*series)]
    return mean, lo, hi


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", choices=["four", "two"], default="four",
                        help="average over all four LLMs (default) or the two the submitted figure used")
    parser.add_argument("--metric", choices=["corrected", "submitted"], default="corrected",
                        help="corrected = matched budget and makespan recomputed from the plan")
    parser.add_argument("--out", default="paper_outputs/figures/fig1_scaling.pdf")
    args = parser.parse_args()

    planner = planner_series(args.metric)
    formal = formalizer_series()

    if args.models == "two":
        planner_rows = [planner[k] for k in TWO]
        cpsat_rows = [formal["cpsat"][v] for v in TWO.values()]
        pddl_rows = [formal["pddl"][v] for v in TWO.values()]
    else:
        planner_rows = list(planner.values())
        cpsat_rows = list(formal["cpsat"].values())
        pddl_rows = list(formal["pddl"].values())

    plt.rcParams.update({
        "font.family": "serif",
        # Times-metric-compatible and bundled with matplotlib.
        "font.serif": ["STIXGeneral", "Times New Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": TICK_PT,
        "axes.labelsize": LABEL_PT,
        "xtick.labelsize": TICK_PT,
        "ytick.labelsize": TICK_PT,
        "legend.fontsize": TICK_PT,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "pdf.fonttype": 42,
    })

    fig, ax = plt.subplots(figsize=FIGSIZE)

    for rows, color, label in (
        (planner_rows, GREY, "LLM-as-Planner"),
        (pddl_rows, ORANGE, "PDDL 2.1 Formalizer"),
        (cpsat_rows, BLUE, "CP-SAT Formalizer"),
    ):
        mean, lo, hi = band(rows)
        ax.fill_between(SIZES, lo, hi, color=color, alpha=BAND_ALPHA, linewidth=0)
        ax.plot(SIZES, mean, color=color, linewidth=LW, label=label,
                marker="o", markersize=MS, markeredgewidth=MEW, clip_on=False)

    ax.set_xlabel("Number of Steps")
    ax.set_ylabel("Plan accuracy (%)")
    ax.set_xlim(5, 100)
    ax.set_ylim(0, 100)
    ax.set_xticks(SIZES)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.grid(axis="y", color="#cccccc", linewidth=0.3, alpha=0.4)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    # Centre-left: with the corrected Planner curve the lower-left corner is now
    # occupied by the PDDL2.1 line, and the mid-left of the panel is clear.
    ax.legend(frameon=False, loc="center left", handlelength=1.6,
              borderaxespad=0.4, labelspacing=0.3)

    fig.tight_layout(pad=0.35)
    out = ROOT / args.out if not Path(args.out).is_absolute() else Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    # Honour the extension so a PNG can be rendered for quick visual checks.
    fig.savefig(out, dpi=300)
    print(f"wrote {out}")

    n_models = 2 if args.models == "two" else 4
    print(f"\n{args.metric} data, mean over {n_models} model(s):")
    print(f"{'N':>6}" + "".join(f"{n:>7}" for n in SIZES))
    for rows, name in ((planner_rows, "Planner"), (pddl_rows, "PDDL2.1"), (cpsat_rows, "CP-SAT")):
        mean, _, _ = band(rows)
        print(f"{name:>6}" + "".join(f"{v:>7.1f}" for v in mean))


if __name__ == "__main__":
    main()
