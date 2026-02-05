# Setup Guide

## Prerequisites

- Python 3.8 or higher
- Anthropic API key

## Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Configure environment**:
```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:
```
ANTHROPIC_API_KEY=sk-ant-xxxxx
```

3. **Verify installation**:
```bash
python -m pytest tests/test_scoring.py -v
```

## Running the System

### Basic Usage

```bash
python -m src.main data/sample_input.json
```

### Input Format

Create a JSON file with source documents:

```json
[
  {
    "name": "10-K FY2023",
    "type": "SEC_FILING",
    "content": "Full text of financial statements...",
    "timestamp": "2024-02-15"
  },
  {
    "name": "Q4 Earnings Transcript",
    "type": "EARNINGS_TRANSCRIPT",
    "content": "Earnings call transcript...",
    "timestamp": "2024-02-01"
  }
]
```

### Document Types

Supported document types:
- `SEC_FILING` - 10-K, 10-Q, 8-K filings
- `EARNINGS_TRANSCRIPT` - Earnings call transcripts
- `FINANCIAL_STATEMENT` - Standalone financial statements
- `MACRO_DATA` - Macroeconomic data

## Architecture Overview

### Workflow Stages

1. **Data Integrity** (Sequential)
   - Raw Extractor: Extract facts from documents
   - Provenance Auditor: Validate completeness and quality
   - Feature Constructor: Build metric sets

2. **Thesis Generation** (Parallel)
   - 4 independent thesis generators with different constraints
   - Cash Flow Only
   - No Management Commentary
   - Credit Lens
   - Macro Shock

3. **Evaluation** (Crosswise)
   - 6 adversarial evaluators examine ALL theses
   - Optimist, Skeptic, Forensic Accountant
   - Macro Stressor, Model Breaker, Unknowns Auditor

4. **Blind Judgment** (Parallel)
   - Multiple blind judges score quality metrics
   - No knowledge of other judges

5. **Aggregation** (Final Gate)
   - Decision Aggregator produces PROCEED/HOLD/REJECT
   - Non-linear aggregation preserves minority signals

### Database

All results are saved to SQLite database at `data/research.db`.

Query example:
```sql
SELECT run_id, decision, rationale
FROM decisions
ORDER BY id DESC
LIMIT 10;
```

## Testing

### Run all tests
```bash
python -m pytest tests/ -v
```

### Run specific test file
```bash
python -m pytest tests/test_scoring.py -v
```

### Test coverage
```bash
python -m pytest --cov=src tests/
```

## Key Design Principles

1. **Role Isolation**: Each agent has minimal context, no shared memory
2. **Adversarial Evaluation**: Evaluators challenge theses from different angles
3. **Blind Judgment**: Judges score quality without knowing other judges' opinions
4. **Minority Signals**: Non-linear aggregation prevents averaging out high-conviction views
5. **Auditability**: All data persisted for post-analysis

## Troubleshooting

### API Key Issues
- Ensure `.env` file exists with valid `ANTHROPIC_API_KEY`
- Check API key has sufficient credits

### Import Errors
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.8+)

### Database Issues
- Delete `data/research.db` to reset database
- Database is auto-created on first run

## Next Steps

- Add more comprehensive test coverage
- Implement database query utilities
- Add visualization of results
- Optimize LangGraph parallelization
- Add support for more document types
