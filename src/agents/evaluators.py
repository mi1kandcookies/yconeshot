"""Evaluator agents that examine all theses"""
from typing import Dict, Any
import json
from src.agents.base import BaseAgent
from src.state import Evaluation
from config.agent_prompts import (
    OPTIMIST_EVALUATOR_PROMPT,
    SKEPTIC_EVALUATOR_PROMPT,
    FORENSIC_ACCOUNTANT_PROMPT,
    MACRO_STRESSOR_PROMPT,
    MODEL_BREAKER_PROMPT,
    UNKNOWNS_AUDITOR_PROMPT
)

class BaseEvaluator(BaseAgent):
    """Base class for evaluators"""

    def build_user_message(self, state: Dict[str, Any]) -> str:
        """Build user message with all theses"""
        message_parts = ["Evaluate the following investment theses:\n\n"]

        for i, thesis in enumerate(state["theses"], 1):
            message_parts.append(f"=== THESIS {i}: {thesis.generator_type} ===\n")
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
            message_parts.append(f"Justification: {thesis.confidence_justification}\n\n")

        message_parts.append("\nProvide your evaluation for EACH thesis separately in JSON format as an array of objects with fields:")
        message_parts.append("\n- thesis_id: string (generator_type)")
        message_parts.append("\n- findings: object (evaluator-specific)")
        message_parts.append("\n- confidence: integer (0-100)")

        return "".join(message_parts)

    def parse_response(self, response: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Parse evaluations from response"""
        try:
            # Look for JSON array
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                evaluations_data = json.loads(json_str)
                for eval_data in evaluations_data:
                    eval_data["evaluator_type"] = self.agent_type
                    evaluation = Evaluation(**eval_data)
                    state["evaluations"].append(evaluation)
            else:
                # Try single object
                start_idx = response.find('{')
                end_idx = response.rfind('}') + 1
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response[start_idx:end_idx]
                    eval_data = json.loads(json_str)
                    # If single object, apply to first thesis
                    if state["theses"]:
                        eval_data["evaluator_type"] = self.agent_type
                        eval_data["thesis_id"] = state["theses"][0].generator_type
                        evaluation = Evaluation(**eval_data)
                        state["evaluations"].append(evaluation)
        except (json.JSONDecodeError, KeyError) as e:
            # Fallback
            pass

        return state


class OptimistEvaluator(BaseEvaluator):
    """Optimist evaluator - strengthen defensible claims"""

    def __init__(self):
        super().__init__(
            agent_type="optimist_evaluator",
            system_prompt=OPTIMIST_EVALUATOR_PROMPT
        )


class SkepticEvaluator(BaseEvaluator):
    """Skeptic evaluator - identify weak links"""

    def __init__(self):
        super().__init__(
            agent_type="skeptic_evaluator",
            system_prompt=SKEPTIC_EVALUATOR_PROMPT
        )


class ForensicAccountant(BaseEvaluator):
    """Forensic accountant - scrutinize accounting"""

    def __init__(self):
        super().__init__(
            agent_type="forensic_accountant",
            system_prompt=FORENSIC_ACCOUNTANT_PROMPT
        )


class MacroStressor(BaseEvaluator):
    """Macro stressor - test macro sensitivity"""

    def __init__(self):
        super().__init__(
            agent_type="macro_stressor",
            system_prompt=MACRO_STRESSOR_PROMPT
        )


class ModelBreaker(BaseEvaluator):
    """Model breaker - identify failure modes"""

    def __init__(self):
        super().__init__(
            agent_type="model_breaker",
            system_prompt=MODEL_BREAKER_PROMPT
        )


class UnknownsAuditor(BaseEvaluator):
    """Unknowns auditor - identify what's unknown"""

    def __init__(self):
        super().__init__(
            agent_type="unknowns_auditor",
            system_prompt=UNKNOWNS_AUDITOR_PROMPT
        )
