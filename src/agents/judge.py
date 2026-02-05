"""Blind judge agent that scores analysis quality"""
from typing import Dict, Any
import json
from src.agents.base import BaseAgent
from src.state import JudgeScore, Thesis, Evaluation
from config.agent_prompts import BLIND_JUDGE_PROMPT

class BlindJudge(BaseAgent):
    """Blind judge that evaluates analysis quality"""

    def __init__(self):
        super().__init__(
            agent_type="blind_judge",
            system_prompt=BLIND_JUDGE_PROMPT
        )

    def build_user_message(self, state: Dict[str, Any]) -> str:
        """This should not be called directly - use invoke_for_thesis or invoke_for_evaluation"""
        raise NotImplementedError("Use invoke_for_thesis or invoke_for_evaluation instead")

    def parse_response(self, response: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """This should not be called directly"""
        raise NotImplementedError("Use invoke_for_thesis or invoke_for_evaluation instead")

    def invoke_for_thesis(self, state: Dict[str, Any], thesis: Thesis) -> JudgeScore:
        """Judge a thesis"""
        user_message = self._build_thesis_message(thesis)
        return self._invoke_and_parse(user_message, thesis.generator_type)

    def invoke_for_evaluation(self, state: Dict[str, Any], evaluation: Evaluation) -> JudgeScore:
        """Judge an evaluation"""
        user_message = self._build_evaluation_message(evaluation)
        return self._invoke_and_parse(user_message, f"{evaluation.evaluator_type}_{evaluation.thesis_id}")

    def _build_thesis_message(self, thesis: Thesis) -> str:
        """Build message for judging a thesis"""
        message_parts = ["Evaluate the following investment thesis:\n\n"]
        message_parts.append(f"=== THESIS ===\n")
        message_parts.append(f"{thesis.thesis_text}\n\n")
        message_parts.append("Evidence:\n")
        for evidence in thesis.evidence:
            message_parts.append(f"  - {evidence}\n")
        message_parts.append("\nAssumptions:\n")
        for assumption in thesis.assumptions:
            message_parts.append(f"  - {assumption}\n")
        message_parts.append("\nFalsifiable Signals:\n")
        for signal in thesis.falsifiable_signals:
            message_parts.append(f"  - {signal}\n")
        message_parts.append(f"\nConfidence: {thesis.confidence}/100\n")
        message_parts.append(f"Justification: {thesis.confidence_justification}\n")

        message_parts.append("\n\nScore this analysis on:")
        message_parts.append("\n- Evidence grounding (1-10)")
        message_parts.append("\n- Assumption clarity (1-10)")
        message_parts.append("\n- Falsifiability (1-10)")
        message_parts.append("\n- Logical coherence (1-10)")
        message_parts.append("\n- Uncertainty handling (1-10)")
        message_parts.append("\n- Overall score (1-10)")
        message_parts.append("\n\nProvide 1-2 sentence justification for each score and one improvement request.")
        message_parts.append("\n\nOutput in JSON format with fields:")
        message_parts.append("\n- evidence_grounding, evidence_grounding_justification")
        message_parts.append("\n- assumption_clarity, assumption_clarity_justification")
        message_parts.append("\n- falsifiability, falsifiability_justification")
        message_parts.append("\n- logical_coherence, logical_coherence_justification")
        message_parts.append("\n- uncertainty_handling, uncertainty_handling_justification")
        message_parts.append("\n- overall_score, improvement_request")

        return "".join(message_parts)

    def _build_evaluation_message(self, evaluation: Evaluation) -> str:
        """Build message for judging an evaluation"""
        message_parts = ["Evaluate the following analysis:\n\n"]
        message_parts.append(f"=== EVALUATION ({evaluation.evaluator_type}) ===\n")
        message_parts.append(f"Thesis: {evaluation.thesis_id}\n")
        message_parts.append(f"Findings: {json.dumps(evaluation.findings, indent=2)}\n")
        message_parts.append(f"Confidence: {evaluation.confidence}/100\n")

        message_parts.append("\n\nScore this analysis on:")
        message_parts.append("\n- Evidence grounding (1-10)")
        message_parts.append("\n- Assumption clarity (1-10)")
        message_parts.append("\n- Falsifiability (1-10)")
        message_parts.append("\n- Logical coherence (1-10)")
        message_parts.append("\n- Uncertainty handling (1-10)")
        message_parts.append("\n- Overall score (1-10)")
        message_parts.append("\n\nProvide 1-2 sentence justification for each score and one improvement request.")
        message_parts.append("\n\nOutput in JSON format.")

        return "".join(message_parts)

    def _invoke_and_parse(self, user_message: str, analysis_id: str) -> JudgeScore:
        """Invoke judge and parse score"""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            temperature=1.0,
            system=self.system_prompt,
            messages=[{"role": "user", "content": user_message}]
        )

        response_text = response.content[0].text

        try:
            # Extract JSON
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                score_data = json.loads(json_str)
                score_data["analysis_id"] = analysis_id
                return JudgeScore(**score_data)
        except (json.JSONDecodeError, KeyError):
            # Fallback: return default scores
            return JudgeScore(
                analysis_id=analysis_id,
                evidence_grounding=5,
                evidence_grounding_justification="Parse error",
                assumption_clarity=5,
                assumption_clarity_justification="Parse error",
                falsifiability=5,
                falsifiability_justification="Parse error",
                logical_coherence=5,
                logical_coherence_justification="Parse error",
                uncertainty_handling=5,
                uncertainty_handling_justification="Parse error",
                overall_score=5,
                improvement_request="Parse error occurred"
            )
