# Project File Manifest

## Documentation Files

- `README.md` - Project overview and architecture
- `SETUP.md` - Detailed installation and configuration guide
- `QUICK_START.md` - Quick reference for common operations
- `IMPLEMENTATION_COMPLETE.md` - Implementation checklist and verification
- `PROJECT_SUMMARY.md` - Comprehensive system summary
- `MANIFEST.md` - This file (complete file listing)

## Configuration Files

- `requirements.txt` - Python dependencies
- `.env.example` - Environment variable template
- `.gitignore` - Git ignore patterns

## Core Application

### Entry Points
- `src/main.py` - CLI entry point for running analyses
- `src/api_server.py` - Flask API server for monitoring
- `verify_setup.py` - Setup verification script

### Workflow Orchestration
- `src/graph.py` - LangGraph workflow definition with 15 agents
- `src/state.py` - State schema (TypedDict + dataclasses)
- `src/status_tracker.py` - Real-time agent status tracking

### Configuration
- `config/__init__.py`
- `config/settings.py` - Environment variables, API key
- `config/agent_prompts.py` - All 15 agent system prompts (exact as specified)

### Agents (15 Total)

#### Base
- `src/agents/__init__.py`
- `src/agents/base.py` - Base agent class with Claude API integration

#### Stage 1: Data Integrity (3 agents)
- `src/agents/data_integrity.py`
  - RawExtractor
  - ProvenanceAuditor
  - FeatureConstructor

#### Stage 2: Thesis Generators (4 agents)
- `src/agents/thesis_generators.py`
  - CashFlowOnlyGenerator
  - NoMgmtCommentaryGenerator
  - CreditLensGenerator
  - MacroShockGenerator

#### Stage 3: Evaluators (6 agents)
- `src/agents/evaluators.py`
  - OptimistEvaluator
  - SkepticEvaluator
  - ForensicAccountant
  - MacroStressor
  - ModelBreaker
  - UnknownsAuditor

#### Stage 4: Blind Judge (1 agent, multiple instances)
- `src/agents/judge.py`
  - BlindJudge

#### Stage 5: Aggregator (1 agent)
- `src/agents/aggregator.py`
  - DecisionAggregator

### Scoring Logic
- `src/scoring/__init__.py`
- `src/scoring/judge_scoring.py` - Extract dimension scores from judges
- `src/scoring/variance.py` - Calculate disagreement metrics
- `src/scoring/minority_signals.py` - Detect minority signals, non-linear aggregation

### Randomization
- `src/randomization/__init__.py`
- `src/randomization/prompt_hooks.py` - Temperature randomization for parallel agents

### Persistence
- `src/persistence/__init__.py`
- `src/persistence/database.py` - SQLite database operations
- `src/persistence/schemas.sql` - Database schema (9 tables)

### Utilities
- `src/utils/__init__.py`
- `src/utils/validators.py` - Input validation

## Test Suite

- `tests/__init__.py`
- `tests/test_agents.py` - Agent initialization tests
- `tests/test_scoring.py` - Scoring logic unit tests
- `tests/test_workflow.py` - Integration test stubs

## Data Files

- `data/sample_input.json` - Sample financial data for testing
- `data/agent_status.json` - Real-time agent status (runtime, auto-generated)
- `data/research.db` - SQLite database (runtime, auto-generated)

## Total File Count

- **Documentation**: 6 files
- **Configuration**: 3 files
- **Core Application**: 3 files
- **Workflow**: 3 files
- **Config Module**: 3 files
- **Agents**: 6 files (implementing 15 agent classes)
- **Scoring**: 4 files
- **Randomization**: 2 files
- **Persistence**: 3 files
- **Utilities**: 2 files
- **Tests**: 4 files
- **Data**: 1 file (2 auto-generated at runtime)

**Total**: ~40 files

## Agent Class Mapping

| Agent # | Name | File | Class |
|---------|------|------|-------|
| 1 | Raw Extractor | data_integrity.py | RawExtractor |
| 2 | Provenance Auditor | data_integrity.py | ProvenanceAuditor |
| 3 | Feature Constructor | data_integrity.py | FeatureConstructor |
| 4 | Cash Flow Only | thesis_generators.py | CashFlowOnlyGenerator |
| 5 | No Mgmt Commentary | thesis_generators.py | NoMgmtCommentaryGenerator |
| 6 | Credit Lens | thesis_generators.py | CreditLensGenerator |
| 7 | Macro Shock | thesis_generators.py | MacroShockGenerator |
| 8 | Optimist Evaluator | evaluators.py | OptimistEvaluator |
| 9 | Skeptic Evaluator | evaluators.py | SkepticEvaluator |
| 10 | Forensic Accountant | evaluators.py | ForensicAccountant |
| 11 | Macro Stressor | evaluators.py | MacroStressor |
| 12 | Model Breaker | evaluators.py | ModelBreaker |
| 13 | Unknowns Auditor | evaluators.py | UnknownsAuditor |
| 14 | Blind Judge | judge.py | BlindJudge |
| 15 | Decision Aggregator | aggregator.py | DecisionAggregator |

## LangGraph Node Mapping

| Stage | Node ID | Agent Class |
|-------|---------|-------------|
| 1 | raw_extractor | RawExtractor |
| 1 | provenance_auditor | ProvenanceAuditor |
| 1 | feature_constructor | FeatureConstructor |
| 2 | thesis_cash_flow | CashFlowOnlyGenerator |
| 2 | thesis_no_mgmt | NoMgmtCommentaryGenerator |
| 2 | thesis_credit | CreditLensGenerator |
| 2 | thesis_macro_shock | MacroShockGenerator |
| 3 | eval_optimist | OptimistEvaluator |
| 3 | eval_skeptic | SkepticEvaluator |
| 3 | eval_forensic | ForensicAccountant |
| 3 | eval_macro | MacroStressor |
| 3 | eval_breaker | ModelBreaker |
| 3 | eval_unknowns | UnknownsAuditor |
| 4 | blind_judges | BlindJudge (multiple instances) |
| 5 | aggregator | DecisionAggregator |

## Database Tables

1. `research_runs` - Run metadata (run_id, timestamp, status)
2. `source_documents` - Input documents
3. `extracted_facts` - Raw Extractor outputs
4. `audit_issues` - Provenance Auditor findings
5. `feature_sets` - Feature Constructor outputs
6. `theses` - Thesis Generator outputs
7. `evaluations` - Evaluator outputs
8. `judge_scores` - Blind Judge scorecards
9. `decisions` - Final decisions with conditions

## API Endpoints (Optional)

- `GET /api/status` - Get current agent status
- `POST /api/reset` - Reset all agents to idle
- `GET /api/health` - Health check

## Dependencies

### Core
- `anthropic>=0.18.0` - Claude API client
- `langgraph>=0.0.40` - Workflow orchestration
- `python-dotenv>=1.0.0` - Environment variables
- `numpy>=1.24.0` - Numerical computations

### Testing
- `pytest>=7.4.0` - Test framework

### Monitoring (Optional)
- `flask>=3.0.0` - API server
- `flask-cors>=4.0.0` - CORS support

## File Size Estimates

- **Code**: ~5,000 lines across all Python files
- **Documentation**: ~3,000 lines across markdown files
- **Tests**: ~500 lines
- **Database Schema**: ~200 lines SQL

## Revision History

- **2026-02-05**: Initial implementation complete
  - All 15 agents implemented
  - LangGraph workflow operational
  - SQLite persistence working
  - Test suite created
  - Documentation complete
  - User enhancements: status tracking, API server

---

**Implementation Status**: ✅ COMPLETE

All files are in place and the system is ready for use.
