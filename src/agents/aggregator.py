"""Decision aggregator that produces final gating decision"""
from typing import Dict, List, Optional
from src.agents.base import BaseAgent
from src.state import ResearchState, Decision, JudgeScore
from src.scoring.variance import calculate_disagreement_metrics
from src.scoring.minority_signals import detect_minority_signals, non_linear_aggregate
from config.agent_prompts import DECISION_AGGREGATOR_PROMPT
import numpy as np

class DecisionAggregator(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_type="decision_aggregator",
            system_prompt=DECISION_AGGREGATOR_PROMPT
        )

    def build_user_message(self, state: ResearchState) -> str:
        """Build user message with evaluator outputs and judge scores"""
        message_parts = []

        # Include evaluations
        message_parts.append("=== EVALUATOR OUTPUTS ===\n")
        for evaluation in state["evaluations"]:
            message_parts.append(f"\n## {evaluation.evaluator_type}\n")
            message_parts.append(f"Thesis: {evaluation.thesis_id}\n")
            message_parts.append(f"Findings: {evaluation.findings}\n")
            message_parts.append(f"Confidence: {evaluation.confidence}\n")

        # Include judge scores
        message_parts.append("\n=== BLIND JUDGE SCORECARDS ===\n")
        for score in state["judge_scores"]:
            message_parts.append(f"\n## Analysis: {score.analysis_id}\n")
            message_parts.append(f"Evidence Grounding: {score.evidence_grounding}/10 - {score.evidence_grounding_justification}\n")
            message_parts.append(f"Assumption Clarity: {score.assumption_clarity}/10 - {score.assumption_clarity_justification}\n")
            message_parts.append(f"Falsifiability: {score.falsifiability}/10 - {score.falsifiability_justification}\n")
            message_parts.append(f"Logical Coherence: {score.logical_coherence}/10 - {score.logical_coherence_justification}\n")
            message_parts.append(f"Uncertainty Handling: {score.uncertainty_handling}/10 - {score.uncertainty_handling_justification}\n")
            message_parts.append(f"Overall: {score.overall_score}/10\n")
            message_parts.append(f"Improvement Request: {score.improvement_request}\n")

        return "".join(message_parts)

    def parse_response(self, response: str, state: ResearchState) -> ResearchState:
        """Parse aggregator response"""
        # The LLM will provide the decision in structured format
        # For now, we'll also compute it programmatically to ensure correctness

        decision = self._compute_decision(state)
        state["final_decision"] = decision
        return state

    def _compute_decision(self, state: ResearchState) -> Decision:
        """
        Compute gating decision using rules only.

        Decision logic:
        - REJECT: If mean overall score < 5.0 OR high severity blocking issues
        - HOLD: If unknowns score high OR high disagreement (variance > 4.0)
        - PROCEED: Otherwise, with conditions based on scores
        """
        scores = [s.overall_score for s in state["judge_scores"]]

        # Calculate metrics
        mean_overall = np.mean(scores) if scores else 0.0
        disagreement = calculate_disagreement_metrics(scores)
        minority_alerts = detect_minority_signals(scores)

        # Mean scores by evaluator type
        evaluator_scores = {}
        for evaluation in state["evaluations"]:
            eval_type = evaluation.evaluator_type
            # Find judge scores for this evaluation
            eval_scores = [
                s.overall_score for s in state["judge_scores"]
                if s.analysis_id == f"{evaluation.evaluator_type}_{evaluation.thesis_id}"
            ]
            if eval_scores:
                evaluator_scores[eval_type] = float(np.mean(eval_scores))

        # Decision gates
        decision_type = "PROCEED"
        conditions = None
        next_steps = None
        rationale = "Analysis quality meets threshold."

        # REJECT conditions
        if mean_overall < 5.0:
            decision_type = "REJECT"
            rationale = f"Mean overall score {mean_overall:.1f} below threshold 5.0."
        elif any(issue.severity == "HIGH" for issue in state["audit_issues"]):
            decision_type = "REJECT"
            rationale = "High severity data integrity issues detected."

        # HOLD conditions
        elif disagreement["variance"] > 4.0:
            decision_type = "HOLD"
            rationale = f"High disagreement among judges (variance={disagreement['variance']:.2f})."
            next_steps = ["Resolve judge disagreement", "Gather additional evidence"]
        elif "unknowns_auditor" in evaluator_scores and evaluator_scores["unknowns_auditor"] < 6.0:
            decision_type = "HOLD"
            rationale = "Significant unresolved unknowns detected."
            # Extract blocking unknowns from evaluation
            unknowns_eval = next(
                (e for e in state["evaluations"] if e.evaluator_type == "unknowns_auditor"),
                None
            )
            if unknowns_eval and "blocking_unknowns" in unknowns_eval.findings:
                next_steps = unknowns_eval.findings["blocking_unknowns"]
            else:
                next_steps = ["Identify and resolve blocking unknowns"]

        # PROCEED conditions
        else:
            # Position sizing based on scores and variance
            if mean_overall >= 8.0 and disagreement["variance"] < 1.0:
                position_size = "FULL"
            elif mean_overall >= 7.0 and disagreement["variance"] < 2.0:
                position_size = "MEDIUM"
            else:
                position_size = "SMALL"

            conditions = {
                "position_size": position_size,
                "mean_score": float(mean_overall),
                "disagreement_variance": disagreement["variance"],
                "monitor_metrics": [
                    "Forensic red flags",
                    "Macro stress indicators",
                    "Disconfirming signals from theses"
                ]
            }
            rationale = f"Mean score {mean_overall:.1f} with {position_size.lower()} conviction."

        return Decision(
            decision=decision_type,
            mean_scores=evaluator_scores,
            disagreement_metrics=disagreement,
            minority_alerts=[str(alert) for alert in minority_alerts],
            conditions=conditions,
            next_steps=next_steps,
            rationale=rationale
        )
