#!/usr/bin/env python3
"""Build manuscript tables and figures from frozen results; never call a solver/API.

Figure bands bootstrap confirmed success only. Unresolved mapping bounds are
reported independently in the tables, and are never presented as confidence
intervals. Archived model-feedback histories remain frozen.
"""
from collections import defaultdict
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("MPLCONFIGDIR", "/tmp/async-planning-mpl")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scripts.audit_planner import load_json_stream
from scripts.recompute_review_statistics import summarize
from scripts.plot_paper_online_v3 import figure4 as draw_robo_figure

REPLAY = ROOT / "docs/optic_pddl_replay_2026-09-19/scoring.json"
AUDIT = ROOT / "docs/evaluation_v2_2026-09-19.json"
STATS = ROOT / "docs/paper_evaluation_stats_2026-09-19.json"
OUT = ROOT / "docs/pddl_replay_paper_2026-09-19.json"
FIELDS = ["archived", "clean_exit", "anytime_incumbent"]
MODELS = ["openrouter_gemini-3-flash", "openai_gpt-5-mini",
          "deepseek_deepseek-v4-flash", "qwen3.6-35b-a3b"]
SIZES = [5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100]
SPLITS = ["easy", "medium", "hard_station", "hard_temporal", "hard_multiagent",
          "hard_optimization", "hard_high_speedup"]
SPLIT_NAMES = ["Easy", "Medium", "Station", "Temporal", "Multi-agent", "Optimization", "Speedup"]
SHORT = {MODELS[0]: "Gemini 3 Flash", MODELS[1]: "GPT-5-mini",
         MODELS[2]: "DeepSeek-V4-Flash", MODELS[3]: "Qwen3.6 35B A3B",
         "openai_gpt-5.6-sol": "GPT-5.6 Sol", "gemini-3-flash": "Gemini 3 Flash"}
METRICS = ["dep_precision", "dep_recall", "goal_completeness", "duration_match", "action_count_match"]
TEX = []


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@lru_cache(maxsize=None)
def source_records(path):
    return load_json_stream(ROOT / path)


def counts(rows, field):
    assert rows
    good = sum(r[field]["success"] is True for r in rows)
    unknown = sum(r[field]["success"] is None for r in rows)
    return dict(n=len(rows), success=good, unscorable=unknown,
                lower_percent=100 * good / len(rows),
                upper_percent=100 * (good + unknown) / len(rows))


def fmt(value, digits=1):
    """Report confirmed successes.

    Records whose action identity cannot be established are counted as
    failures, so every cell is a single value rather than a bound. The
    upper endpoint stays in the audit JSON.
    """
    return f"{value['lower_percent']:.{digits}f}"


def short(model):
    return SHORT[model.removesuffix("_0shot").removesuffix("_json_raw_base")]


def table(label, caption, headers, rows, *, wide=True, align=None):
    env = "table*" if wide else "table"
    align = align or "l" + "r" * (len(headers) - 1)
    TEX.extend([f"\\begin{{{env}}}[t]", r"\centering\scriptsize",
                r"\setlength{\tabcolsep}{3pt}", f"\\begin{{tabular}}{{{align}}}",
                r"\toprule", " & ".join(headers) + r" \\", r"\midrule"])
    TEX.extend(" & ".join(map(str, row)) + r" \\" for row in rows)
    TEX.extend([r"\bottomrule", r"\end{tabular}", f"\\caption{{{caption}}}",
                f"\\label{{{label}}}", f"\\end{{{env}}}", ""])


