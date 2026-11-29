#!/usr/bin/env bash
# UP-backed restricted IR control on AsyncPlan-XXL (rebuttal, Reviewer V2QC S1).
#
# For each size, runs:
#   Gold -> UP schema -> UP SchedulingProblem -> {CP-SAT, OPTIC, Aries}   (losslessness check, no LLM)
#   NL   -> UP schema -> UP SchedulingProblem -> {CP-SAT, OPTIC, Aries}
#
# Defaults match the three-IR ablation in the rebuttal: 90 tasks per model
# (first 30 tasks at N = 10, 50, 100) and a 32K completion cap. Confirm the
# task subset with the run that produced the edge-list/action-centric/tabular rows.
#
#   MODEL_NAME=deepseek/deepseek-v4-flash bash scripts/synth_up_ir_control.sh
#   MODEL_NAME=openai/gpt-5-mini          bash scripts/synth_up_ir_control.sh
#   python3 scripts/summarize_up_ir_control.py

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

DATA_DIR="${DATA_DIR:-data/async_planning}"
SAVE_DIR="${SAVE_DIR:-results/gen-data/up_ir_control}"
MODEL_NAME="${MODEL_NAME:-openai/gpt-5-mini}"
SIZES="${SIZES:-10 50 100}"
MAX_EXAMPLES="${MAX_EXAMPLES:-30}"
NUM_WORKERS="${NUM_WORKERS:-8}"
TEMPERATURE="${TEMPERATURE:-0.0}"
MAX_TOKENS="${MAX_TOKENS:-32768}"
TIMEOUT="${TIMEOUT:-120}"
PDDL_BACKEND="${PDDL_BACKEND:-local}"   # local | api | none
OPTIC_BINARY="${OPTIC_BINARY:-docs/optic_ir_replay_2026-09-19/bin/optic-clp-patched}"
UP_ENGINE="${UP_ENGINE:-aries}"         # aries | none
PATTERN_SUFFIX="${PATTERN_SUFFIX:-nlrewrite_openrouter-gemini-3-flash.json}"
RUN_GOLD="${RUN_GOLD:-true}"
RUN_NL="${RUN_NL:-true}"

SAFE_MODEL="${MODEL_NAME//\//_}"
SAFE_MODEL="${SAFE_MODEL//:/_}"

echo "UP-backed IR control | model=${MODEL_NAME} sizes=${SIZES} max_examples=${MAX_EXAMPLES} max_tokens=${MAX_TOKENS}"
echo "backends: CP-SAT, PDDL(${PDDL_BACKEND}), UP engine(${UP_ENGINE})"

for SIZE in ${SIZES}; do
    DATA_PATH="${DATA_DIR}/nodes${SIZE}_n50_s42_${PATTERN_SUFFIX}"
    [ -f "${DATA_PATH}" ] || { echo "Missing data file: ${DATA_PATH}" >&2; exit 1; }
    STEM="$(basename "${DATA_PATH}" .json)"
    COMMON=(--data-path "${DATA_PATH}" --max-examples "${MAX_EXAMPLES}" --timeout "${TIMEOUT}"
            --pddl-backend "${PDDL_BACKEND}" --optic-binary "${OPTIC_BINARY}" --up-engine "${UP_ENGINE}")

    if [ "${RUN_GOLD}" = "true" ]; then
        python3 -m src.experiments.run_up_ir_control "${COMMON[@]}" \
            --out "${SAVE_DIR}/gold/${STEM}" --ir-source gold
    fi
    if [ "${RUN_NL}" = "true" ]; then
        python3 -m src.experiments.run_up_ir_control "${COMMON[@]}" \
            --out "${SAVE_DIR}/${SAFE_MODEL}/${STEM}" --ir-source nl \
            --model-name "${MODEL_NAME}" --temperature "${TEMPERATURE}" \
            --max-tokens "${MAX_TOKENS}" --num-workers "${NUM_WORKERS}"
    fi
done
echo "Done. Summarize with: python3 scripts/summarize_up_ir_control.py"
