"""Shared figure style for the asynchronous-planning paper.

Import this before plotting so every figure agrees on colour, font and size:

    from paperstyle import PIPE, COL_WIDTH, apply, finish, save

One colour per pipeline, used identically in every figure. The palette is
Okabe-Ito derived (colourblind-safe) and the four entries are separated in
greyscale luminance as well as hue; colour is always paired with a distinct
marker so the figures survive black-and-white printing.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ACL/NAACL two-column geometry, in inches.
COL_WIDTH = 3.17
TEXT_WIDTH = 6.30

FIGURES_DIR = Path("/Users/jiayizx/Desktop/NAACL-Async-Planning-Copy-/figures")


class Pipe:
    """Canonical appearance of one pipeline."""

    def __init__(self, label: str, color: str, marker: str, linestyle: str = "-"):
        self.label = label
        self.color = color
        self.marker = marker
        self.linestyle = linestyle

    @property
    def kw(self) -> dict:
        return {
            "color": self.color,
            "marker": self.marker,
            "linestyle": self.linestyle,
            "label": self.label,
        }


# Keys match paperdata.PIPELINES, plus the repair variant.
PIPE = {
    "Planner": Pipe("Planner", "#1F3B73", "o"),
    "PDDL2.1": Pipe("PDDL2.1 Formalizer", "#E69F00", "s"),
    "CP-SAT": Pipe("CP-SAT Formalizer", "#009E73", "^"),
    "repair": Pipe("State-aware repair", "#CC79A7", "D", "--"),
}

# Neutral inks for reference lines, gold/ceiling markers and annotation.
INK = "#2B2B2B"
MUTED = "#8A8A8A"
FAINT = "#D9D9D9"


def apply() -> None:
    """Install the paper's rcParams. Call once, before creating figures."""
    plt.rcParams.update(
        {
            # Type 42 keeps text as embedded TrueType; Type 3 is rejected by
            # several submission checkers.
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "font.family": "serif",
            "font.serif": [
                "Times New Roman",
                "Times",
                "Nimbus Roman",
                "DejaVu Serif",
            ],
            "mathtext.fontset": "stix",
            "font.size": 8.5,
            "axes.titlesize": 9.0,
            "axes.labelsize": 9.0,
            "xtick.labelsize": 8.0,
            "ytick.labelsize": 8.0,
            "legend.fontsize": 8.0,
            "figure.titlesize": 9.5,
            "axes.linewidth": 0.7,
            "axes.edgecolor": INK,
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "xtick.major.width": 0.7,
            "ytick.major.width": 0.7,
            "xtick.major.size": 2.5,
            "ytick.major.size": 2.5,
            "lines.linewidth": 1.5,
            "lines.markersize": 4.0,
            "lines.markeredgewidth": 0.0,
            "legend.frameon": False,
            "legend.handlelength": 1.8,
            "legend.columnspacing": 1.2,
            "legend.handletextpad": 0.5,
            "figure.dpi": 200,
            "savefig.dpi": 200,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.01,
        }
    )


def finish(ax, ygrid: bool = True, ylabel: str | None = None) -> None:
    """Strip chart junk: no top/right spines, y-grid only, grid behind data."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if ygrid:
        ax.yaxis.grid(True, color=FAINT, linewidth=0.6, zorder=0)
        ax.xaxis.grid(False)
        ax.set_axisbelow(True)
    if ylabel is not None:
        ax.set_ylabel(ylabel)


def save(fig, name: str, also_png: bool = True) -> Path:
    """Write the figure into the paper's figures/ directory as PDF (+ PNG)."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    pdf = FIGURES_DIR / f"{name}.pdf"
    fig.savefig(pdf)
    if also_png:
        fig.savefig(Path(__file__).parent / "figures" / f"{name}.png")
    plt.close(fig)
    return pdf
