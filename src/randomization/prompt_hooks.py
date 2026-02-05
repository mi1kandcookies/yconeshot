import random
import numpy as np

def get_randomized_temperature(base: float = 1.0, variance: float = 0.1) -> float:
    """
    Return randomized temperature to reduce correlation between parallel agents.

    Args:
        base: Base temperature (default 1.0)
        variance: Maximum deviation from base (default 0.1)

    Returns:
        Temperature in range [base - variance, base + variance]
    """
    return np.clip(
        base + random.uniform(-variance, variance),
        0.1,  # Min temperature
        2.0   # Max temperature
    )

def paraphrase_system_prompt(original_prompt: str, seed: int = None) -> str:
    """
    Lightly paraphrase system prompt to reduce exact correlation.

    This is OPTIONAL and should be used sparingly. The main randomization
    comes from temperature variation.

    For now, just returns original prompt. Could add synonym replacement
    or sentence reordering if needed.
    """
    # TODO: Implement if needed
    return original_prompt
