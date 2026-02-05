# Quick Start Guide

## Installation (5 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure API key
cp .env.example .env
# Edit .env and replace "your_api_key_here" with your actual Anthropic API key

# 3. Verify setup
python verify_setup.py
```

## Run Your First Analysis (2 minutes)

```bash
# Run with sample data
python -m src.main data/sample_input.json
```

Expected output:
```
Starting research workflow with 2 source documents...
Building research graph...
Running research workflow (run_id: abc123...)
Saving results to database...

================================================================================
FINAL DECISION
================================================================================
Decision: PROCEED
Rationale: Mean score 7.5 with medium conviction.

Conditions: {
  "position_size": "MEDIUM",
  "mean_score": 7.5,
  "disagreement_variance": 1.8,
  "monitor_metrics": [
    "Forensic red flags",
    "Macro stress indicators",
    "Disconfirming signals from theses"
  ]
}

...
```

## Prepare Your Own Data

Create a JSON file with your financial documents:

```json
[
  {
    "name": "AAPL 10-K FY2023",
    "type": "SEC_FILING",
    "content": "PASTE FULL 10-K TEXT HERE",
    "timestamp": "2023-11-02"
  },
  {
    "name": "AAPL Q4 2023 Earnings Call",
    "type": "EARNINGS_TRANSCRIPT",
    "content": "PASTE TRANSCRIPT HERE",
    "timestamp": "2023-11-02"
  }
]
```

Then run:
```bash
python -m src.main your_data.json
```

## Common Commands

### Run Analysis
```bash
python -m src.main <input_file.json>
```

### Verify Setup
```bash
python verify_setup.py
```

### Run Tests
```bash
python -m pytest tests/ -v
```

### Start Monitoring API (Optional)
```bash
python -m src.api_server
# API available at http://localhost:5000
```

### Query Results Database
```bash
# View recent decisions
sqlite3 data/research.db "SELECT run_id, decision, rationale FROM decisions ORDER BY id DESC LIMIT 5;"

# View all theses from a run
sqlite3 data/research.db "SELECT generator_type, confidence, thesis_text FROM theses WHERE run_id='<run_id>';"

# View judge scores
sqlite3 data/research.db "SELECT analysis_id, overall_score FROM judge_scores WHERE run_id='<run_id>';"
```

## Understanding the Output

### Decision Types

**PROCEED** ✅
- Mean score ≥ 5.0
- Acceptable disagreement
- Includes position sizing (FULL/MEDIUM/SMALL)
- Provides monitoring metrics

**HOLD** ⏸️
- High disagreement among judges (variance > 4.0), OR
- Unresolved blocking unknowns
- Provides next steps to resolve issues

**REJECT** ❌
- Mean score < 5.0, OR
- High severity data integrity issues
- Do not invest

### Position Sizing (for PROCEED decisions)

- **FULL**: Mean ≥ 8.0, Variance < 1.0 (high confidence, low disagreement)
- **MEDIUM**: Mean ≥ 7.0, Variance < 2.0 (good confidence, moderate agreement)
- **SMALL**: Otherwise (proceed with caution)

### Disagreement Metrics

- **Variance < 1.0**: Strong consensus
- **Variance 1.0-2.0**: Moderate agreement
- **Variance 2.0-4.0**: Significant disagreement
- **Variance > 4.0**: High disagreement → HOLD decision

### Minority Signals

Alerts when a small fraction (≤25%) of judges give high scores (≥8) while the majority gives lower scores.

Example:
```json
{
  "type": "high_conviction_minority",
  "minority_count": 2,
  "minority_fraction": 0.16,
  "minority_mean": 8.5,
  "majority_median": 6.0,
  "signal_strength": 2.5
}
```

This indicates potential alpha that might be missed by simple averaging.

## Workflow Visualization

```
Your Input Documents
        ↓
┌───────────────────┐
│ Stage 1: Data     │  Sequential: Quality control
│ Integrity         │  3 agents
└───────┬───────────┘
        ↓
┌───────────────────┐
│ Stage 2: Thesis   │  Parallel: Independent perspectives
│ Generation        │  4 agents with different constraints
└───────┬───────────┘
        ↓
┌───────────────────┐
│ Stage 3:          │  Crosswise: Each evaluator sees ALL theses
│ Evaluation        │  6 agents with adversarial roles
└───────┬───────────┘
        ↓
