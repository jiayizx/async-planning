# Data for *Robust Asynchronous Planning via Auto-Formalization*

Paths below are relative to the repository root. Setup, run commands and the mapping from paper results to files are in the top-level [`README.md`](../README.md).

## Contents

| Folder | Contents |
|---|---|
| `data/async_planning/` | AsyncPlan-XXL: 600 tasks, 50 for each graph size N in {5, 10, 15, 20, 30, ..., 100}. `*_nlrewrite_openrouter-gemini-3-flash.json` holds the natural-language tasks used in all experiments, with the gold graph (`graph`: precedence edges and durations) and the optimal makespan in seconds (`answer`). `nodes{N}_n50_s42.json` holds the abstract graphs (edges and structure statistics) before the natural-language rewrite. |
| `data/robo_async_challenge_v2/` | Robo Challenge: 140 tasks in 7 splits of 20 (`tasks/`, also grouped by split). |
| `data/robo_async_online/` | Online Robo Challenge: 140 episodes with 2–3 execution-time events (`episodes/`, `by_split/`). |
| `data/robotouille_single_agent_async.json` | The 10 Robotouille base-layout tasks. |
| `data/evaluation/` | Reviewed step-to-action mappings used by the PDDL2.1 evaluator. |
| `results/` | Saved model outputs (`full_results.jsonl`, including prompts, responses, generated specifications and solver plans) for every run the reported numbers use. |
| `docs/` | Evaluation artifacts: re-scored records, PDDL2.1 replay results, audits and bootstrap statistics. Each records the SHA-256 of its inputs. |

AsyncHow is not redistributed; the code loads the `test` split of `fangrulin/asynchow` from Hugging Face.

## License

Released under CC BY 4.0 ([`DATA_LICENSE`](../DATA_LICENSE)). Model outputs were produced through the respective providers' APIs.
