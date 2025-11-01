"""
token_estimator.py
------------------
Lightweight token estimation utility for cost intelligence.
Supports approximate token counting for OpenAI-style models.
"""

import math

# Average characters per token — varies per model family
AVG_CHARS_PER_TOKEN = 4  # conservative estimate for English text

def estimate_tokens(text: str) -> int:
    """
    Roughly estimates token count based on text length.
    Adjust this heuristic per model family if needed.
    """
    return max(1, math.ceil(len(text) / AVG_CHARS_PER_TOKEN))

def estimate_request_cost(input_text: str, output_text: str,
                          cost_per_1k_input: float,
                          cost_per_1k_output: float) -> float:
    """
    Estimates total USD cost for a given input/output pair.
    Based on token estimation and model's cost metrics.
    """
    input_tokens = estimate_tokens(input_text)
    output_tokens = estimate_tokens(output_text or "")

    cost = (
        (input_tokens / 1000) * cost_per_1k_input +
        (output_tokens / 1000) * cost_per_1k_output
    )
    return round(cost, 6)
