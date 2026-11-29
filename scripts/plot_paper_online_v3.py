#!/usr/bin/env python3
"""Render manuscript Figures 4 and 5 from audited statistics, with explicit provenance.

Offline statistics come from docs/pddl_replay_paper_2026-09-19.json:
Planner and CP-SAT retain the validated evaluations, and PDDL2.1 uses the
corrected OPTIC result. Online episodes use the true-event and protocol checks
in docs/paper_evaluation_stats_2026-09-19.json. No model or solver is called.

Presentation is recovered from the submitted PDF (7011_Robust_Asynchronous_Plann.pdf)
so that both figures match the rest of the manuscript:

  serif face    Times New Roman; STIXGeneral is substituted here because it is
                Times-metric-compatible and ships with matplotlib
  bar widths    the submitted bars touch within a group; we leave a gap instead
  grid          the submitted figures draw #b0b0b0 hairlines over the bars; we
                drop them, so the panels carry no grid at all
  bar fills     Planner  #d0d0d0 (edge #8c8c8c)
                PDDL2.1  #f5d08a (edge #c9781a)
                CP-SAT   #a8c9ef (edge #2a6aaa)
                repair   #dab1da (edge #6c3baa)
  Figure 4      453.5 x 227.2 pt printed (\textwidth, figure*), drawn at 8.30 x 4.16 in
  Figure 5      218.6 x 110.1 pt printed (\columnwidth), drawn at 4.71 x 2.37 in
  type sizes    chosen so the printed sizes match the submitted PDF.  Figure 4:
                6.07 pt bar labels, 6.35 pt x ticks, 8.4 pt y ticks and legend,
                9.34 pt axis label, 7.94 pt bold titles and panel tags.  Figure 5:
                5.15 pt bar and x-tick labels, 5.8 pt y ticks, 5.48 pt legend,
                6.44 pt axis label

Usage:
    python3 scripts/plot_paper_online_v3.py
"""
import json
import os
from pathlib import Path
import shutil

os.environ.setdefault('MPLCONFIGDIR', '/tmp/async-planning-mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
STATS = 'docs/paper_evaluation_stats_2026-09-19.json'

GREY, ORANGE, BLUE, PURPLE = '#d0d0d0', '#f5d08a', '#a8c9ef', '#dab1da'
EDGES = {GREY: '#8c8c8c', ORANGE: '#c9781a', BLUE: '#2a6aaa', PURPLE: '#6c3baa'}
BAR_EDGE_LW = 0.6

METHODS = ['Planner', 'PDDL2.1', 'CP-SAT']
LEGEND_NAMES = ['Planner', 'PDDL2.1 Formalizer', 'CP-SAT Formalizer']
COLORS = [GREY, ORANGE, BLUE]

SPLITS = ['easy', 'medium', 'hard_station', 'hard_temporal',
          'hard_multiagent', 'hard_optimization', 'hard_speedup']
SPLIT_NAMES = ['Easy', 'Medium', 'Hard\nStation', 'Hard\nTemporal',
               'Hard\nMulti-Agent', 'Hard\nOptimization', 'Hard\nHigh-Speedup']

# Figure 4 is a figure*: 453.5 pt printed from an 8.30 in canvas.
FIG4_SIZE = (8.30, 4.16)
FIG4_SCALE = 453.5 / (FIG4_SIZE[0] * 72)
# Figure 5 is a single column: 218.6 pt printed from a 4.71 in canvas.
FIG5_SIZE = (4.71, 2.37)
FIG5_SCALE = 218.6 / (FIG5_SIZE[0] * 72)


def base_rc(scale, xtick_pt, ytick_pt, label_pt, legend_pt):
    """rcParams whose printed type sizes match the submitted PDF."""
    return {
        'font.family': 'serif',
        'font.serif': ['STIXGeneral', 'Times New Roman', 'DejaVu Serif'],
        'mathtext.fontset': 'stix',
        'font.size': ytick_pt / scale,
        'axes.labelsize': label_pt / scale,
        'xtick.labelsize': xtick_pt / scale,
        'ytick.labelsize': ytick_pt / scale,
        'legend.fontsize': legend_pt / scale,
        'axes.linewidth': 0.6 / scale,
        'xtick.major.width': 0.6 / scale,
        'ytick.major.width': 0.6 / scale,
        'xtick.major.size': 2.0 / scale,
        'ytick.major.size': 2.0 / scale,
        'pdf.fonttype': 42,
    }


def ordered_keys(by_stratum):
    """Split keys in manuscript order; task IDs keep the historical spellings."""
    keys = list(by_stratum)
    out = []
    for split in SPLITS:
        found = [k for k in keys
                 if k.removeprefix('online_') == split
                 or (split == 'hard_speedup' and k.removeprefix('online_') == 'hard_high_speedup')]
        assert len(found) == 1, (split, keys)
        out.append(found[0])
    return out


def figure4(stats, out_stem):
    """Plan accuracy by split, Robo Challenge (a) offline and (b) online."""
    scale = FIG4_SCALE
    plt.rcParams.update(base_rc(scale, xtick_pt=6.35, ytick_pt=8.4,
                                label_pt=9.34, legend_pt=8.4))
    bar_pt = 6.07 / scale
    title_pt = 7.94 / scale

    fig, axes = plt.subplots(2, 1, figsize=FIG4_SIZE, sharex=True)
    panels = [(axes[0], '(a)', 'Robo Challenge (offline)', stats['offline']),
              (axes[1], '(b)', 'Online Robo Challenge', stats['online'])]
    for ax, tag, title, data in panels:
        keys = ordered_keys(data['by_stratum'])
        for j, (method, color, name) in enumerate(zip(METHODS, COLORS, LEGEND_NAMES)):
            vals = [data['by_stratum'][k][method]['estimate'] for k in keys]
            bars = ax.bar(np.arange(7) + (j - 1) * 0.27, vals, width=0.20, label=name,
                          color=color, edgecolor=EDGES[color], linewidth=BAR_EDGE_LW / scale)
            ax.bar_label(bars, fmt='%.1f', padding=1.0 / scale, fontsize=bar_pt)
        ax.set_ylabel('Plan accuracy (%)')
        ax.set_ylim(0, 118)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_title(title, fontsize=title_pt, fontweight='bold', pad=3.0 / scale)
        ax.text(-0.052, 1.0, tag, transform=ax.transAxes, fontsize=title_pt,
                fontweight='bold', ha='left', va='bottom')
        ax.spines[['top', 'right']].set_visible(False)
        ax.tick_params(axis='x', length=0)
    axes[1].set_xticks(np.arange(7), SPLIT_NAMES)
    axes[1].set_xlim(-0.6, 6.6)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=3, loc='upper center',
               bbox_to_anchor=(0.5, 1.0), handlelength=1.2, handleheight=1.0,
               columnspacing=3.0, handletextpad=0.6)
    fig.tight_layout(rect=(0, 0, 1, 0.935), h_pad=1.0)
    for ext in ('pdf', 'png'):
        fig.savefig(f'{out_stem}.{ext}', dpi=300)
    plt.close(fig)


