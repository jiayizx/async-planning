"""Fig: maintaining the specification vs. re-deriving it after each event.

Offline -> online one-shot re-formalization -> online state-aware repair.
Repair exists only for the CP-SAT Formalizer. Faint lines are the four
individual models (CP-SAT Formalizer): one-shot online is wildly
model-dependent (3.6-71.4), repair is not (80.7-82.9). Vertical bars are task-cluster bootstrap 95%
intervals of each mean.

    python analysis/fig_state_aware.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt

import paperdata as D
import paperstyle as S

X_OFF, X_ON, X_REP = 0, 1, 2


def main() -> None:
    D.check()
    S.apply()

    fig, ax = plt.subplots(figsize=(S.COL_WIDTH, 2.45))
    _panel(ax)
    print(S.save(fig, "fig_state_aware"))


def _ci(key: str, phase: str):
    lo, hi = D.CI["Robo Challenge" if phase == "offline"
                   else "Online Robo Challenge"][key][1:]
    return lo, hi


def _panel(ax) -> None:
    for key in D.PIPELINES:
        p = S.PIPE[key]
        off, on = D.ROBO_AVG["offline"][key], D.ROBO_AVG["online"][key]
        ax.plot([X_OFF, X_ON], [off, on], color=p.color, marker=p.marker,
                zorder=3, label=p.label)
        for x, phase in ((X_OFF, "offline"), (X_ON, "online")):
            lo, hi = _ci(key, phase)
            ax.plot([x, x], [lo, hi], color=p.color, linewidth=1.0, zorder=2)

    # Repair keeps the CP-SAT specification current instead of rebuilding it.
    p_cp, p_rep = S.PIPE["CP-SAT"], S.PIPE["repair"]
    on = D.ROBO_AVG["online"]["CP-SAT"]
    rep = D.ROBO_AVG["repair"]
    ax.plot([X_ON, X_REP], [on, rep], color=p_rep.color,
            linestyle=p_rep.linestyle, marker=p_rep.marker, markevery=[1],
            zorder=3, label=p_rep.label)
    lo, hi = D.CI["Online Robo Challenge"]["State-aware repair"][1:]
    ax.plot([X_REP, X_REP], [lo, hi], color=p_rep.color, linewidth=1.0,
            zorder=2)

    # Per-model trajectories behind the mean: one-shot online fans out across
    # models, repair pulls them back together.
    for m in D.MODELS:
        r = D.ROBO_COMBINED[m]
        ys = [r["offline"][2], r["online"][2], r["repair"]]
        ax.plot([X_OFF, X_ON, X_REP], ys, color=p_cp.color, alpha=0.35,
                linewidth=0.8, marker="o", markersize=2.2, zorder=2)

    # The gain is labelled on the repair segment itself; the interval belongs
    # to the repair mean and is already drawn as its error bar.
    xa = X_REP + 0.10
    ax.annotate("", xy=(xa, rep), xytext=(xa, on),
                arrowprops=dict(arrowstyle="<->", color=S.INK, lw=0.8,
                                shrinkA=0, shrinkB=0))
    ax.text(xa + 0.05, (on + rep) / 2, f"+{rep - on:.1f} pt",
            ha="left", va="center", fontsize=8.0, color=S.INK,
            fontweight="bold")
    ax.annotate(f"{rep:.1f}", (X_REP, rep), textcoords="offset points",
                xytext=(-6, 5), ha="right", fontsize=8.0, color=p_rep.color,
                fontweight="bold")
    ax.annotate(f"{on:.1f}", (X_ON, on), textcoords="offset points",
                xytext=(0, 8), ha="center", va="bottom", fontsize=8.0,
                color=p_cp.color, fontweight="bold")

    ax.set_xticks([X_OFF, X_ON, X_REP])
    ax.set_xticklabels(["Offline", "Online\n(One-shot)", "Online\n(State-aware repair)"])
    ax.set_xlim(-0.3, 2.62)
    ax.set_ylim(-6, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    S.finish(ax, ylabel="Plan accuracy (%)")
    ax.yaxis.labelpad = 1
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2,
              labelspacing=0.3, columnspacing=1.0, handlelength=1.6,
              prop={"weight": "bold", "size": 7.6})


if __name__ == "__main__":
    main()
