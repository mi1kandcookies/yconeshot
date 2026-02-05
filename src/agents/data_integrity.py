"""Data integrity agents: Raw Extractor, Provenance Auditor, Feature Constructor"""
from typing import Dict, Any
import json
from src.agents.base import BaseAgent
from src.state import ExtractedFact, AuditIssue, FeatureSet
from config.agent_prompts import (
    RAW_EXTRACTOR_PROMPT,
    PROVENANCE_AUDITOR_PROMPT,
    FEATURE_CONSTRUCTOR_PROMPT
)

class RawExtractor(BaseAgent):
    """Extract and normalize facts from source documents"""

    def __init__(self):
        super().__init__(
            agent_type="raw_extractor",
            system_prompt=RAW_EXTRACTOR_PROMPT
        )

    def build_user_message(self, state: Dict[str, Any]) -> str:
        """Build user message with source documents"""
        message_parts = ["Extract facts from the following source documents:\n\n"]

        for doc in state["source_documents"]:
            message_parts.append(f"=== DOCUMENT: {doc.name} ===\n")
            message_parts.append(f"Type: {doc.type}\n")
            message_parts.append(f"Timestamp: {doc.timestamp}\n")
            message_parts.append(f"Content:\n{doc.content}\n\n")

        message_parts.append("\nOutput facts in JSON format as a list of objects with fields: fact, source_ref, timestamp")

        return "".join(message_parts)

    def parse_response(self, response: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Parse extracted facts from response"""
        # Try to extract JSON from response
        try:
            # Look for JSON array in response
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                facts_data = json.loads(json_str)
                state["extracted_facts"] = [
                    ExtractedFact(**fact) for fact in facts_data
                ]
            else:
                # Fallback: parse line by line
                state["extracted_facts"] = []
        except json.JSONDecodeError:
            # Fallback: treat entire response as extracted facts
            state["extracted_facts"] = []

        return state


class ProvenanceAuditor(BaseAgent):
    """Validate dataset completeness, freshness, and provenance"""

    def __init__(self):
        super().__init__(
            agent_type="provenance_auditor",
            system_prompt=PROVENANCE_AUDITOR_PROMPT
        )

    def build_user_message(self, state: Dict[str, Any]) -> str:
        """Build user message with source documents and extracted facts"""
        message_parts = ["Audit the following dataset:\n\n"]

        message_parts.append("=== SOURCE DOCUMENTS ===\n")
        for doc in state["source_documents"]:
            message_parts.append(f"- {doc.name} ({doc.type}, {doc.timestamp})\n")

        message_parts.append("\n=== EXTRACTED FACTS ===\n")
        for fact in state["extracted_facts"][:50]:  # Limit to first 50
            message_parts.append(f"- {fact.fact} [Source: {fact.source_ref}]\n")

        if len(state["extracted_facts"]) > 50:
            message_parts.append(f"... and {len(state['extracted_facts']) - 50} more facts\n")

        message_parts.append("\nOutput:\n")
        message_parts.append("1. Coverage checklist (JSON object with boolean values)\n")
        message_parts.append("2. Issues (JSON array with fields: issue, severity, source)\n")
        message_parts.append("3. Questions that must be resolved\n")

        return "".join(message_parts)

    def parse_response(self, response: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Parse audit results from response"""
        # Try to extract JSON objects
        try:
            # Look for coverage checklist
            if "coverage" in response.lower() or "checklist" in response.lower():
                # Extract first JSON object
                start_idx = response.find('{')
                end_idx = response.find('}', start_idx) + 1
                if start_idx != -1 and end_idx > start_idx:
                    checklist_json = response[start_idx:end_idx]
                    state["coverage_checklist"] = json.loads(checklist_json)

            # Look for issues array
            if "issue" in response.lower():
                start_idx = response.find('[', response.find("issue"))
                if start_idx == -1:
                    start_idx = response.find('[')
                end_idx = response.rfind(']') + 1
                if start_idx != -1 and end_idx > start_idx:
                    issues_json = response[start_idx:end_idx]
                    issues_data = json.loads(issues_json)
                    state["audit_issues"] = [
                        AuditIssue(**issue) for issue in issues_data
                    ]
        except (json.JSONDecodeError, KeyError):
            # Fallback
            state["coverage_checklist"] = {}
            state["audit_issues"] = []

        return state


class FeatureConstructor(BaseAgent):
    """Convert extracted facts into feature sets"""

    def __init__(self):
        super().__init__(
            agent_type="feature_constructor",
            system_prompt=FEATURE_CONSTRUCTOR_PROMPT
        )

    def build_user_message(self, state: Dict[str, Any]) -> str:
        """Build user message with extracted facts"""
        message_parts = ["Construct feature sets from the following facts:\n\n"]

        message_parts.append("=== EXTRACTED FACTS ===\n")
        for fact in state["extracted_facts"]:
            message_parts.append(f"- {fact.fact} [Source: {fact.source_ref}, Time: {fact.timestamp}]\n")

        message_parts.append("\nOutput feature sets in JSON format as array of objects with fields:")
        message_parts.append("\n- category: string")
        message_parts.append("\n- metrics: object (metric name -> value)")
        message_parts.append("\n- calculations: object (metric name -> calculation formula)")
        message_parts.append("\n- missing_inputs: array of strings")

        return "".join(message_parts)

    def parse_response(self, response: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Parse feature sets from response"""
        try:
            # Look for JSON array
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                features_data = json.loads(json_str)
                state["feature_sets"] = [
                    FeatureSet(**feature) for feature in features_data
                ]
        except (json.JSONDecodeError, KeyError):
            state["feature_sets"] = []

        return state
