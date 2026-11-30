"""Fig: plan accuracy as the task graph grows, 5 -> 100 actions.

Panel (a) the four-model average over the 12 sampled sizes. Panel (b) the
same three pipelines per model, because whether *Planner* scales is
model-dependent and that is invisible in the average.

    python analysis/fig_scaling.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt

import paperdata as D
import paperstyle as S


def main() -> None:
    D.check()
    S.apply()

    fig = plt.figure(figsize=(S.TEXT_WIDTH, 2.62))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.30, 1.0, 1.0],
                          wspace=0.24, hspace=0.42)
    ax_a = fig.add_subplot(gs[:, 0])
    axes_b = [fig.add_subplot(gs[r, c]) for r in (0, 1) for c in (1, 2)]

    _panel_avg(ax_a)
    _panel_models(fig, axes_b)

    handles, labels = ax_a.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=len(labels),
               bbox_to_anchor=(0.5, 1.02), frameon=False, prop={"weight": "bold"})
    fig.subplots_adjust(top=0.86)

    print(S.save(fig, "fig_scaling", also_png=False))


def _panel_avg(ax) -> None:
    sizes = D.SIZES

    for key in D.PIPELINES:
        p = S.PIPE[key]
        ax.plot(sizes, D.PLAN_ACCURACY_AVG[key], color=p.color,
                marker=p.marker, zorder=3, label=p.label)

    # Endpoints, so the reader does not have to read them off the axis.
    for key, dy_lo, dy_hi in (("Planner", 9, -12), ("PDDL2.1", -12, -12),
                              ("CP-SAT", -12, 8)):
        row = D.PLAN_ACCURACY_AVG[key]
        c = S.PIPE[key].color
        ax.annotate(f"{row[0]:.1f}", (sizes[0], row[0]), textcoords="offset points",
                    xytext=(-3 if key == "PDDL2.1" else 2, dy_lo), ha="left", fontsize=8.0, color=c)
        ax.annotate(f"{row[-1]:.1f}", (sizes[-1], row[-1]), textcoords="offset points",
                    xytext=(-2, dy_hi), ha="right", fontsize=8.0, color=c)

    ax.set_xticks([5, 20, 40, 60, 80, 100])
    # Minor ticks mark the sizes actually sampled.
    ax.set_xticks(sizes, minor=True)
    ax.tick_params(axis="x", which="minor", length=1.5, color=S.MUTED)
    ax.set_xlim(0, 105)
    ax.set_ylim(-8, 114)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlabel("# of actions in the task graph")
    ax.set_title("(a) Four-model average", pad=3, fontsize=8.0, fontweight="bold")
    S.finish(ax, ylabel="Plan accuracy (%)")
    ax.yaxis.labelpad = 1


def _panel_models(fig, axes) -> None:
    sizes = D.SIZES

    for ax, model, letter in zip(axes, D.MODELS, "bcde"):
        for key in D.PIPELINES:
            p = S.PIPE[key]
            ax.plot(sizes, D.PLAN_ACCURACY[key][model], color=p.color,
                    marker=p.marker, markersize=2.6, linewidth=1.1, zorder=3)
        ax.set_xticks([5, 50, 100])
        ax.set_xlim(0, 105)
        ax.set_ylim(-8, 114)
        ax.set_yticks([0, 50, 100])
        ax.set_title(f"({letter}) {model}", pad=3, fontsize=8.0, fontweight="bold")
        S.finish(ax)
        ax.tick_params(labelsize=7.0)



if __name__ == "__main__":
    main()
