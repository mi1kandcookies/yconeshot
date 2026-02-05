"""Tests for scoring and aggregation logic"""
import pytest
from src.scoring.variance import calculate_disagreement_metrics
from src.scoring.minority_signals import detect_minority_signals, non_linear_aggregate

def test_disagreement_metrics():
    """Test disagreement metrics calculation"""
    scores = [7, 8, 7, 9, 8]
    metrics = calculate_disagreement_metrics(scores)

    assert "variance" in metrics
    assert "std" in metrics
    assert "min" in metrics
    assert "max" in metrics
    assert metrics["min"] == 7
    assert metrics["max"] == 9

def test_disagreement_metrics_empty():
    """Test disagreement metrics with empty list"""
    metrics = calculate_disagreement_metrics([])
    assert metrics["variance"] == 0.0

def test_minority_signal_detection():
    """Test minority signal detection"""
    # Scenario: 1 high score (9) among mostly low scores
    scores = [5, 5, 6, 5, 9]
    signals = detect_minority_signals(scores, threshold=8.0, minority_fraction=0.25)

    assert len(signals) > 0
    assert signals[0]["type"] == "high_conviction_minority"
    assert signals[0]["minority_count"] == 1

def test_minority_signal_no_detection():
    """Test no minority signal when scores are similar"""
    scores = [7, 7, 8, 7, 8]
    signals = detect_minority_signals(scores, threshold=8.0, minority_fraction=0.25)

    # Should detect minority (2 scores >= 8, which is 40%, but let's be flexible)
    # Actually with 2/5 = 0.4, it exceeds 0.25 threshold, so no signal
    assert len(signals) == 0

def test_non_linear_aggregate():
    """Test non-linear aggregation"""
    scores = [5, 5, 6, 5, 9]
    result = non_linear_aggregate(scores)

    # Result should be influenced by the high score (9)
    # Default weights: [0.5, 0.3, 0.2] for [median, max, mean]
    # median = 5, max = 9, mean = 6
    # Expected: 0.5 * 5 + 0.3 * 9 + 0.2 * 6 = 2.5 + 2.7 + 1.2 = 6.4
    assert result == pytest.approx(6.4, rel=0.01)

def test_non_linear_aggregate_empty():
    """Test non-linear aggregation with empty list"""
    result = non_linear_aggregate([])
    assert result == 0.0
