#!/usr/bin/env python3
"""
Test script to verify status tracking and dashboard integration.
Simulates agent execution without calling the Anthropic API.
"""
import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.status_tracker import tracker

def test_status_tracking():
    """Simulate agent execution to test status tracking"""

    print("=" * 70)
    print("Testing Agent Status Tracking")
    print("=" * 70)
    print("\nThis will simulate agent execution to verify the dashboard updates.\n")
    print("Open http://localhost:5173 in your browser to see live updates!\n")
    print("=" * 70)
    print()

    # Set a test run ID
    tracker.set_run_id("test-run-12345678")
    print("✓ Set run ID: test-run-12345678\n")

    # Reset all to idle
    tracker.reset_all()
    print("✓ Reset all agents to idle\n")

    # Simulate Stage 1: Data Integrity (sequential)
    print("Stage 1: Data Integrity")
    print("-" * 40)

    agents_stage1 = ["raw_extractor", "provenance_auditor", "feature_constructor"]
    for agent in agents_stage1:
        tracker.set_status(agent, "running")
        print(f"  → {agent}: running")
        time.sleep(2)  # Simulate work
        tracker.set_status(agent, "completed")
        print(f"  ✓ {agent}: completed")
        time.sleep(1)

    print()

    # Simulate Stage 2: Thesis Generation (parallel)
    print("Stage 2: Thesis Generation (parallel)")
    print("-" * 40)

    thesis_agents = ["thesis_cash_flow", "thesis_no_mgmt", "thesis_credit", "thesis_macro_shock"]

    # Start all in parallel
    for agent in thesis_agents:
        tracker.set_status(agent, "running")
        print(f"  → {agent}: running")

    print("  ... all thesis generators running in parallel ...")
    time.sleep(3)

    # Complete them one by one
    for agent in thesis_agents:
        tracker.set_status(agent, "completed")
        print(f"  ✓ {agent}: completed")
        time.sleep(1)

    print()

    # Simulate Stage 3: Evaluation (parallel)
    print("Stage 3: Evaluation (parallel)")
    print("-" * 40)

    eval_agents = ["eval_optimist", "eval_skeptic", "eval_forensic",
                   "eval_macro", "eval_breaker", "eval_unknowns"]

    # Start all evaluators
    for agent in eval_agents:
        tracker.set_status(agent, "running")
        print(f"  → {agent}: running")

    print("  ... all evaluators running in parallel ...")
    time.sleep(4)

    # Complete them
    for agent in eval_agents:
        tracker.set_status(agent, "completed")
        print(f"  ✓ {agent}: completed")
        time.sleep(0.5)

    print()

    # Simulate Stage 4: Blind Judgment
    print("Stage 4: Blind Judgment")
    print("-" * 40)

    tracker.set_status("blind_judges", "running")
    print("  → blind_judges: running")
    time.sleep(3)
    tracker.set_status("blind_judges", "completed")
    print("  ✓ blind_judges: completed")

    print()

    # Simulate Stage 5: Aggregation
    print("Stage 5: Aggregation")
    print("-" * 40)

    tracker.set_status("aggregator", "running")
    print("  → aggregator: running")
    time.sleep(2)
    tracker.set_status("aggregator", "completed")
    print("  ✓ aggregator: completed")

    print()
    print("=" * 70)
    print("✓ Test Complete!")
    print("=" * 70)
    print("\nAll agents executed successfully.")
    print("Check the dashboard at http://localhost:5173 to verify updates.\n")

    # Keep status visible for a bit
    print("Status will remain for 10 seconds, then reset to idle...")
    time.sleep(10)

    tracker.reset_all()
    print("\n✓ Reset all agents to idle")

if __name__ == "__main__":
    try:
        test_status_tracking()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        tracker.reset_all()
        sys.exit(0)
