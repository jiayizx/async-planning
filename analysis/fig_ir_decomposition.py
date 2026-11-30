"""Fig: the PDDL2.1/CP-SAT gap lies in writing the target language.

Panel (a) slope chart over the three conditions, all at 0 solver retries:
the 73.8-point gap between the two Formalizers under direct generation
collapses to 0.1 points once both compile the same model-extracted task graph
(NL IR), and to zero when the graph is supplied (Gold IR).

Panel (b) the same comparison per graph size, showing that the residual under
NL IR is task-graph extraction and that it grows with graph size.

Encoding is shared by both panels and explained by one legend: colour and
marker identify the pipeline, linestyle identifies the condition.

    python analysis/fig_ir_decomposition.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import paperdata as D
import paperstyle as S

GOLD_RED = "#C0392B"


def main() -> None:
    D.check()
    S.apply()

    fig = plt.figure(figsize=(S.TEXT_WIDTH, 2.25))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.32], wspace=0.24)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    _panel_slope(ax_a)
    _panel_by_size(ax_b)
    _legend(fig)

    print(S.save(fig, "fig_ir_decomposition"))


def _legend(fig) -> None:
    """One legend for both panels: pipelines by colour, conditions by line."""
    handles = [
        Line2D([], [], color=S.PIPE[k].color, marker=S.PIPE[k].marker,
               linestyle="-", label=S.PIPE[k].label)
        for k in ("Planner", "PDDL2.1", "CP-SAT")
    ]
    handles += [
        Line2D([], [], color=S.MUTED, linestyle="--", label="Direct"),
        Line2D([], [], color=S.MUTED, linestyle="-", label="NL IR"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.98),
               ncol=5, frameon=False, columnspacing=1.4, handlelength=1.8,
               prop={"weight": "bold"})


def _panel_slope(ax) -> None:
    stages = ["Direct", "NL IR", "Gold IR"]
    x = [0, 1, 2]

    pddl = (D.IR_CONTROL["Direct PDDL2.1"]["avg"],
            D.IR_CONTROL["NL IR -> OPTIC"]["avg"],
            D.IR_CONTROL["Gold IR -> OPTIC"]["avg"])
    cpsat = (D.IR_CONTROL["Direct CP-SAT"]["avg"],
             D.IR_CONTROL["NL IR -> CP-SAT"]["avg"],
             D.IR_CONTROL["Gold IR -> CP-SAT"]["avg"])
    planner = D.PLANNER_IR_SIZES["avg"]

    p_pddl, p_cp, p_plan = S.PIPE["PDDL2.1"], S.PIPE["CP-SAT"], S.PIPE["Planner"]

    ax.plot(x, pddl, color=p_pddl.color, marker=p_pddl.marker, zorder=3)
    ax.plot(x, cpsat, color=p_cp.color, marker=p_cp.marker, zorder=3)
    # The Planner has no target language, so it is a single point at Direct.
    ax.plot([0], [planner], color=p_plan.color, marker=p_plan.marker,
            linestyle="none", markersize=5.5, markeredgecolor="white",
            markeredgewidth=0.9, zorder=6)

    # 73.8-point gap under direct generation, labelled on the empty left side
    # so the label never crosses the rising PDDL2.1 line.
    gap = cpsat[0] - pddl[0]
    ax.annotate("", xy=(-0.12, cpsat[0]), xytext=(-0.12, pddl[0]),
                arrowprops=dict(arrowstyle="<->", color=S.INK, lw=0.8,
                                shrinkA=1.5, shrinkB=1.5))
    ax.text(-0.19, (cpsat[0] + pddl[0]) / 2, f"{gap:.1f} pt",
            ha="right", va="center", fontsize=8.0, color=S.INK)

    # The three NL IR points sit in a narrow band; label the band once, in the
    # empty region below the lines on the right.
    band = [pddl[1], cpsat[1]]
#     ax.annotate(f"targets differ {abs(pddl[1] - cpsat[1]):.1f} pt",
#                 xy=(1.12, min(band) - 1.0), xytext=(1.6, 52),
#                 ha="center", va="center", fontsize=7.6, color=S.INK,
#                 linespacing=1.15,
#                 arrowprops=dict(arrowstyle="-", color=S.MUTED, lw=0.7,
#                                 shrinkA=2, shrinkB=2))

    ax.annotate(f"{pddl[0]:.1f}", (0, pddl[0]), textcoords="offset points",
                xytext=(7, -2), ha="left", va="center", fontsize=8.0,
                color=p_pddl.color)
    ax.annotate(f"{cpsat[0]:.1f}", (0, cpsat[0]), textcoords="offset points",
                xytext=(0, 6), ha="center", fontsize=8.0, color=p_cp.color)
    # The Planner does not depend on the interface, so extend it as a line
    # and put its number beside the line instead of at the Direct dot.
    ax.plot([0, 2.35], [planner, planner], color=p_plan.color, linewidth=1.3,
            linestyle=":", zorder=2)
    ax.annotate(f"{planner:.1f}", (2.3, planner), textcoords="offset points",
                xytext=(0, -12), ha="right", fontsize=8.0, color=p_plan.color)
    ax.annotate(f"{cpsat[1]:.1f}", (1, cpsat[1]), textcoords="offset points",
                xytext=(0, 6), ha="center", fontsize=8.0, color=p_cp.color)
    ax.annotate(f"{pddl[1]:.1f}", (1, pddl[1]), textcoords="offset points",
                xytext=(4, -14), ha="left", fontsize=8.0, color=p_pddl.color)
    ax.annotate("100.0", (2, 100.0), textcoords="offset points",
                xytext=(0, 6), ha="center", fontsize=8.0, color=GOLD_RED,
                fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(stages)
    ax.set_xlim(-0.72, 2.3)
    ax.set_ylim(-6, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_title("(a) Average over sizes and models", pad=6, fontweight="bold")
    S.finish(ax, ylabel="Plan accuracy (%)")
    ax.tick_params(labelsize=9.5)
    ax.yaxis.label.set_fontweight("bold")
    ax.yaxis.labelpad = 1


def _panel_by_size(ax) -> None:
    sizes = D.IR_SIZES
    p_pddl, p_cp = S.PIPE["PDDL2.1"], S.PIPE["CP-SAT"]

    direct_pddl = D.IR_CONTROL["Direct PDDL2.1"]["by_size"]
    direct_cp = D.IR_CONTROL["Direct CP-SAT"]["by_size"]
    ir_pddl = D.IR_CONTROL["NL IR -> OPTIC"]["by_size"]
    ir_cp = D.IR_CONTROL["NL IR -> CP-SAT"]["by_size"]

    # What the IR buys PDDL2.1, shown as an area between its two curves.
    ax.fill_between(sizes, direct_pddl, ir_pddl, color=p_pddl.color,
                    alpha=0.10, linewidth=0, zorder=1)

    # Linestyle encodes the condition, colour encodes the pipeline.
    ax.plot(sizes, direct_pddl, color=p_pddl.color, marker=p_pddl.marker,
            linestyle="--", zorder=3)
    ax.plot(sizes, direct_cp, color=p_cp.color, marker=p_cp.marker,
            linestyle="--", zorder=3)
    # The two NL IR curves differ by at most 0.5 pt and would hide each other.
    # Draw the PDDL2.1 one as a wide halo and CP-SAT thin on top, which reads
    # as a single shared curve carrying both colours.
    ax.plot(sizes, ir_pddl, color=p_pddl.color, marker=p_pddl.marker,
            linestyle="-", linewidth=4.0, markersize=7, alpha=0.55, zorder=4)
    ax.plot(sizes, ir_cp, color=p_cp.color, marker=p_cp.marker,
            linestyle="-", linewidth=1.3, markersize=3.2, zorder=5)

    # The Planner, dashed as in panel (a): it does not use an interface.
    p_plan = S.PIPE["Planner"]
    planner = D.PLANNER_IR_SIZES["by_size"]
    ax.plot(sizes, planner, color=p_plan.color, marker=p_plan.marker,
            linestyle="--", zorder=6)
    ax.annotate(f"{planner[-1]:.1f}", xy=(100, planner[-1]),
                xytext=(0, -12), textcoords="offset points", ha="center",
                fontsize=8.0, color=p_plan.color)

    ax.axhline(100.0, color=GOLD_RED, linestyle=":", linewidth=1.0, zorder=2)
    ax.text(106, 102.5, "Gold IR for both Formalizers", ha="right", va="bottom",
            fontsize=7.6, color=GOLD_RED, fontweight="bold")

    ax.text(40, 45, "Gain from NL IR", ha="center", va="center", fontsize=10,
            color=S.INK)
    ax.annotate(f"{ir_pddl[-1]:.1f}", xy=(100, ir_pddl[-1]),
                xytext=(0, 8), textcoords="offset points", ha="center",
                fontsize=8.0, color=S.INK)

    ax.set_xticks(sizes)
    ax.set_xticklabels([str(s) for s in sizes])
    ax.set_xlim(4, 108)
    ax.set_ylim(-6, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlabel("# of actions in the task graph")
    ax.set_title("(b) By task-graph size", pad=6, fontweight="bold")
    S.finish(ax)
    ax.tick_params(labelsize=9.5)
    ax.xaxis.label.set_fontweight("bold")


if __name__ == "__main__":
    main()
