<div align="center">

<h1>Robust Asynchronous Planning via Auto-Formalization</h1>

**LLM-as-Planner vs. LLM-as-Formalizer (PDDL2.1 and CP-SAT) on asynchronous tasks, with three new benchmarks**

[![arXiv](https://img.shields.io/badge/arXiv-2606.00981-b31b1b?style=for-the-badge&logo=arxiv&logoColor=white)](https://arxiv.org/abs/2606.00981)
[![Python](https://img.shields.io/badge/python-3.10-3776AB?style=for-the-badge&logo=python&logoColor=white)](#quickstart)
[![Code License](https://img.shields.io/badge/code-MIT-green?style=for-the-badge)](LICENSE)
[![Data License](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey?style=for-the-badge)](DATA_LICENSE)

**Benchmarks:**
[![AsyncPlan-XXL](https://img.shields.io/badge/AsyncPlan--XXL-600%20tasks-4C72B0?style=flat-square)](#benchmarks)
[![Robo Challenge](https://img.shields.io/badge/Robo%20Challenge-140%20tasks-DD8452?style=flat-square)](#benchmarks)
[![Online Robo Challenge](https://img.shields.io/badge/Online%20Robo%20Challenge-140%20episodes-55A868?style=flat-square)](#benchmarks)

---

[Paper](https://arxiv.org/abs/2606.00981) | [Quickstart](#quickstart) | [Benchmarks](#benchmarks) | [Running the Pipelines](#running-the-pipelines) | [Reproducing the Paper](#reproducing-the-paper) | [Repository Layout](#repository-layout) | [Citation](#citation)

</div>

LLMs can plan by writing a schedule directly as a **Planner**, or by translating the task into a formal specification that a solver turns into a schedule as a **Formalizer**. This repository compares the two on *asynchronous* planning, where actions have non-uniform durations, run concurrently, share state and resources, and can change mid-execution. It contains three benchmarks, the Planner, PDDL2.1 Formalizer (OPTIC) and CP-SAT Formalizer pipelines, every model output behind the paper, and the scripts that rebuild every reported number without model calls.

<p align="center">
  <img src="assets/overview.png" alt="Planner vs. Formalizer and the three asynchronous settings" width="900">
</p>

Plan accuracy (%), averaged over four LLMs (Gemini-3-Flash, GPT-5-mini, DeepSeek-V4-Flash, Qwen3.6-35B):

| Benchmark | Planner | PDDL2.1 Formalizer | CP-SAT Formalizer |
|---|---:|---:|---:|
| AsyncPlan-XXL | 81.7 | 30.8 | **94.0** |
| Robo Challenge | 47.7 | 51.2 | **98.8** |
| Online Robo Challenge | 20.2 | 0.4 | 41.6 → **81.6** with state-aware repair |

Compiled from the same model-extracted intermediate representation, PDDL2.1 and CP-SAT reach nearly identical accuracy (81.6% vs. 81.5%), and gold task graphs reach 100% for both. The bottleneck is recovering the task graph from language, not the target formalism.

## Quickstart

```bash
git clone https://github.com/jiayizx/async-planning.git
cd async-planning
pip install -r requirements.txt     # Python 3.10
python -m pytest tests              # evaluator tests (pip install pytest)
```

**LLM access.** Pipelines read API keys from the environment or a `.env` file in the project root. Set only the keys for the providers you use:

| Backend | Model string | Environment variables |
|---|---|---|
| OpenAI | `openai/gpt-5-mini` | `OPENAI_API_KEY` |
| OpenRouter | `openrouter/<model>`, or any unrecognized name | `OPENROUTER_API_KEY` |
| Google | `gemini-3-flash` | `GOOGLE_API_KEY` |
| DeepSeek | `deepseek/<model>`, `deepseek-v4-flash` | `DEEPSEEK_API_KEY`, `DEEPSEEK_BASE_URL` |
| Anthropic / Bedrock | any name containing `claude` | `ANTHROPIC_API_KEY`, or `AWS_BEARER_TOKEN_BEDROCK` with `AWS_REGION` |
| vLLM | `vllm/<model>` | `VLLM_BASE_URL` (default `http://localhost:8000/v1`) |

**OPTIC (PDDL2.1).** During generation, the PDDL2.1 Formalizer calls OPTIC through the [planning.domains](https://solver.planning.domains) service (`src/method/pddl_solver.py`). The reported PDDL2.1 numbers instead come from replaying the saved final PDDL with a local OPTIC build, which applies a one-line patch to upstream commit `b8f8d9e`: a 32-bit integer becomes 64-bit, fixing an overflow when OPTIC prints times above about 2.1 million seconds. Search and scheduling are unchanged. [`docs/optic_ir_replay_2026-09-19/`](docs/optic_ir_replay_2026-09-19/) holds the upstream source, the patch, the license and build instructions. Put the patched binary at `docs/optic_ir_replay_2026-09-19/bin/optic-clp-patched` and its runtime libraries in `docs/optic_ir_replay_2026-09-19/lib/`.

**Optional components.**

```bash
git submodule update --init baselines/robotouille               # Robotouille simulator
git submodule update --init baselines/graph-llm-asynchow-plan   # PLaG baseline (scripts/plag.sh)
```

The independent-planner check on gold problems (`scripts/audit_gold_ir_backend.py`) also needs the ROSPlan POPF binary; `docs/gold_ir_backend_control_2026-09-19/popf_source.json` gives its pinned URL and SHA-256.

## Benchmarks

| Benchmark | Setting | Location | Size |
|---|---|---|---|
| AsyncHow | action-constrained | Hugging Face [`fangrulin/asynchow`](https://huggingface.co/datasets/fangrulin/asynchow), `test` split (loaded automatically) | 320 tasks |
| **AsyncPlan-XXL** | action-constrained | `data/async_planning/nodes{N}_n50_s42_nlrewrite_openrouter-gemini-3-flash.json` (natural-language tasks); `nodes{N}_n50_s42.json` (abstract graphs) | 600 tasks: 50 for each N in {5, 10, 15, 20, 30, ..., 100} |
| Robotouille | state-constrained | `data/robotouille_single_agent_async.json` | 10 base-layout tasks |
| **Robo Challenge** | state-constrained | `data/robo_async_challenge_v2/tasks/` | 140 tasks: 7 splits × 20 |
| **Online Robo Challenge** | online | `data/robo_async_online/episodes/` | 140 episodes with 2–3 execution-time events |

Benchmarks in bold are new. [`data/README.md`](data/README.md) describes the file formats. `data/evaluation/pddl_action_mappings_2026-09-20.json` holds the reviewed step-to-action mappings that the evaluator uses for PDDL2.1 outputs whose action identities it cannot recover from the output itself.

## Running the Pipelines

Each script calls an LLM and writes `full_results.jsonl` and `summary_results.json` under `results/`.

```bash
# AsyncPlan-XXL (all sizes found in --data-dir)
bash scripts/synth_planner.sh          --model openai/gpt-5-mini
bash scripts/synth_formalizer.sh       --model openai/gpt-5-mini   # PDDL2.1 Formalizer, OPTIC
bash scripts/synth_cpsat_formalizer.sh --model openai/gpt-5-mini   # CP-SAT Formalizer

# Controlled IR analysis (Direct, NL IR and Gold IR)
MODEL_NAME=openai/gpt-5-mini bash scripts/synth_common_ir_control.sh

# AsyncHow
MODEL_NAME=openai/gpt-5-mini bash scripts/asynchow_planner.sh
MODEL_NAME=openai/gpt-5-mini bash scripts/asynchow_formalizer.sh
MODEL_NAME=openai/gpt-5-mini bash scripts/asynchow_cpsat_formalizer.sh

# Robo Challenge (offline)
MODEL_NAME=openai/gpt-5-mini bash scripts/robo_async_planner.sh
MODEL_NAME=openai/gpt-5-mini bash scripts/robo_async_formalizer.sh
MODEL_NAME=openai/gpt-5-mini bash scripts/robo_async_cpsat_formalizer.sh

# Online Robo Challenge (one-shot re-formalization and state-aware repair)
MODEL_NAME=openai/gpt-5-mini bash scripts/robo_async_online_planner.sh
MODEL_NAME=openai/gpt-5-mini bash scripts/robo_async_online_formalizer.sh
MODEL_NAME=openai/gpt-5-mini bash scripts/robo_async_online_cpsat_formalizer.sh
MODEL_NAME=openai/gpt-5-mini bash scripts/robo_async_online_state_aware_cpsat_repair.sh

# Robotouille
MODEL_NAME=openai/gpt-5-mini bash scripts/robo_planner.sh   # also robo_formalizer.sh, robo_cpsat_formalizer.sh
```

The four main models are `openrouter/gemini-3-flash` (or `gemini-3-flash` via the Google API, depending on the run), `openai/gpt-5-mini`, `deepseek/deepseek-v4-flash` and `qwen3.6-35b-a3b` (OpenRouter), all at temperature 0. The stronger model is `openai/gpt-5.6-sol` at the API-default temperature. Each folder under `results/` is named after the model string that produced it. Scripts for self-hosted open-weight models are in `scripts/openweights_model/`.

**PDDL2.1 prompt.** By default, the PDDL2.1 user prompt states the number of steps and the step ids, as the CP-SAT prompt does. The released PDDL2.1 outputs were generated with the earlier prompt, which omits this block. To reproduce them, pass `--no-state-step-ids` to `src/experiments/run_formalizer.py`, or set `STATE_STEP_IDS=0` in `scripts/synth_formalizer.sh`.

## Reproducing the Paper

Reproducing the reported numbers needs no model calls. The evaluation artifacts in `docs/` are the direct source of every number; each records the SHA-256 of its inputs, and the scripts that build it check those hashes.

```bash
python scripts/build_pddl_replay_paper.py          # rebuilds docs/pddl_replay_paper_2026-09-19.json (+ tables in paper_outputs/)
python scripts/audit_evaluation_v2.py --controls   # rebuilds docs/evaluation_v2_2026-09-19.json
```

| Paper result | Artifact | Script |
|---|---|---|
| AsyncPlan-XXL plan accuracy, Planner and CP-SAT Formalizer | `docs/evaluation_v2_2026-09-19.json` (`condition = main`) | `scripts/audit_evaluation_v2.py --controls` |
| All PDDL2.1 Formalizer plan accuracies | `docs/optic_pddl_replay_2026-09-19/scoring.json`, field `anytime_incumbent` | `inventory_pddl_replay.py` → `replay_pddl_inventory_local.py` (patched OPTIC) → `score_pddl_inventory_replay.py` → `verify_pddl_inventory_replay.py` |
| Controlled IR analysis | `docs/evaluation_v2_2026-09-19.json` (`condition = control:*`), `docs/optic_ir_replay_2026-09-19/summary.json` | `scripts/audit_evaluation_v2.py --controls`, `scripts/replay_common_ir_local.py` |
| Independent planner on gold problems (POPF) | `docs/gold_ir_backend_audit_2026-09-19.json` | `scripts/audit_gold_ir_backend.py` |
| Stronger model (GPT-5.6 Sol) | `docs/evaluation_v2_2026-09-19.json` (`condition = strong`); PDDL2.1 from replay group `strong` | as above |
| Faithfulness and step-wise diagnostics | `docs/evaluation_v2_2026-09-19.json` (per-record `diagnostics`), `docs/pddl_replay_paper_2026-09-19.json` | `scripts/audit_evaluation_v2.py`, `scripts/build_pddl_replay_paper.py` |
| Robo Challenge (offline) | `docs/robo_offline_audit_2026-09-19.json`; PDDL2.1 from replay group `robo_offline` | `scripts/audit_robo_offline.py` |
| Online Robo Challenge and state-aware repair | `docs/online_truth_audit_2026-09-19.json` | `scripts/audit_online_truth.py --solve-oracle` |
| Task-cluster bootstrap intervals | `docs/evaluation_v2_2026-09-19.json` (`summary`), `docs/paper_evaluation_stats_2026-09-19.json`, `docs/pddl_replay_paper_2026-09-19.json` | `scripts/build_paper_evaluation_stats.py`, `scripts/build_pddl_replay_paper.py` |
| AsyncHow and Robotouille, Planner and CP-SAT Formalizer | `results/asynchow/{baselines,cpsat_formalizer}/`, `results/robotouille/{planner,cpsat_formalizer}/` (`summary_results.json`) | the corresponding run scripts |

**PDDL2.1 evaluation protocol.** The replay runs each record's saved final PDDL once, with a 10-second wall-clock limit. Plan accuracy (`anytime_incumbent`) scores the best plan OPTIC printed before the limit. `scoring.json` also reports the stricter `clean_exit` view, which accepts only runs that terminate within the limit, and the `archived` view from the original service calls.

Two recorded input hashes come from earlier byte versions of unchanged content: `docs/online_truth_audit_2026-09-19.json` records an earlier revision of `src/envs/robo_async/engine.py`, and `docs/paper_evaluation_stats_2026-09-19.json` records an earlier serialization of `docs/evaluation_v2_2026-09-19.json`. The results are identical.

## Repository Layout

```
async-planning/
├── src/
│   ├── llms/          # LLM clients (OpenAI, OpenRouter, Gemini, DeepSeek, Anthropic/Bedrock, vLLM)
│   ├── method/        # NL→PDDL2.1 (OPTIC) and NL→scheduling JSON (CP-SAT) pipelines
│   ├── evaluation/    # plan validation, faithfulness diagnostics, PDDL structure recovery
│   ├── envs/          # Robo Challenge simulator and online event protocol
│   ├── experiments/   # experiment runners
│   └── gen_data/      # AsyncPlan-XXL and Robo Challenge generators
├── scripts/           # run scripts, PDDL replay, audits and paper statistics
├── tests/             # evaluator tests
├── data/              # benchmarks (see data/README.md)
├── results/           # saved model outputs for every reported run
├── docs/              # evaluation artifacts and the OPTIC patch
├── baselines/         # submodules: Robotouille and PLaG
└── assets/            # README figure
```

## Acknowledgments

- [AsyncHow](https://huggingface.co/datasets/fangrulin/asynchow) and the [PLaG code](https://github.com/fangru-lin/graph-llm-asynchow-plan) (Lin et al., 2024)
- [Robotouille](https://github.com/portal-cornell/robotouille) (Gonzalez-Pumariega et al., 2025)
- [OPTIC](https://nms.kcl.ac.uk/planning/software/optic.html) (Benton et al., 2012) and the [planning.domains](https://solver.planning.domains) solver service
- [OR-Tools CP-SAT](https://developers.google.com/optimization/cp/cp_solver)

## Citation

```bibtex
@article{zhang2026robust,
  title   = {Robust Asynchronous Planning via Auto-Formalization},
  author  = {Zhang, Jiayi and Yin, Jianing and Zhou, Ben and Zhang, Li},
  journal = {arXiv preprint arXiv:2606.00981},
  year    = {2026}
}
```

## License

Code: MIT ([`LICENSE`](LICENSE)). Benchmarks, model outputs and evaluation artifacts: CC BY 4.0 ([`DATA_LICENSE`](DATA_LICENSE)). OPTIC is distributed under its own license ([`docs/optic_ir_replay_2026-09-19/OPTIC-LICENSE`](docs/optic_ir_replay_2026-09-19/OPTIC-LICENSE)). AsyncHow and Robotouille are third-party resources under their own terms.
