from langgraph.graph import StateGraph, END
from src.state import ResearchState
from src.agents.data_integrity import RawExtractor, ProvenanceAuditor, FeatureConstructor
from src.agents.thesis_generators import (
    CashFlowOnlyGenerator, NoMgmtCommentaryGenerator,
    CreditLensGenerator, MacroShockGenerator
)
from src.agents.evaluators import (
    OptimistEvaluator, SkepticEvaluator, ForensicAccountant,
    MacroStressor, ModelBreaker, UnknownsAuditor
)
from src.agents.judge import BlindJudge
from src.agents.aggregator import DecisionAggregator
from src.randomization.prompt_hooks import get_randomized_temperature
from src.status_tracker import tracker

def with_status_tracking(node_id: str, func):
    """Wrap a node function with status tracking"""
    def wrapper(state):
        tracker.set_status(node_id, "running")
        try:
            result = func(state)
            tracker.set_status(node_id, "completed")
            return result
        except Exception as e:
            tracker.set_status(node_id, "error")
            raise e
    return wrapper

def build_research_graph() -> StateGraph:
    """Build the complete research workflow graph"""

    graph = StateGraph(ResearchState)

    # Stage 1: Data Integrity (Sequential)
    graph.add_node("raw_extractor", with_status_tracking("raw_extractor", lambda state: RawExtractor().invoke(state)))
    graph.add_node("provenance_auditor", with_status_tracking("provenance_auditor", lambda state: ProvenanceAuditor().invoke(state)))
    graph.add_node("feature_constructor", with_status_tracking("feature_constructor", lambda state: FeatureConstructor().invoke(state)))

    # Stage 2: Thesis Generation (Parallel)
    graph.add_node("thesis_cash_flow", with_status_tracking("thesis_cash_flow", lambda state: CashFlowOnlyGenerator().invoke(
        state, temperature=get_randomized_temperature()
    )))
    graph.add_node("thesis_no_mgmt", with_status_tracking("thesis_no_mgmt", lambda state: NoMgmtCommentaryGenerator().invoke(
        state, temperature=get_randomized_temperature()
    )))
    graph.add_node("thesis_credit", with_status_tracking("thesis_credit", lambda state: CreditLensGenerator().invoke(
        state, temperature=get_randomized_temperature()
    )))
    graph.add_node("thesis_macro_shock", with_status_tracking("thesis_macro_shock", lambda state: MacroShockGenerator().invoke(
        state, temperature=get_randomized_temperature()
    )))

    # Stage 3: Evaluation (Parallel, each sees all theses)
    graph.add_node("eval_optimist", with_status_tracking("eval_optimist", lambda state: OptimistEvaluator().invoke(state)))
    graph.add_node("eval_skeptic", with_status_tracking("eval_skeptic", lambda state: SkepticEvaluator().invoke(state)))
    graph.add_node("eval_forensic", with_status_tracking("eval_forensic", lambda state: ForensicAccountant().invoke(state)))
    graph.add_node("eval_macro", with_status_tracking("eval_macro", lambda state: MacroStressor().invoke(state)))
    graph.add_node("eval_breaker", with_status_tracking("eval_breaker", lambda state: ModelBreaker().invoke(state)))
    graph.add_node("eval_unknowns", with_status_tracking("eval_unknowns", lambda state: UnknownsAuditor().invoke(state)))

    # Stage 4: Blind Judgment (Parallel, multiple judges)
    graph.add_node("blind_judges", with_status_tracking("blind_judges", lambda state: run_blind_judges(state)))

    # Stage 5: Aggregation
    graph.add_node("aggregator", with_status_tracking("aggregator", lambda state: DecisionAggregator().invoke(state)))

    # Define edges (workflow)

    # Stage 1: Sequential
    graph.set_entry_point("raw_extractor")
    graph.add_edge("raw_extractor", "provenance_auditor")
    graph.add_edge("provenance_auditor", "feature_constructor")

    # Stage 1 → Stage 2: Fan out to parallel thesis generators
    graph.add_edge("feature_constructor", "thesis_cash_flow")
    graph.add_edge("feature_constructor", "thesis_no_mgmt")
    graph.add_edge("feature_constructor", "thesis_credit")
    graph.add_edge("feature_constructor", "thesis_macro_shock")

    # Stage 2 → Stage 3: All theses → All evaluators
    thesis_nodes = ["thesis_cash_flow", "thesis_no_mgmt", "thesis_credit", "thesis_macro_shock"]
    eval_nodes = ["eval_optimist", "eval_skeptic", "eval_forensic", "eval_macro", "eval_breaker", "eval_unknowns"]

    for thesis_node in thesis_nodes:
        for eval_node in eval_nodes:
            graph.add_edge(thesis_node, eval_node)

    # Stage 3 → Stage 4: All evaluations → Blind judges
    for eval_node in eval_nodes:
        graph.add_edge(eval_node, "blind_judges")

    # Stage 4 → Stage 5: Judges → Aggregator
    graph.add_edge("blind_judges", "aggregator")

    # Stage 5 → End
    graph.add_edge("aggregator", END)

    return graph.compile()

def run_blind_judges(state: ResearchState) -> ResearchState:
    """
    Run multiple blind judge instances in parallel.
    Each judge scores one thesis or evaluation independently.
    """
    judge_scores = []

    # Judge each thesis
    for thesis in state["theses"]:
        judge = BlindJudge()
        score = judge.invoke_for_thesis(state, thesis)
        judge_scores.append(score)

    # Judge each evaluation
    for evaluation in state["evaluations"]:
        judge = BlindJudge()
        score = judge.invoke_for_evaluation(state, evaluation)
        judge_scores.append(score)

    state["judge_scores"] = judge_scores
    return state