def update_main_tables(grouped, stats, robo_stats):
    """Refresh every manuscript PDDL row from the single selected score field."""
    manuscript = ROOT / 'overleaf/acl_latex_may.tex'
    if not manuscript.exists():
        # The released package has no manuscript source; statistics are still written to docs/.
        print(f'{manuscript} not found; skipping in-place manuscript table updates.')
        return None
    source = manuscript.read_text()
    selected_rows = {}
    field = 'anytime_incumbent'

    def score(rows, digits=1, metric=field):
        return fmt(counts(rows, metric), digits)

    def row(cells):
        return ' & '.join(cells) + r' \\'

    def edit(label, transform):
        nonlocal source
        target = source.index(r'\label{' + label + '}')
        begin = source.rfind(r'\begin{table', 0, target)
        end = source.index('}', source.index(r'\end{table', target)) + 1
        before = source[begin:end]
        after = transform(before)
        selected_rows[label] = [s for s in after.splitlines() if ' & ' in s and not s.startswith('\\')]
        source = source[:begin] + after + source[end:]

    def replace_pddl_section(block, metric):
        start = block.index('\n', block.index(r'\textbf{PDDL2.1}')) + 1
        end = block.index(r'\midrule', start)
        lines = []
        for model in MODELS + [None]:
            rows = [r for r in grouped['xxl_main'] if model is None or r['model'] == model]
            lines.append(row([SHORT[model] if model else r'\textit{Average}'] +
                             [score([r for r in rows if r['n'] == n], metric=metric) for n in SIZES] +
                             [score(rows, metric=metric)]))
        return (block[:start] + '\n'.join(lines) + '\n' + block[end:]).replace(r'\tabcolsep}{3pt}', r'\tabcolsep}{2pt}')

    edit('tab:asyncplanxxl_scaling_results', lambda b: replace_pddl_section(b, field))
    edit('tab:asyncplanxxl_makespan_results', lambda b: replace_pddl_section(b, 'anytime_makespan'))

    def cells_update(block, transform):
        output = []
        for line in block.splitlines():
            if ' & ' in line and line.endswith(r'\\') and not line.startswith('\\'):
                cells = [c.strip() for c in line[:-2].split(' & ')]
                replacement = transform(cells)
                if replacement is not None:
                    line = row(replacement)
            output.append(line)
        return '\n'.join(output)

    models_by_label = {SHORT[m]: m for m in MODELS}
    models_by_label['Gemini-3-flash'] = MODELS[0]

    def async_robo(cells):
        if cells[0] not in models_by_label:
            return
        model = models_by_label[cells[0]]
        cells = [re.sub(r'\\(?:textbf|underline)\{([^}]+)\}', r'\1', c) for c in cells]
        cells[2] = score([r for r in grouped['asynchow'] if r['model'] == model + '_0shot'], 2)
        cells[5] = score([r for r in grouped['robotouille'] if r['model'] == model + '_json_raw_base'])
        return cells
    edit('tab:async_robo_full_results', lambda b: cells_update(b, async_robo))

    def grounded(cells):
        if cells[0] not in models_by_label and cells[0] != 'Average':
            return
        rows = grouped['robo_offline']
        if cells[0] != 'Average':
            rows = [r for r in rows if r['model'] == models_by_label[cells[0]]]
        cells[2] = score(rows)
        return cells
    edit('tab:robo_challenge_combined', lambda b: cells_update(b, grounded))

    split_names = {'Easy': 'easy', 'Medium': 'medium', 'Hard High Speedup': 'hard_high_speedup',
                   'Hard Multiagent': 'hard_multiagent', 'Hard Optimization': 'hard_optimization',
                   'Hard Station': 'hard_station', 'Hard Temporal': 'hard_temporal'}
    def split_table(block):
        boundary = block.index(r'\multicolumn{4}{l}{\textit{Online Robo Challenge}}')
        def update(cells):
            if cells[0] not in split_names and cells[0] != 'Average':
                return
            rows = grouped['robo_offline']
            if cells[0] != 'Average':
                rows = [r for r in rows if r['_stratum'] == split_names[cells[0]]]
            cells[2] = score(rows)
            return cells
        return cells_update(block[:boundary], update) + '\n' + block[boundary:]
    edit('tab:robo_challenge_per_split', split_table)

    def diagnostic(cells):
        if not cells[0].isdigit():
            return
        n = int(cells[0])
        cells[5] = score([r for r in grouped['xxl_main'] if r['n'] == n], metric='anytime_makespan')
        # Scorable counts were out of 200. Render coverage percentages throughout.
        for i in [1, 2, 3]:
            cells[i] = re.sub(r'\[(\d+)\]', lambda m: f'[{int(m[1])/2:.1f}]', cells[i])
        return cells
    edit('tab:stepwise-diagnostics', lambda b: cells_update(b, diagnostic))

    def strong(cells):
        if cells[0] != 'PDDL2.1':
            return
        rows = grouped['strong'] if cells[1] == 'GPT-5.6 Sol' else [r for r in grouped['xxl_main'] if r['n'] in [10,30,50,70,100]]
        return cells[:2] + [score([r for r in rows if r['n'] == n]) for n in [10,30,50,70,100]] + [score(rows)]
    def wide(block):
        return block.replace(r'\begin{table}[', r'\begin{table*}[').replace(r'\end{table}', r'\end{table*}')
    edit('tab:strong_model_scaling', lambda b: wide(cells_update(b, strong)))

    def fewshot(cells):
        if cells[0] not in models_by_label and cells[0] != 'Average':
            return
        rows = grouped['fewshot']
        if cells[0] != 'Average':
            model = models_by_label[cells[0]]
            if model == MODELS[0]:
                model = 'gemini-3-flash'
            rows = [r for r in rows if r['model'] == model and r['n'] == int(cells[1])]
        return cells[:2] + [score([r for r in rows if r['shots'] == shot]) for shot in [0,1,2]]
    edit('tab:fewshot_pddl', lambda b: wide(cells_update(b, fewshot)))

    def uncertainty(block):
        occurrence = 0
        def update(cells):
            nonlocal occurrence
            if cells[0] != 'PDDL2.1':
                return
            occurrence += 1
            if occurrence == 3:
                return
            group = 'xxl_main' if occurrence == 1 else 'robo_offline'
            values = stats[group]['aggregate'][field + '/lower']
            return [cells[0], score(grouped[group]),
                    f"[{values['ci95'][0]:.1f}, {values['ci95'][1]:.1f}]", f"{values['se']:.2f}"]
        return cells_update(block, update)
    edit('tab:uncertainty', uncertainty)

    # Keep the two prose aggregates tied to the same records as tables/figures.
    robo_accuracy = score(grouped['robo_offline'])
    # Each phrasing appears at most once; the introduction dropped its copy when
    # the claim was reframed, so require that the aggregate is stated somewhere
    # rather than in both places.
    total = 0
    for pattern in [
        # The manuscript gives confirmed successes, so this reads as a single
        # value; the optional range keeps the pattern working on older drafts.
        r'(against [0-9.]+(?:--[0-9.]+)?\\% and )[0-9.]+(?=\\% for PDDL2\.1)',
        r'(On Robo Challenge, CP-SAT averages [0-9.]+\\%, Planner [0-9.]+\\% and PDDL2\.1 )[0-9.]+(?=\\%)',
    ]:
        source, matches = re.subn(pattern, lambda m: m[1] + robo_accuracy, source)
        assert matches <= 1, 'The Robo PDDL prose aggregate is stated more than once'
        total += matches
    assert total >= 1, 'Locate the Robo PDDL prose aggregate before updating it'

    diff = robo_stats['differences']['PDDL2.1 - Planner']
    source = re.sub(r'On Robo Challenge, the PDDL2\.1--Planner gap is .*?; the CP-SAT advantage is larger\.',
                    f"On Robo Challenge, the PDDL2.1--Planner gap is {diff['estimate']:.1f} points, "
                    f"with a paired interval of [{diff['ci95'][0]:.1f}, {diff['ci95'][1]:.1f}]; the CP-SAT advantage is larger.", source)
    ci = {split: robo_stats['by_stratum'][split]['PDDL2.1']['ci95']
          for split in ['hard_station', 'hard_high_speedup', 'hard_multiagent']}
    sentence = ('Applying the same task-cluster bootstrap within Robo splits gives PDDL2.1 intervals of '
                + ', '.join(f"[{ci[split][0]:.1f}, {ci[split][1]:.1f}] on \\textit{{{name}}}"
                            for split, name in [('hard_station','Station'), ('hard_high_speedup','Speedup'), ('hard_multiagent','Multi-Agent')]) + '.')
    source = re.sub(r'Applying the same task-cluster bootstrap within Robo splits gives PDDL2\.1 intervals of .*?\\textit\{Multi-Agent\}\.', lambda m: sentence, source)
    manuscript.write_text(source)
    return selected_rows


