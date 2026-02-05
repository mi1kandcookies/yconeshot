from typing import TypedDict, List, Dict, Optional
from dataclasses import dataclass

@dataclass
class SourceDocument:
    """Input document for analysis"""
    name: str
    type: str  # 'SEC_FILING', 'EARNINGS_TRANSCRIPT', etc.
    content: str
    timestamp: str

@dataclass
class ExtractedFact:
    """Output from Raw Extractor"""
    fact: str
    source_ref: str  # document + section/page/line
    timestamp: str

@dataclass
class AuditIssue:
    """Output from Provenance Auditor"""
    issue: str
    severity: str  # 'LOW', 'MED', 'HIGH'
    source: str

@dataclass
class FeatureSet:
    """Output from Feature Constructor"""
    category: str  # 'equity_ratios', 'cash_flow', etc.
    metrics: Dict[str, float]
    calculations: Dict[str, str]
    missing_inputs: List[str]

@dataclass
class Thesis:
    """Output from Thesis Generator"""
    generator_type: str
    thesis_text: str  # ≤200 words
    evidence: List[str]  # 5-10 bullets with citations
    assumptions: List[str]  # top 5
    falsifiable_signals: List[str]  # 3 disconfirming signals
    confidence: int  # 0-100
    confidence_justification: str

@dataclass
class Evaluation:
    """Output from Evaluator"""
    evaluator_type: str
    thesis_id: str
    findings: Dict  # Varies by evaluator type
    confidence: int  # 0-100

@dataclass
class JudgeScore:
    """Output from Blind Judge"""
    analysis_id: str  # thesis or evaluation being judged
    evidence_grounding: int  # 1-10
    evidence_grounding_justification: str
    assumption_clarity: int
    assumption_clarity_justification: str
    falsifiability: int
    falsifiability_justification: str
    logical_coherence: int
    logical_coherence_justification: str
    uncertainty_handling: int
    uncertainty_handling_justification: str
    overall_score: int  # 1-10
    improvement_request: str

@dataclass
class Decision:
    """Output from Decision Aggregator"""
    decision: str  # 'PROCEED', 'HOLD', 'REJECT'
    mean_scores: Dict[str, float]
    disagreement_metrics: Dict[str, float]  # variance, min, max
    minority_alerts: List[str]
    conditions: Optional[Dict]  # position sizing if PROCEED
    next_steps: Optional[List[str]]  # required data/tests if HOLD
    rationale: str

class ResearchState(TypedDict):
    """Master state passed through LangGraph"""
    # Input
    source_documents: List[SourceDocument]

    # Stage 1: Data Integrity
    extracted_facts: List[ExtractedFact]
    audit_issues: List[AuditIssue]
    coverage_checklist: Dict[str, bool]
    feature_sets: List[FeatureSet]

    # Stage 2: Thesis Generation
    theses: List[Thesis]

    # Stage 3: Evaluation
    evaluations: List[Evaluation]

    # Stage 4: Blind Judgment
    judge_scores: List[JudgeScore]

    # Stage 5: Aggregation
    final_decision: Optional[Decision]

    # Metadata
    run_id: str
    timestamp: str
