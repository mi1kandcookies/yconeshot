"""Verification script to test system setup"""
import sys
import os

def check_imports():
    """Check if all required modules can be imported"""
    print("Checking imports...")
    try:
        import anthropic
        print("[OK] anthropic")
    except ImportError:
        print("[FAIL] anthropic - run: pip install anthropic")
        return False

    try:
        import langgraph
        print("[OK] langgraph")
    except ImportError:
        print("[FAIL] langgraph - run: pip install langgraph")
        return False

    try:
        import numpy
        print("[OK] numpy")
    except ImportError:
        print("[FAIL] numpy - run: pip install numpy")
        return False

    try:
        from dotenv import load_dotenv
        print("[OK] python-dotenv")
    except ImportError:
        print("[FAIL] python-dotenv - run: pip install python-dotenv")
        return False

    return True

def check_api_key():
    """Check if API key is configured"""
    print("\nChecking API key configuration...")
    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("[FAIL] ANTHROPIC_API_KEY not found in .env file")
        print("  Create .env file with: ANTHROPIC_API_KEY=your_key_here")
        return False

    if api_key == "your_api_key_here":
        print("[FAIL] ANTHROPIC_API_KEY is still the placeholder value")
        print("  Update .env with your actual API key")
        return False

    print(f"[OK] API key found (starts with: {api_key[:10]}...)")
    return True

def check_project_structure():
    """Check if all required files exist"""
    print("\nChecking project structure...")
    required_files = [
        "config/__init__.py",
        "config/settings.py",
        "config/agent_prompts.py",
        "src/__init__.py",
        "src/state.py",
        "src/graph.py",
        "src/main.py",
        "src/agents/__init__.py",
        "src/agents/base.py",
        "src/agents/data_integrity.py",
        "src/agents/thesis_generators.py",
        "src/agents/evaluators.py",
        "src/agents/judge.py",
        "src/agents/aggregator.py",
        "src/scoring/__init__.py",
        "src/scoring/judge_scoring.py",
        "src/scoring/variance.py",
        "src/scoring/minority_signals.py",
        "src/persistence/__init__.py",
        "src/persistence/database.py",
        "src/persistence/schemas.sql",
        "requirements.txt",
        "README.md",
    ]

    all_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"[OK] {file_path}")
        else:
            print(f"[FAIL] {file_path}")
            all_exist = False

    return all_exist

def test_scoring_logic():
    """Test scoring functions"""
    print("\nTesting scoring logic...")
    try:
        from src.scoring.variance import calculate_disagreement_metrics
        from src.scoring.minority_signals import detect_minority_signals, non_linear_aggregate

        # Test variance
        scores = [7, 8, 7, 9, 8]
        metrics = calculate_disagreement_metrics(scores)
        assert "variance" in metrics
        print("[OK] Disagreement metrics calculation")

        # Test minority signals
        scores = [5, 5, 6, 5, 9]
        signals = detect_minority_signals(scores, threshold=8.0, minority_fraction=0.25)
        assert len(signals) > 0
        print("[OK] Minority signal detection")

        # Test non-linear aggregation
        result = non_linear_aggregate(scores)
        assert result > 0
        print("[OK] Non-linear aggregation")

        return True
    except Exception as e:
        print(f"[FAIL] Scoring logic test failed: {e}")
        return False

def test_agent_initialization():
    """Test that agents can be initialized"""
    print("\nTesting agent initialization...")
    try:
        from src.agents.data_integrity import RawExtractor, ProvenanceAuditor, FeatureConstructor
        from src.agents.thesis_generators import CashFlowOnlyGenerator
        from src.agents.evaluators import OptimistEvaluator
        from src.agents.judge import BlindJudge
        from src.agents.aggregator import DecisionAggregator

        # Initialize agents (without API calls)
        agents = [
            RawExtractor(),
            ProvenanceAuditor(),
            FeatureConstructor(),
            CashFlowOnlyGenerator(),
            OptimistEvaluator(),
            BlindJudge(),
            DecisionAggregator()
        ]

        for agent in agents:
            assert agent.agent_type is not None
            assert agent.system_prompt is not None

        print(f"[OK] Successfully initialized {len(agents)} agents")
        return True
    except Exception as e:
        print(f"[FAIL] Agent initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_graph_build():
    """Test that the research graph can be built"""
    print("\nTesting graph build...")
    try:
        from src.graph import build_research_graph

        graph = build_research_graph()
        assert graph is not None
        print("[OK] Research graph built successfully")
        return True
    except Exception as e:
        print(f"[FAIL] Graph build failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all verification checks"""
    print("="*60)
    print("AI Native Hedge Fund Research System - Setup Verification")
    print("="*60)

    checks = [
        ("Import Check", check_imports),
        ("Project Structure", check_project_structure),
        ("API Key Configuration", check_api_key),
        ("Scoring Logic", test_scoring_logic),
        ("Agent Initialization", test_agent_initialization),
        ("Graph Build", test_graph_build),
    ]

    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n[FAIL] {name} failed with exception: {e}")
            results[name] = False

    print("\n" + "="*60)
    print("VERIFICATION SUMMARY")
    print("="*60)

    all_passed = True
    for name, result in results.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status}: {name}")
        if not result:
            all_passed = False

    print("="*60)

    if all_passed:
        print("\n[OK] All checks passed! System is ready to use.")
        print("\nNext steps:")
        print("  1. Review data/sample_input.json")
        print("  2. Run: python -m src.main data/sample_input.json")
        print("  3. Check results in data/research.db")
        return 0
    else:
        print("\n[FAIL] Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Run: pip install -r requirements.txt")
        print("  - Create .env file with your ANTHROPIC_API_KEY")
        return 1

if __name__ == "__main__":
    sys.exit(main())
