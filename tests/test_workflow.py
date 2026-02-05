"""Integration tests for complete workflow"""
import pytest
from src.state import SourceDocument, ResearchState
from src.graph import build_research_graph

def test_graph_builds():
    """Test that the research graph can be built"""
    graph = build_research_graph()
    assert graph is not None

# TODO: Add end-to-end integration tests with sample data
# This requires a valid API key and would make actual API calls
# Consider using mocks for CI/CD
