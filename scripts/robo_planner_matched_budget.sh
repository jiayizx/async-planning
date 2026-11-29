#!/usr/bin/env bash
# Re-run the Robo Challenge and Online Robo Challenge Planners with an output
# token budget matched to the Formalizers.
#
# Why this exists
# ──────────────────────────────────────────────────────────────────────────────
# The submitted Planner runs used max_tokens=2048 (Robo Challenge) and 3072
# (Online), while both Formalizers used 4096.  Reasoning models bill thinking
# tokens against that budget, so the two reasoning models in the evaluation
# returned nothing at all on a large share of instances:
#
#   Robo Challenge   GPT-5-mini 50.0% empty,  DeepSeek 87.1% empty
#   Online           GPT-5-mini  8.6% empty,  DeepSeek 74.3% empty
#
# Gemini (0% empty in both settings) and Qwen (1.4% / 0%) were never bound by
# the budget, so their submitted runs stand and are not re-run here: changing
# their routing or sampling would add a confound rather than remove one.
#
# Results are written to a separate directory so the submitted results remain
# intact and the two conditions can be compared.
#
# Usage:
#   bash scripts/robo_planner_matched_budget.sh --dry-run
#   bash scripts/robo_planner_matched_budget.sh                    # both settings
#   bash scripts/robo_planner_matched_budget.sh --settings robo    # Robo only
#   bash scripts/robo_planner_matched_budget.sh --models "openai/gpt-5-mini"

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

# Matched to max_tokens in the Robo Formalizer runners
# (src/experiments/robo_async/run_cpsat_formalizer.py, run_formalizer.py).
MAX_TOKENS=4096
NUM_WORKERS=8
DRY_RUN=false
SETTINGS="robo online"
# Only the two reasoning models were budget-bound; see the header.
# Model strings are exactly those of the submitted runs, so routing is identical
# and the token budget is the only variable that changes.
MODELS=("openai/gpt-5-mini" "deepseek/deepseek-v4-flash")

while [[ $# -gt 0 ]]; do
    case "$1" in
        --models)      read -r -a MODELS <<< "$2"; shift 2 ;;
        --settings)    SETTINGS="$2";     shift 2 ;;
        --max-tokens)  MAX_TOKENS="$2";   shift 2 ;;
        --num-workers) NUM_WORKERS="$2";  shift 2 ;;
        --dry-run)     DRY_RUN=true;      shift 1 ;;
        *) echo "Unknown argument: $1" >&2; exit 1 ;;
    esac
done

echo "============================================================"
echo " Robo / Online Planner re-run at matched output budget"
echo "============================================================"
echo "  models     : ${MODELS[*]}"
echo "  settings   : ${SETTINGS}"
echo "  max-tokens : ${MAX_TOKENS}   (Formalizer parity)"
echo "  workers    : ${NUM_WORKERS}"
echo "  LLM calls  : ~$(( 140 * ${#MODELS[@]} * $(wc -w <<< "$SETTINGS") )) (140 tasks per setting per model)"
echo "============================================================"

run_one() {
    local setting="$1" model="$2"
    case "$setting" in
        robo)
            # The submitted results were produced from the challenge_v2 task
            # set: all 140 instance ids in results/robo_async_challenge match
            # data/robo_async_challenge_v2/tasks, and none match the 60-task
            # data/robo_async_challenge/tasks.  OUT_DIR below keeps the re-run
            # separate regardless.
            DATASET=challenge_v2 \
            MODEL_NAME="$model" \
            MAX_TOKENS="$MAX_TOKENS" \
            NUM_WORKERS="$NUM_WORKERS" \
            OUT_DIR="results/robo_async_challenge-matched-budget/planner/${model//\//_}/explicit" \
                bash scripts/robo_async_planner.sh
            ;;
        online)
            MODEL_NAME="$model" \
            MAX_TOKENS="$MAX_TOKENS" \
            NUM_WORKERS="$NUM_WORKERS" \
            OUT_DIR="results/robo_async_online-matched-budget/planner/${model//\//_}/explicit" \
                bash scripts/robo_async_online_planner.sh
            ;;
        *) echo "Unknown setting: $setting" >&2; return 1 ;;
    esac
}

for setting in $SETTINGS; do
    for model in "${MODELS[@]}"; do
        echo
        echo ">>> ${setting} / ${model}"
        if [[ "$DRY_RUN" == "true" ]]; then
            echo "(dry run) would run ${setting} for ${model} at max_tokens=${MAX_TOKENS}"
        else
            run_one "$setting" "$model"
        fi
    done
done

echo
echo "Done. Compare against the submitted runs with:"
echo "  python3 scripts/audit_robo_planner.py"
