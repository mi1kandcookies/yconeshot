from typing import List, Dict
from src.state import JudgeScore

def extract_dimension_scores(score: JudgeScore) -> Dict[str, int]:
    """Extract 5 dimension scores from judge"""
    return {
        "evidence_grounding": score.evidence_grounding,
        "assumption_clarity": score.assumption_clarity,
        "falsifiability": score.falsifiability,
        "logical_coherence": score.logical_coherence,
        "uncertainty_handling": score.uncertainty_handling,
        "overall": score.overall_score
    }
