"""Thesis generator agents with different analytical constraints"""
from typing import Dict, Any
import json
from src.agents.base import BaseAgent
from src.state import Thesis
from config.agent_prompts import (
    THESIS_CASH_FLOW_PROMPT,
    THESIS_NO_MGMT_PROMPT,
    THESIS_CREDIT_LENS_PROMPT,
    THESIS_MACRO_SHOCK_PROMPT
)

class BaseThesisGenerator(BaseAgent):
    """Base class for thesis generators"""

    def build_user_message(self, state: Dict[str, Any]) -> str:
        """Build user message with feature sets"""
        message_parts = ["Build an investment thesis using the following data:\n\n"]

        message_parts.append("=== FEATURE SETS ===\n")
        for feature_set in state["feature_sets"]:
            message_parts.append(f"\n## {feature_set.category}\n")
            message_parts.append("Metrics:\n")
            for metric, value in feature_set.metrics.items():
                message_parts.append(f"  - {metric}: {value}\n")
            if feature_set.calculations:
                message_parts.append("Calculations:\n")
                for metric, calc in feature_set.calculations.items():
                    message_parts.append(f"  - {metric}: {calc}\n")
            if feature_set.missing_inputs:
                message_parts.append(f"Missing inputs: {', '.join(feature_set.missing_inputs)}\n")

        message_parts.append("\n=== EXTRACTED FACTS (Sample) ===\n")
        for fact in state["extracted_facts"][:20]:
            message_parts.append(f"- {fact.fact} [Source: {fact.source_ref}]\n")

        message_parts.append("\nOutput your thesis in JSON format with fields:")
        message_parts.append("\n- thesis_text: string (≤200 words)")
        message_parts.append("\n- evidence: array of strings (5-10 bullets with citations)")
        message_parts.append("\n- assumptions: array of strings (top 5)")
        message_parts.append("\n- falsifiable_signals: array of strings (3 disconfirming signals)")
        message_parts.append("\n- confidence: integer (0-100)")
        message_parts.append("\n- confidence_justification: string")

        return "".join(message_parts)

    def parse_response(self, response: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Parse thesis from response"""
        try:
            # Look for JSON object
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                thesis_data = json.loads(json_str)
                thesis_data["generator_type"] = self.agent_type

                thesis = Thesis(**thesis_data)
                state["theses"].append(thesis)
        except (json.JSONDecodeError, KeyError) as e:
            # Fallback: create empty thesis
            pass

        return state


class CashFlowOnlyGenerator(BaseThesisGenerator):
    """Thesis generator using cash flow only"""

    def __init__(self):
        super().__init__(
            agent_type="cash_flow_only",
            system_prompt=THESIS_CASH_FLOW_PROMPT
        )


class NoMgmtCommentaryGenerator(BaseThesisGenerator):
    """Thesis generator ignoring management commentary"""

    def __init__(self):
        super().__init__(
            agent_type="no_mgmt_commentary",
            system_prompt=THESIS_NO_MGMT_PROMPT
        )


class CreditLensGenerator(BaseThesisGenerator):
    """Thesis generator using credit lens"""

    def __init__(self):
        super().__init__(
            agent_type="credit_lens",
            system_prompt=THESIS_CREDIT_LENS_PROMPT
        )


class MacroShockGenerator(BaseThesisGenerator):
    """Thesis generator assuming macro shock"""

    def __init__(self):
        super().__init__(
            agent_type="macro_shock",
            system_prompt=THESIS_MACRO_SHOCK_PROMPT
        )
