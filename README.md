# AI Native Hedge Fund Research System

A multi-agent hedge fund research system with strict role separation, adversarial evaluation, and blind judgment to prevent narrative lock-in and sycophancy.

## Architecture

- **15 Specialized Agents** organized in 5 stages
- **LangGraph** workflow orchestration
- **Anthropic Claude API** for LLM inference
- **SQLite** for persistence and auditability

## Stages

1. **Data Integrity**: Raw Extractor → Provenance Auditor → Feature Constructor
2. **Thesis Generation**: 4 independent thesis generators with different constraints
3. **Evaluation**: 6 adversarial evaluators examining all theses
4. **Blind Judgment**: Multiple blind judges scoring analysis quality
5. **Aggregation**: Decision gate (PROCEED/HOLD/REJECT)

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## Usage

```bash
python -m src.main <source_documents.json>
```

## Project Structure

```
yconeshot/
├── config/          # Configuration and agent prompts
├── src/             # Core implementation
│   ├── agents/      # 15 agent implementations
│   ├── scoring/     # Judge scoring and aggregation
│   ├── randomization/  # Prompt randomization
│   ├── persistence/    # SQLite database
│   └── utils/          # Utilities
├── tests/           # Unit and integration tests
└── data/            # SQLite database (runtime)
```

## Key Features

- **Role Isolation**: Each agent has minimal context
- **Blind Judgment**: Judges evaluate quality, not conclusions
- **Minority Signals**: Non-linear aggregation preserves high-conviction views
- **Auditability**: All data persisted to SQLite