┌───────────────────┐
│ Stage 4: Blind    │  Parallel: Quality scoring
│ Judgment          │  Multiple blind judges
└───────┬───────────┘
        ↓
┌───────────────────┐
│ Stage 5:          │  Final: Decision gate
│ Aggregation       │  PROCEED / HOLD / REJECT
└───────────────────┘
        ↓
    Decision Packet
```

## Monitoring (Optional)

Start the API server in a separate terminal:

```bash
python -m src.api_server
```

Access endpoints:
- **Status**: `http://localhost:5000/api/status`
- **Health**: `http://localhost:5000/api/health`
- **Reset**: `http://localhost:5000/api/reset` (POST)

Use curl:
```bash
# Get current status
curl http://localhost:5000/api/status

# Reset all agents
curl -X POST http://localhost:5000/api/reset
```

## Troubleshooting

### "No module named 'anthropic'"
```bash
pip install -r requirements.txt
```

### "ANTHROPIC_API_KEY not found"
```bash
# Create .env file
cp .env.example .env
# Edit .env and add your API key
```

### "Parse error" in outputs
- The system uses JSON parsing for structured outputs
- If LLM doesn't return valid JSON, fallback logic is used
- Check `data/research.db` for raw outputs

### Slow execution
- Expected: 15+ agents × API calls = several minutes
- Optimize by using Haiku for less critical agents
- Consider batching multiple analyses

## Example Analyses

### Tech Company Analysis
```json
[
  {
    "name": "MSFT 10-K FY2024",
    "type": "SEC_FILING",
    "content": "...",
    "timestamp": "2024-07-30"
  },
  {
    "name": "MSFT Q4 2024 Earnings",
    "type": "EARNINGS_TRANSCRIPT",
    "content": "...",
    "timestamp": "2024-07-30"
  }
]
```

### Credit Analysis
```json
[
  {
    "name": "XYZ Corp Bond Prospectus",
    "type": "SEC_FILING",
    "content": "...",
    "timestamp": "2024-06-15"
  },
  {
    "name": "XYZ Corp Q2 2024 Financials",
    "type": "FINANCIAL_STATEMENT",
    "content": "...",
    "timestamp": "2024-06-30"
  }
]
```

### Macro Scenario Analysis
```json
[
  {
    "name": "Company Financials",
    "type": "FINANCIAL_STATEMENT",
    "content": "...",
    "timestamp": "2024-06-30"
  },
  {
    "name": "Macro Economic Data",
    "type": "MACRO_DATA",
    "content": "Interest rates: 5.5%, Inflation: 3.2%, GDP Growth: 2.1%...",
    "timestamp": "2024-06-30"
  }
]
```

## Tips for Best Results

1. **Provide complete financial statements**
   - Balance sheet, income statement, cash flow statement
   - Footnotes are critical for Forensic Accountant

2. **Include timestamps**
   - Enables Provenance Auditor to check data freshness
   - Helps identify time misalignment

3. **Separate management commentary**
   - This allows "No Mgmt Commentary" generator to test robustness
   - Helps detect narrative vs. fundamentals divergence

4. **Add macro context when relevant**
   - Enables Macro Shock generator to stress test
   - Provides Macro Stressor with exposure mapping

5. **Review minority signals carefully**
   - High-conviction minority views often contain alpha
   - Investigate what the minority judges saw

## Next Steps

After your first analysis:

1. **Review the decision packet**
   - Understand the rationale
   - Check disagreement metrics
   - Look for minority signals

2. **Query the database**
   - Read full thesis texts
   - Review evaluator findings
   - Examine judge justifications

3. **Iterate on input data**
   - Add more documents for comprehensive analysis
   - Include historical filings for trend analysis
   - Add competitor data for relative analysis

4. **Customize for your use case**
   - Adjust decision thresholds in `aggregator.py`
   - Modify position sizing logic
   - Add custom evaluators

## Support

- Check **SETUP.md** for detailed installation instructions
- Review **IMPLEMENTATION_COMPLETE.md** for technical details
- See **PROJECT_SUMMARY.md** for comprehensive overview
- Run `python verify_setup.py` to diagnose issues

---

**Ready to analyze?**

```bash
python -m src.main data/sample_input.json
```