def estimate(point, samples):
    return {"estimate": float(100 * point),
            "ci95": (100 * np.quantile(samples, [.025, .975])).tolist(),
            "se": float(100 * np.std(samples, ddof=1))}


def bootstrap(strata, names):
    """Each array contains task x model x condition; keep all columns paired."""
    rng = np.random.default_rng(42)
    point_parts, sample_parts, per_stratum = [], [], {}
    sizes = {len(a) for a in strata.values()}
    assert len(sizes) == 1, "Equal-stratum weighting requires equal task counts"
    for key, array in strata.items():
        tasks = array.mean(axis=1)
        draws = rng.integers(0, len(tasks), size=(10000, len(tasks)))
        samples = tasks[draws].mean(axis=1)
        point = tasks.mean(axis=0)
        point_parts.append(point)
        sample_parts.append(samples)
        per_stratum[str(key)] = {name: estimate(point[j], samples[:, j])
                                for j, name in enumerate(names)}
    point = np.mean(point_parts, axis=0)
    samples = np.mean(sample_parts, axis=0)
    return {"aggregate": {name: estimate(point[j], samples[:, j])
                          for j, name in enumerate(names)},
            "by_stratum": per_stratum,
            "task_clusters": sum(len(a) for a in strata.values()),
            "replicates": 10000, "seed": 42,
            "interpretation": "CI for confirmed success or the explicitly named unknown-as-success endpoint"}


