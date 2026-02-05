import sqlite3
import json
from typing import List, Dict, Any
from pathlib import Path
from src.state import *

class ResearchDatabase:
    def __init__(self, db_path: str = "data/research.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self._initialize_schema()

    def _initialize_schema(self):
        """Create tables if they don't exist"""
        schema_path = Path(__file__).parent / "schemas.sql"
        with open(schema_path, 'r') as f:
            schema = f.read()
        self.conn.executescript(schema)
        self.conn.commit()

    def save_run(self, run_id: str, state: ResearchState):
        """Save entire research run to database"""
        cursor = self.conn.cursor()

        # Insert run
        cursor.execute(
            "INSERT INTO research_runs (run_id, timestamp, status) VALUES (?, ?, ?)",
            (run_id, state["timestamp"], "completed")
        )

        # Insert source documents
        for doc in state["source_documents"]:
            cursor.execute(
                "INSERT INTO source_documents (run_id, name, type, content, timestamp) VALUES (?, ?, ?, ?, ?)",
                (run_id, doc.name, doc.type, doc.content, doc.timestamp)
            )

        # Insert extracted facts
        for fact in state["extracted_facts"]:
            cursor.execute(
                "INSERT INTO extracted_facts (run_id, fact, source_ref, timestamp) VALUES (?, ?, ?, ?)",
                (run_id, fact.fact, fact.source_ref, fact.timestamp)
            )

        # Insert audit issues
        for issue in state["audit_issues"]:
            cursor.execute(
                "INSERT INTO audit_issues (run_id, issue, severity, source) VALUES (?, ?, ?, ?)",
                (run_id, issue.issue, issue.severity, issue.source)
            )

        # Insert feature sets
        for feature_set in state["feature_sets"]:
            cursor.execute(
                """INSERT INTO feature_sets
                (run_id, category, metrics_json, calculations_json, missing_inputs_json)
                VALUES (?, ?, ?, ?, ?)""",
                (run_id, feature_set.category, json.dumps(feature_set.metrics),
                 json.dumps(feature_set.calculations), json.dumps(feature_set.missing_inputs))
            )

        # Insert theses
        thesis_id_map = {}
        for thesis in state["theses"]:
            cursor.execute(
                """INSERT INTO theses
                (run_id, generator_type, thesis_text, evidence_json, assumptions_json,
                 falsifiable_signals_json, confidence, confidence_justification)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (run_id, thesis.generator_type, thesis.thesis_text,
                 json.dumps(thesis.evidence), json.dumps(thesis.assumptions),
                 json.dumps(thesis.falsifiable_signals), thesis.confidence,
                 thesis.confidence_justification)
            )
            thesis_id_map[thesis.generator_type] = cursor.lastrowid

        # Insert evaluations
        for evaluation in state["evaluations"]:
            thesis_db_id = thesis_id_map.get(evaluation.thesis_id)
            cursor.execute(
                """INSERT INTO evaluations
                (run_id, thesis_id, evaluator_type, findings_json, confidence)
                VALUES (?, ?, ?, ?, ?)""",
                (run_id, thesis_db_id, evaluation.evaluator_type,
                 json.dumps(evaluation.findings), evaluation.confidence)
            )

        # Insert judge scores
        for score in state["judge_scores"]:
            cursor.execute(
                """INSERT INTO judge_scores
                (run_id, analysis_id, evidence_grounding, evidence_grounding_justification,
                 assumption_clarity, assumption_clarity_justification, falsifiability,
                 falsifiability_justification, logical_coherence, logical_coherence_justification,
                 uncertainty_handling, uncertainty_handling_justification, overall_score,
                 improvement_request)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (run_id, score.analysis_id, score.evidence_grounding,
                 score.evidence_grounding_justification, score.assumption_clarity,
                 score.assumption_clarity_justification, score.falsifiability,
                 score.falsifiability_justification, score.logical_coherence,
                 score.logical_coherence_justification, score.uncertainty_handling,
                 score.uncertainty_handling_justification, score.overall_score,
                 score.improvement_request)
            )

        # Insert final decision
        if state["final_decision"]:
            decision = state["final_decision"]
            cursor.execute(
                """INSERT INTO decisions
                (run_id, decision, mean_scores_json, disagreement_metrics_json,
                 minority_alerts_json, conditions_json, next_steps_json, rationale)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (run_id, decision.decision, json.dumps(decision.mean_scores),
                 json.dumps(decision.disagreement_metrics),
                 json.dumps(decision.minority_alerts),
                 json.dumps(decision.conditions) if decision.conditions else None,
                 json.dumps(decision.next_steps) if decision.next_steps else None,
                 decision.rationale)
            )

        self.conn.commit()

    def load_run(self, run_id: str) -> ResearchState:
        """Load a research run from database"""
        # TODO: Implement retrieval logic
        pass

    def close(self):
        self.conn.close()
