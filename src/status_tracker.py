"""Real-time agent status tracking for dashboard monitoring"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import threading

class StatusTracker:
    """Thread-safe singleton for tracking agent execution status"""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._initialized = True
        self.status_file = Path("data/agent_status.json")
        self.status_file.parent.mkdir(parents=True, exist_ok=True)

        # Initialize agent status
        self.agents = {
            # Stage 1: Data Integrity
            "raw_extractor": {"name": "Raw Extractor", "status": "idle", "type": "data-integrity", "stage": 1},
            "provenance_auditor": {"name": "Provenance Auditor", "status": "idle", "type": "data-integrity", "stage": 1},
            "feature_constructor": {"name": "Feature Constructor", "status": "idle", "type": "data-integrity", "stage": 1},

            # Stage 2: Thesis Generation
            "thesis_cash_flow": {"name": "Thesis: Cash Flow", "status": "idle", "type": "thesis", "stage": 2},
            "thesis_no_mgmt": {"name": "Thesis: No Mgmt", "status": "idle", "type": "thesis", "stage": 2},
            "thesis_credit": {"name": "Thesis: Credit Lens", "status": "idle", "type": "thesis", "stage": 2},
            "thesis_macro_shock": {"name": "Thesis: Macro Shock", "status": "idle", "type": "thesis", "stage": 2},

            # Stage 3: Evaluation
            "eval_optimist": {"name": "Optimist Evaluator", "status": "idle", "type": "evaluator", "stage": 3},
            "eval_skeptic": {"name": "Skeptic Evaluator", "status": "idle", "type": "evaluator", "stage": 3},
            "eval_forensic": {"name": "Forensic Accountant", "status": "idle", "type": "evaluator", "stage": 3},
            "eval_macro": {"name": "Macro Stressor", "status": "idle", "type": "evaluator", "stage": 3},
            "eval_breaker": {"name": "Model Breaker", "status": "idle", "type": "evaluator", "stage": 3},
            "eval_unknowns": {"name": "Unknowns Auditor", "status": "idle", "type": "evaluator", "stage": 3},

            # Stage 4: Blind Judgment
            "blind_judges": {"name": "Blind Judges", "status": "idle", "type": "judge", "stage": 4},

            # Stage 5: Aggregation
            "aggregator": {"name": "Decision Aggregator", "status": "idle", "type": "aggregation", "stage": 5}
        }

        self.run_id = None
        self.last_updated = datetime.utcnow().isoformat()
        self._save_status()

    def set_status(self, agent_id: str, status: str):
        """Update agent status: idle, running, completed, error"""
        with self._lock:
            if agent_id in self.agents:
                self.agents[agent_id]["status"] = status
                self.agents[agent_id]["last_updated"] = datetime.utcnow().isoformat()
                self.last_updated = datetime.utcnow().isoformat()
                self._save_status()

    def set_run_id(self, run_id: str):
        """Set current research run ID"""
        with self._lock:
            self.run_id = run_id
            self._save_status()

    def reset_all(self):
        """Reset all agents to idle"""
        with self._lock:
            for agent_id in self.agents:
                self.agents[agent_id]["status"] = "idle"
            self.run_id = None
            self.last_updated = datetime.utcnow().isoformat()
            self._save_status()

    def get_status(self) -> Dict:
        """Get current status of all agents"""
        with self._lock:
            return {
                "agents": [
                    {"id": agent_id, **agent_data}
                    for agent_id, agent_data in self.agents.items()
                ],
                "run_id": self.run_id,
                "last_updated": self.last_updated
            }

    def _save_status(self):
        """Persist status to file for API access"""
        status = self.get_status()
        with open(self.status_file, 'w') as f:
            json.dump(status, f, indent=2)

# Global singleton instance
tracker = StatusTracker()
