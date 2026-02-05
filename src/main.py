import uuid
from datetime import datetime
from typing import List
from src.graph import build_research_graph
from src.state import ResearchState, SourceDocument
from src.persistence.database import ResearchDatabase
from src.utils.validators import validate_source_documents
import json

def run_research_workflow(source_documents: List[SourceDocument]) -> ResearchState:
    """
    Execute the complete research workflow.

    Args:
        source_documents: List of source documents to analyze

    Returns:
        Final research state with decision
    """
    # Validate inputs
    validate_source_documents(source_documents)

    # Initialize state
    run_id = str(uuid.uuid4())
    initial_state: ResearchState = {
        "source_documents": source_documents,
        "extracted_facts": [],
        "audit_issues": [],
        "coverage_checklist": {},
        "feature_sets": [],
        "theses": [],
        "evaluations": [],
        "judge_scores": [],
        "final_decision": None,
        "run_id": run_id,
        "timestamp": datetime.utcnow().isoformat()
    }

    # Build and run graph
    print(f"Building research graph...")
    graph = build_research_graph()

    print(f"Running research workflow (run_id: {run_id})...")
    final_state = graph.invoke(initial_state)

    # Persist to database
    print(f"Saving results to database...")
    db = ResearchDatabase()
    db.save_run(run_id, final_state)
    db.close()

    return final_state

def main():
    """CLI entry point"""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m src.main <source_documents.json>")
        print("\nExample source_documents.json format:")
        print(json.dumps([
            {
                "name": "10-K FY2023",
                "type": "SEC_FILING",
                "content": "Financial statement content here...",
                "timestamp": "2024-02-15"
            }
        ], indent=2))
        sys.exit(1)

    # Load source documents
    with open(sys.argv[1], 'r') as f:
        docs_data = json.load(f)

    source_documents = [
        SourceDocument(**doc) for doc in docs_data
    ]

    print(f"Starting research workflow with {len(source_documents)} source documents...")

    final_state = run_research_workflow(source_documents)

    # Print decision
    decision = final_state["final_decision"]
    print("\n" + "="*80)
    print("FINAL DECISION")
    print("="*80)
    print(f"Decision: {decision.decision}")
    print(f"Rationale: {decision.rationale}")

    if decision.conditions:
        print(f"\nConditions: {json.dumps(decision.conditions, indent=2)}")

    if decision.next_steps:
        print(f"\nNext Steps:")
        for step in decision.next_steps:
            print(f"  - {step}")

    print(f"\nMean Scores: {json.dumps(decision.mean_scores, indent=2)}")
    print(f"Disagreement Metrics: {json.dumps(decision.disagreement_metrics, indent=2)}")

    if decision.minority_alerts:
        print(f"\nMinority Signals Detected:")
        for alert in decision.minority_alerts:
            print(f"  - {alert}")

    print(f"\nFull results saved to database (run_id: {final_state['run_id']})")

if __name__ == "__main__":
    main()
