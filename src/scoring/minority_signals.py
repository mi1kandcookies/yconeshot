from typing import List, Dict
import numpy as np

def detect_minority_signals(
    scores: List[float],
    threshold: float = 8.0,
    minority_fraction: float = 0.25
) -> List[Dict]:
    """
    Detect high-conviction minority signals.

    A minority signal occurs when:
    - A small fraction of judges give very high scores
    - While the majority gives lower scores

    Args:
        scores: List of judge scores (1-10)
        threshold: Minimum score to be considered "high conviction" (default 8.0)
        minority_fraction: Maximum fraction to be considered "minority" (default 0.25)

    Returns:
        List of detected minority signals with metrics
    """
    if not scores:
        return []

    scores_array = np.array(scores)
    high_scores = scores_array >= threshold
    high_count = np.sum(high_scores)
    total_count = len(scores_array)

    signals = []

    if high_count > 0 and (high_count / total_count) <= minority_fraction:
        median_score = np.median(scores_array)
        high_score_values = scores_array[high_scores]

        signals.append({
            "type": "high_conviction_minority",
            "minority_count": int(high_count),
            "minority_fraction": high_count / total_count,
            "minority_mean": float(np.mean(high_score_values)),
            "majority_median": float(median_score),
            "signal_strength": float(np.mean(high_score_values) - median_score)
        })

    return signals

def non_linear_aggregate(scores: List[float], weights: List[float] = None) -> float:
    """
    Non-linear aggregation that preserves minority signals.

    Uses a weighted combination of:
    - Median (robust to outliers)
    - Max (captures highest conviction)
    - Mean (overall consensus)

    This prevents high-conviction minority views from being washed out.
    """
    if not scores:
        return 0.0

    if weights is None:
        weights = [0.5, 0.3, 0.2]  # [median, max, mean]

    scores_array = np.array(scores)

    return (
        weights[0] * np.median(scores_array) +
        weights[1] * np.max(scores_array) +
        weights[2] * np.mean(scores_array)
    )
