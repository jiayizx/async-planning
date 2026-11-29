from typing import Any

from src.llms.base import BaseLLM
from src.llms import get_model

def build_llm_client(model_name: str, temperature: float, max_tokens: int, num_workers: int = 1, strict_json: bool = False) -> BaseLLM:
    return get_model(model_name=model_name, config={"temperature": temperature, "max_tokens": max_tokens}, num_workers=num_workers, strict_json=strict_json)


def summarize_token_usage(llm_client: BaseLLM) -> dict[str, Any] | None:
    """Aggregate llm_client.usage_log (if the client tracks it) into totals for
    summary_results.json. Returns None for clients that don't log usage
    (e.g. non-OpenAI backends), so callers can safely always include this key."""
    usage_log = getattr(llm_client, "usage_log", None)
    if not usage_log:
        return None
    return {
        "num_calls": len(usage_log),
        "total_prompt_tokens": sum(u.get("prompt_tokens") or 0 for u in usage_log),
        "total_completion_tokens": sum(u.get("completion_tokens") or 0 for u in usage_log),
        "total_reasoning_tokens": sum(u.get("reasoning_tokens") or 0 for u in usage_log),
        "total_tokens": sum(u.get("total_tokens") or 0 for u in usage_log),
    }


def clean_question(question: str) -> str:
    """Remove any embedded CoT / answer-format instructions from the raw question."""
    unwanted = [
        "Let's think step by step. Then, encode your final answer in <answer></answer> (e.g. <answer>1 min</answer>).",
        "Think step by step. Then, encode your final answer in <answer></answer> (e.g. <answer>1 min</answer>)",
        "Let's think step by step.",
        "Think step by step.",
    ]
    for phrase in unwanted:
        question = question.replace(phrase, "")
    return question.strip()