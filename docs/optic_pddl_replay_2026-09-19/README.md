# Frozen PDDL replay

This directory contains a local backend control over 6,586 previously saved
PDDL inputs. It never calls model APIs or the remote planning service.

The solver executable and runtime libraries are reused from
`../optic_ir_replay_2026-09-19/`. Its only upstream source patch widens the
millisecond output accumulator to `int64_t`. Input PDDL is passed verbatim;
unlike the separate IR compilation control, no metric is added here.

Run or resume from the repository root:

```sh
LD_LIBRARY_PATH="$PWD/docs/optic_ir_replay_2026-09-19/lib" \
  venv/bin/python scripts/replay_pddl_inventory_local.py --workers 6 --timeout 10
venv/bin/python scripts/audit_pddl_feedback_scope.py
venv/bin/python scripts/finalize_pddl_inventory_replay.py
```

`finalize_pddl_inventory_replay.py --wait` can be started while the solver is
running. It waits for the atomically written complete summary, then scores and
verifies the run and writes `../ARR_pddl_replay_results_2026-09-19_zh.md`.

Each input has `domain.pddl`, `problem.pddl`, `stdout.txt`, `stderr.txt`, and
`result.json`. Original files in `results/` are unchanged. Source, input,
executable, runtime-library, code, and output hashes are recorded and checked.
`progress.json` reports live counts. `summary.json` appears only after all
6,586 inputs finish. `verification.json` and the Chinese report appear only
after complete scoring and verification pass.

The declared clean-exit protocol counts timeout and nonzero exit as failure.
Because OPTIC can continue searching after printing a plan, scoring also
reports a separate anytime-incumbent diagnostic over captured timeout output.
It uses the same calls and never rewrites timestamps. Simulator adaptation for
Robotouille follows the existing benchmark adapter and is disclosed separately.

Static missing-PDDL records remain in denominators. Online outputs are stage
controls: their number is not episode success. Frozen feedback-conditioned
final predictions cannot be labeled as fresh end-to-end model experiments.
The historical Robotouille TFD fallback is not run in this OPTIC-only control.

The historical remote backend is not reconstructed exactly. Old/new changes
can include backend version, search budget, fallback, and parser differences;
the separate paired Gold/NL IR experiment is the controlled source-patch test.

Scoring version 2 distinguishes AsyncHow's archived reported makespan
(1,015/1,280 correct, the manuscript number) from the makespan recomputed from
its archived action timestamps (929/1,280). The first verification incorrectly
expected these to be equal and stopped report generation. The 86 discrepancies
all have the historical output-overflow marker. Both metrics are now retained
and verified separately. `history/` preserves the first scoring artifact,
scoring/verifier source snapshots, and failure logs. No solver calls are repeated
to correct this accounting issue.
