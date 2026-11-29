#!/usr/bin/env bash
# Re-run LLM-as-Planner on AsyncPlan-XXL with an output token budget matched to
# the Formalizer pipelines.
#
# Why this exists
# ──────────────────────────────────────────────────────────────────────────────
# The submitted Planner results were produced with MAX_TOKENS=4096, while
# synth_cpsat_formalizer.sh used 32768 and synth_formalizer.sh used 8192.  The
# Planner must emit every action and every dependency edge, so at large graph
# sizes 4096 tokens truncates the output: `scripts/audit_planner.py` shows the
# emission rate falling to 23% at N=100 while accuracy *among emitted plans*
# stays near 90%.  A scaling comparison across interfaces is only interpretable
# when every interface gets the same budget, so this script re-runs the Planner
# at the CP-SAT budget.
#
# Results are written to a separate directory so the submitted results remain
# intact and the two conditions can be compared.
#
# Usage:
#   bash scripts/synth_planner_matched_budget.sh                 # all four models
#   bash scripts/synth_planner_matched_budget.sh --models "openai/gpt-5-mini"
#   bash scripts/synth_planner_matched_budget.sh --dry-run
#
# After the run:
#   python3 scripts/audit_planner.py \
#       --results-root results/gen-data/baselines-matched-budget \
#       --json results/gen-data/planner_matched_budget_audit.json

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

# ── Defaults ──────────────────────────────────────────────────────────────────
DATA_DIR="data/async_planning"
SAVE_DIR="results/gen-data/baselines-matched-budget"
PATTERN="*nlrewrite_openrouter*.json"
# Matched to MAX_TOKENS in scripts/synth_cpsat_formalizer.sh.
MAX_TOKENS=32768
NUM_WORKERS=16
TEMPERATURE=0.0
MAX_EXAMPLES=400
DRY_RUN=false
# Exactly the model strings used for the submitted runs, so that routing is
# identical and the only difference from those runs is the token budget.
# Verified against the `model_name` field of the committed summary_results.json.
MODELS=(
    "gemini-3-flash"
    "openai/gpt-5-mini"
    "deepseek/deepseek-v4-flash"
    "qwen3.6-35b-a3b"
)

while [[ $# -gt 0 ]]; do
    case "$1" in
        --models)       read -r -a MODELS <<< "$2"; shift 2 ;;
        --data-dir)     DATA_DIR="$2";     shift 2 ;;
        --save-dir)     SAVE_DIR="$2";     shift 2 ;;
        --max-tokens)   MAX_TOKENS="$2";   shift 2 ;;
        --num-workers)  NUM_WORKERS="$2";  shift 2 ;;
        --max-examples) MAX_EXAMPLES="$2"; shift 2 ;;
        --pattern)      PATTERN="$2";      shift 2 ;;
        --dry-run)      DRY_RUN=true;      shift 1 ;;
        *) echo "Unknown argument: $1" >&2; exit 1 ;;
    esac
done

N_FILES=$(find "$DATA_DIR" -maxdepth 1 -name "$PATTERN" | wc -l)

echo "============================================================"
echo " Planner re-run at matched output budget"
echo "============================================================"
echo "  models       : ${MODELS[*]}"
echo "  data-dir     : $DATA_DIR  ($N_FILES files matching '$PATTERN')"
echo "  save-dir     : $SAVE_DIR"
echo "  max-tokens   : $MAX_TOKENS   (CP-SAT Formalizer parity)"
echo "  temperature  : $TEMPERATURE"
echo "  workers      : $NUM_WORKERS"
echo "  LLM calls    : ~$(( N_FILES * 50 * ${#MODELS[@]} ))"
echo "============================================================"

if [[ "$DRY_RUN" == "true" ]]; then
    echo "(dry run: no model is called)"
    for MODEL in "${MODELS[@]}"; do
        echo "would run: bash scripts/synth_planner.sh --model $MODEL --max-tokens $MAX_TOKENS --save-dir $SAVE_DIR ..."
    done
    exit 0
fi

for MODEL in "${MODELS[@]}"; do
    echo
    echo ">>> $MODEL"
    bash scripts/synth_planner.sh \
        --data-dir      "$DATA_DIR" \
        --model         "$MODEL" \
        --save-dir      "$SAVE_DIR" \
        --max-examples  "$MAX_EXAMPLES" \
        --icl-examples  0 \
        --cot           true \
        --structured    true \
        --num-workers   "$NUM_WORKERS" \
        --temperature   "$TEMPERATURE" \
        --max-tokens    "$MAX_TOKENS" \
        --pattern       "$PATTERN"
done

echo
echo "Done. Audit the re-run with:"
echo "  python3 scripts/audit_planner.py --results-root $SAVE_DIR \\"
echo "      --json results/gen-data/planner_matched_budget_audit.json"