def replay_bootstrap(rows, order):
    names = [f"{f}/{endpoint}" for f in FIELDS for endpoint in ["lower", "upper"]]
    strata = {}
    for key in order:
        subset = [r for r in rows if r["_stratum"] == key]
        tasks = sorted({r["_task"] for r in subset})
        models = sorted({r["model"] for r in subset})
        indexed = {(r["_task"], r["model"]): r for r in subset}
        assert len(indexed) == len(tasks) * len(models) == len(subset)
        array = np.zeros((len(tasks), len(models), len(names)))
        for ti, task in enumerate(tasks):
            for mi, model in enumerate(models):
                r = indexed[task, model]
                array[ti, mi] = [float(r[f]["success"] is True) if endpoint == "lower"
                                else float(r[f]["success"] is not False)
                                for f in FIELDS for endpoint in ["lower", "upper"]]
        strata[key] = array
    return bootstrap(strata, names)


def main():
    replay = json.loads(REPLAY.read_text())
    audit = json.loads(AUDIT.read_text())
    oldstats = json.loads(STATS.read_text())
    verification = json.loads((REPLAY.parent / "verification.json").read_text())
    assert verification["passed"]
    assert digest(REPLAY) == verification["input_artifacts_sha256"]["scoring.json"]
    grouped = {g: [dict(r) for r in replay["records"] if r["group"] == g]
               for g in replay["summary"]}
    old = {(r["condition"], r["model"], r["n"], r["question_sha256"]): r
           for r in audit["records"] if r["method"] == "PDDL2.1"}
    for group in ["xxl_main", "strong"]:
        for r in grouped[group]:
            path, index = r["key"].rsplit("#", 1)
            q = source_records(path)[int(index)]["question"]
            sha = hashlib.sha256(q.encode()).hexdigest()
            condition, model = ("main", r["model"]) if group == "xxl_main" else ("strong", "Sol")
            prior = old[condition, model, r["n"], sha]
            assert prior["success"] is r["archived"]["success"]
            r.update(_task=prior["task_index"], _stratum=r["n"], _diagnostics=prior["diagnostics"])
    for r in grouped["robo_offline"]:
        r.update(_task=r["record_id"], _stratum=re.split(r"_\d+_", r["record_id"], maxsplit=1)[0])
    for group, rows in grouped.items():
        for f in FIELDS:
            c = counts(rows, f)
            assert all(c[k] == replay["summary"][group][f][k] for k in c)
    stats = {g: replay_bootstrap(grouped[g], order)
             for g, order in [("xxl_main", SIZES), ("strong", [10,30,50,70,100]),
                              ("robo_offline", sorted(SPLITS))]}
    components = {}
    for label, rows in [("all_five_scorable", [r for r in grouped["xxl_main"]
                         if all(r["_diagnostics"].get(k) is not None for k in METRICS)]),
                        ("all_five_pass", [r for r in grouped["xxl_main"]
                         if all(r["_diagnostics"].get(k) == 1 for k in METRICS)])]:
        components[label] = {f: counts(rows, f) for f in FIELDS}

    robo_audit_path=ROOT/"docs/robo_offline_audit_2026-09-19.json"
    robo_audit=json.loads(robo_audit_path.read_text())
    lookup={(r["id"],r["model"],r["method"]):r["corrected_success"] for r in robo_audit["records"]}
    pddl={(r["record_id"],r["model"]):r["anytime_incumbent"]["success"] for r in grouped["robo_offline"]}
    strata={}
    for split in sorted(SPLITS):
        ids=sorted({r["id"] for r in robo_audit["records"] if r["split"]==split})
        strata[split]=np.array([[[pddl[i,m] if method=="PDDL2.1" else lookup[i,m,method]
                                for method in ["Planner","PDDL2.1","CP-SAT"]] for m in MODELS] for i in ids],dtype=float)
    robo_stats=summarize(strata,["Planner","PDDL2.1","CP-SAT"])
    assert abs(robo_stats["aggregate"]["PDDL2.1"]["estimate"]-51.25)<1e-9

    methods = [("Planner", "#75828b"), ("PDDL2.1", "#db7b26"), ("CP-SAT", "#2476aa")]
    if "--tables-only" not in sys.argv:
        # The manuscript uses one PDDL score; alternate views stay in the audit JSON.
        fig, ax = plt.subplots(figsize=(3.7, 2.45))
        for method, color in methods:
            if method == "PDDL2.1":
                by = stats["xxl_main"]["by_stratum"]
                values = [by[str(n)]["anytime_incumbent/lower"] for n in SIZES]
            else:
                by = audit["summary"]["main"]["lower"]["by_stratum"]
                values = [by[str(n)][method] for n in SIZES]
            mean = [v["estimate"] for v in values]
            ci = np.array([v["ci95"] for v in values])
            ax.plot(SIZES, mean, color=color, marker="o", ms=2.3, lw=1.2, label=method)
            ax.fill_between(SIZES, ci[:,0], ci[:,1], color=color, alpha=.09)
        ax.set(xticks=[5,20,40,60,80,100], ylim=(0,104))
        ax.set_xlabel("Number of actions", fontsize=8)
        ax.set_ylabel("Plan accuracy (%)", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.16)
        ax.legend(frameon=False, fontsize=7.5, ncol=3, loc="upper center", bbox_to_anchor=(.5,1.20),
                  columnspacing=.9, handlelength=1.6, handletextpad=.4)
        fig.tight_layout(pad=.5)
        for ext in ["pdf", "png"]: fig.savefig(ROOT/f"docs/pddl_replay_fig3.{ext}",dpi=200)
        plt.close(fig)

        # Preserve the manuscript's current bar styling and use the same data as Figure 5.
        draw_robo_figure({**oldstats, "offline": robo_stats}, str(ROOT/"docs/pddl_replay_fig4"))

    # All table values are percentages; counts live in the audit artifact.
    selected=[("AsyncPlan-XXL, main",grouped["xxl_main"]),
              ("AsyncPlan-XXL, strong model",grouped["strong"]),
              ("Direct, zero retry",grouped["direct_zero_retry"]),
              ("Direct, three retries (five sizes)",[r for r in grouped["xxl_main"] if r["n"] in [10,30,50,70,100]])]
    selected += [(f"Few-shot, {shot} exemplars",[r for r in grouped["fewshot"] if r["shots"]==shot]) for shot in [0,1,2]]
    selected += [("AsyncHow, saved-plan makespan",grouped["asynchow"]),
                 ("Robotouille, simulator success",grouped["robotouille"]),
                 ("Robo Challenge, offline",grouped["robo_offline"])]
    table("tab:pddl_zero_retry",
          r"Zero-retry Direct PDDL2.1 plan accuracy (\%) by model and task size, 50 tasks per cell. Averages cover these five sizes.",
          ["Model"]+[str(n) for n in [10,30,50,70,100]]+["Avg."],
          [[short(m)]+[fmt(counts([r for r in grouped["direct_zero_retry"] if r["model"]==m and r["n"]==n],"anytime_incumbent")) for n in [10,30,50,70,100]]
           +[fmt(counts([r for r in grouped["direct_zero_retry"] if r["model"]==m],"anytime_incumbent"))] for m in MODELS])
    directory=ROOT/"paper_outputs/tables"
    directory.mkdir(parents=True, exist_ok=True)
    texpath=directory/"pddl_zero_retry_results.tex"
    texpath.write_text("% Generated by scripts/build_pddl_replay_paper.py; all scores are percentages.\n"+"\n".join(TEX))
    primary_rows=update_main_tables(grouped,stats,robo_stats)
    result={"source_sha256":{str(p.relative_to(ROOT)):digest(p) for p in [REPLAY,AUDIT,STATS,robo_audit_path,ROOT/"scripts/recompute_review_statistics.py",ROOT/"scripts/plot_paper_online_v3.py",Path(__file__).resolve()]},
            "model_api_calls":0,"solver_calls":0,"bootstrap":stats,
            "main_text_pddl_policy":"anytime_incumbent",
            "main_figure_labels":[m for m,_ in methods],
            "main_figure_provenance":{"figure3_pddl":"fixed_final_pddl_replay_confirmed_success",
                                      "figure4_offline_pddl":"fixed_final_pddl_replay_confirmed_success",
                                      "figure4_online":"retained_full_episodes_true_event_validation",
                                      "policy_selection":"post_run"},
            "aggregates":{label:{f:counts(rows,f) for f in FIELDS} for label,rows in selected},
            "joint_diagnostic_success":components,
            "primary_table_rows":primary_rows, "robo_primary_statistics":robo_stats,
            "outputs_sha256":{str(p.relative_to(ROOT)):digest(p) for p in [texpath,ROOT/"docs/pddl_replay_fig3.pdf",ROOT/"docs/pddl_replay_fig4.pdf"]}}
    OUT.write_text(json.dumps(result,indent=2)+"\n")
    for label,rows in selected: print(label,{f:fmt(counts(rows,f)) for f in FIELDS})
    print("Joint diagnostic success",components)
    print("Wrote",OUT.relative_to(ROOT),"and manuscript tables/figure assets.")


if __name__=="__main__":
    main()
