import numpy as np
from typing import List, Dict

def calculate_disagreement_metrics(scores: List[float]) -> Dict[str, float]:
    """Calculate variance, min, max for a set of scores"""
    if not scores:
        return {"variance": 0.0, "min": 0.0, "max": 0.0, "std": 0.0}

    return {
        "variance": float(np.var(scores)),
        "std": float(np.std(scores)),
        "min": float(np.min(scores)),
        "max": float(np.max(scores)),
        "range": float(np.max(scores) - np.min(scores))
    }