def figure5(stats, out_stem):
    """Average plan accuracy: offline, online one-shot, online state-aware repair."""
    scale = FIG5_SCALE
    plt.rcParams.update(base_rc(scale, xtick_pt=5.15, ytick_pt=5.8,
                                label_pt=6.44, legend_pt=5.48))
    bar_pt = 5.15 / scale

    off = stats['offline']['aggregate']
    on = stats['online']['aggregate']
    groups = [
        # (bar centre, value, colour, legend name or None to reuse an earlier handle)
        (0.0, off['Planner']['estimate'], GREY, 'Planner'),
        (1.0, off['PDDL2.1']['estimate'], ORANGE, 'PDDL2.1\nFormalizer'),
        (2.0, off['CP-SAT']['estimate'], BLUE, 'CP-SAT\nFormalizer'),
        (4.7, on['Planner']['estimate'], GREY, None),
        (5.7, on['PDDL2.1']['estimate'], ORANGE, None),
        (6.7, on['CP-SAT']['estimate'], BLUE, None),
        (8.3, on['State-aware repair']['estimate'], PURPLE, 'State-aware\nCP-SAT'),
    ]
    fig, ax = plt.subplots(figsize=FIG5_SIZE)
    for x, value, color, name in groups:
        kwargs = {'label': name} if name else {}
        bars = ax.bar(x, value, width=0.7, color=color, edgecolor=EDGES[color],
                      linewidth=BAR_EDGE_LW / scale, **kwargs)
        ax.bar_label(bars, fmt='%.1f', padding=1.0 / scale, fontsize=bar_pt)

    online_cpsat = on['CP-SAT']['estimate']
    repair = on['State-aware repair']['estimate']
    ax.annotate('', xy=(8.3 - 0.25, repair - 2), xytext=(6.7 + 0.25, online_cpsat + 6),
                arrowprops=dict(arrowstyle='-|>', color=EDGES[PURPLE],
                                linewidth=0.8 / scale, mutation_scale=4.0 / scale,
                                shrinkA=0, shrinkB=0))
    ax.text(6.35, online_cpsat + 26, f'+{repair - online_cpsat:.1f} pts',
            color=EDGES[PURPLE], fontsize=bar_pt, fontweight='bold', ha='left', va='bottom')

    ax.set_ylabel('Plan accuracy (%)')
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks([1.0, 5.7, 8.3],
                  ['Offline\nRobo Challenge', 'Online\n(one-shot)', 'Online\n(state-aware repair)'])
    ax.set_xlim(-0.8, 9.1)
    ax.spines[['top', 'right']].set_visible(False)
    ax.tick_params(axis='x', length=0)

    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=4, loc='upper center',
               bbox_to_anchor=(0.52, 1.01), handlelength=1.0, handleheight=0.9,
               columnspacing=1.0, handletextpad=0.5)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    for ext in ('pdf', 'png'):
        fig.savefig(f'{out_stem}.{ext}', dpi=300)
    plt.close(fig)


def main():
    stats = json.loads((ROOT / STATS).read_text())
    primary = json.loads((ROOT / 'docs/pddl_replay_paper_2026-09-19.json').read_text())
    stats['offline'] = primary['robo_primary_statistics']
    assert abs(stats['offline']['aggregate']['PDDL2.1']['estimate'] - 51.25) < 1e-9
    figure4(stats, str(ROOT / 'docs/paper_robo_splits_v3'))
    figure5(stats, str(ROOT / 'docs/paper_state_aware_v3'))
    # Figure 3 (fig1_scaling.pdf) is owned by scripts/plot_fig1_scaling.py, which
    # writes it directly; copying the older docs/ render here would undo that.
    for source, target in [('paper_robo_splits_v3.pdf', 'fig2_robo_splits.pdf'),
                           ('paper_state_aware_v3.pdf', 'fig5_state_aware.pdf')]:
        (ROOT / 'paper_outputs/figures').mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'docs' / source, ROOT / 'paper_outputs/figures' / target)
    print('Updated Figures 4 and 5 from audited statistics.')


if __name__ == '__main__':
    main()
