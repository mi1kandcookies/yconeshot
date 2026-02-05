"""Unit tests for individual agents"""
import pytest
from src.state import SourceDocument, ExtractedFact, FeatureSet, Thesis
from src.agents.data_integrity import RawExtractor, ProvenanceAuditor, FeatureConstructor
from src.agents.thesis_generators import CashFlowOnlyGenerator

def test_raw_extractor_initialization():
    """Test Raw Extractor can be initialized"""
    extractor = RawExtractor()
    assert extractor.agent_type == "raw_extractor"
    assert extractor.system_prompt is not None

def test_provenance_auditor_initialization():
    """Test Provenance Auditor can be initialized"""
    auditor = ProvenanceAuditor()
    assert auditor.agent_type == "provenance_auditor"
    assert auditor.system_prompt is not None

def test_feature_constructor_initialization():
    """Test Feature Constructor can be initialized"""
    constructor = FeatureConstructor()
    assert constructor.agent_type == "feature_constructor"
    assert constructor.system_prompt is not None

def test_thesis_generator_initialization():
    """Test Thesis Generator can be initialized"""
    generator = CashFlowOnlyGenerator()
    assert generator.agent_type == "cash_flow_only"
    assert generator.system_prompt is not None

# Add more comprehensive tests here
# TODO: Add integration tests with mock API responses
