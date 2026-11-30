"""Fig: plan accuracy per Robo Challenge split, offline and online.

A heatmap rather than 42 bars: the readable pattern is that the CP-SAT
Formalizer is uniformly high offline and collapses online, and that the two
other pipelines are already weak on the Hard splits offline. Per-split
differences are not statistically supported (20 tasks per split), so the
encoding deliberately does not invite comparing individual cells.

    python analysis/fig_robo_splits.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

import paperdata as D
import paperstyle as S

# White -> deep blue: monotone in luminance, so the figure also reads in
# greyscale and photocopies without losing the ordering.
CMAP = LinearSegmentedColormap.from_list(
    "paperseq", ["#FFFFFF", "#CFE0F2", "#7FAAD4", "#35699E", "#12305C"]
)

COL_LABELS = ["Easy", "Medium", "Station", "Temporal", "Multi-Agent",
              "Speedup", "Optimization", "Average"]


def main() -> None:
    D.check()
    S.apply()

    fig = plt.figure(figsize=(S.TEXT_WIDTH, 3.0))
    gs = fig.add_gridspec(2, 1, hspace=0.22,
                          height_ratios=[len(D.PIPELINES) + 0.85, len(D.PIPELINES)])
    ax_off = fig.add_subplot(gs[0, 0])
    ax_on = fig.add_subplot(gs[1, 0])

    _block(ax_off, "offline", "(a) Robo Challenge (Offline)",
           show_xticks=False, hard_bracket=True)
    _block(ax_on, "online", "(b) Online Robo Challenge",
           show_xticks=True)

    print(S.save(fig, "fig_robo_splits"))


def _block(ax, phase: str, title: str, show_xticks: bool,
           hard_bracket: bool = False) -> None:
    rows = [[*D.ROBO_BY_SPLIT[phase][k], D.ROBO_AVG[phase][k]]
            for k in D.PIPELINES]
    m = np.array(rows)

    ax.imshow(m, cmap=CMAP, vmin=0, vmax=100, aspect="auto")

    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m[i, j]
            ax.text(j, i, f"{v:.1f}",
                    ha="center", va="center", fontsize=8.6,
                    color="white" if v >= 62 else S.INK,
                    fontweight="bold" if j == m.shape[1] - 1 else "normal")

    # The Avg. column is a summary, not an eighth split.
    ax.axvline(6.5, color=S.INK, linewidth=1.0)
    for x in np.arange(-0.5, m.shape[1], 1.0):
        ax.axvline(x, color="white", linewidth=0.6)
    for y in np.arange(-0.5, m.shape[0], 1.0):
        ax.axhline(y, color="white", linewidth=0.8)

    ax.set_yticks(range(len(D.PIPELINES)))
    ax.set_yticklabels([S.PIPE[k].label.replace(" Formalizer", "\nFormalizer")
                        for k in D.PIPELINES], fontsize=7.4, linespacing=1.0)
    for label, key in zip(ax.get_yticklabels(), D.PIPELINES):
        label.set_color(S.PIPE[key].color)
    ax.set_xticks(range(len(COL_LABELS)))
    if show_xticks:
        ax.set_xticklabels(COL_LABELS, fontsize=7.6, fontweight="bold")
    else:
        ax.set_xticklabels([])
    ax.tick_params(length=0)
    for side in ("top", "right", "bottom", "left"):
        ax.spines[side].set_visible(False)

    if hard_bracket:
        ax.set_ylim(len(D.PIPELINES) - 0.5, -1.35)
        y = -0.78
        ax.plot([1.6, 6.4], [y, y], color=S.MUTED, linewidth=0.7,
                clip_on=False)
        for x in (1.6, 6.4):
            ax.plot([x, x], [y, y + 0.13], color=S.MUTED, linewidth=0.7,
                    clip_on=False)
        ax.text(4.0, y - 0.10, "Hard splits", ha="center", va="bottom",
                fontsize=9.0, color=S.MUTED)

    ax.set_title(title, y=1.0 if hard_bracket else None, pad=-6 if hard_bracket else 4, fontsize=10.0, loc="left", fontweight="bold")


if __name__ == "__main__":
    main()
