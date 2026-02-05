# AI Native Hedge Fund Research System

A multi-agent hedge fund research system with strict role separation, adversarial evaluation, and blind judgment to prevent narrative lock-in and sycophancy.

## Current State

- **Fully implemented** — 15 specialized agents across 5 stages
- LangGraph workflow orchestration operational
- SQLite persistence for full auditability
- Flask API server for real-time agent monitoring
- React dashboard companion app ([agent-dashboard](https://github.com/mi1kandcookies/agent-dashboard))
- Test suite included

## Architecture

- **15 Specialized Agents** organized in 5 sequential stages
- **LangGraph** workflow orchestration
- **Anthropic Claude API** for LLM inference
- **SQLite** for persistence and auditability
- **Flask + CORS** for dashboard monitoring API

### Stages

1. **Data Integrity** (sequential): Raw Extractor → Provenance Auditor → Feature Constructor
2. **Thesis Generation** (parallel): 4 independent generators with different analytical constraints
3. **Evaluation** (crosswise): 6 adversarial evaluators examining all theses
4. **Blind Judgment** (parallel): Multiple blind judges scoring analysis quality
5. **Aggregation**: Decision gate producing PROCEED / HOLD / REJECT

### Key Features

- **Role Isolation** — each agent has minimal context, preventing narrative lock-in
- **Blind Judgment** — judges evaluate quality, not conclusions
- **Minority Signals** — non-linear aggregation preserves high-conviction dissenting views
- **Prompt Randomization** — temperature variation to reduce systematic bias
- **Full Auditability** — every agent output persisted to SQLite

## How to Use

### Prerequisites

- Python 3.10+
- An Anthropic API key

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Run Analysis

```bash
# Run full pipeline on source documents
python -m src.main data/sample_input.json

# Run just the Raw Extractor
python run_raw_extractor.py data/yc_graveyard_input.json
```

### Start Monitoring API

```bash
# Start the Flask API server (port 5000)
python run_api_server.py
```

### Run Tests

```bash
python -m pytest tests/
```

## Project Structure

```
yconeshot/
├── config/             # Settings and agent prompts
├── src/
│   ├── agents/         # 15 agent implementations
│   ├── scoring/        # Judge scoring, variance, minority signals
│   ├── randomization/  # Prompt temperature hooks
│   ├── persistence/    # SQLite database + schema
│   ├── graph.py        # LangGraph workflow definition
│   ├── main.py         # CLI entry point
│   ├── api_server.py   # Flask monitoring API
│   └── status_tracker.py
├── tests/              # Unit and integration tests
├── data/               # Sample inputs and runtime data
└── requirements.txt
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/status` | Current agent status |
| POST | `/api/reset` | Reset all agents to idle |
| GET | `/api/health` | Health check |

## Roadmap

- [ ] End-to-end integration test with live API
- [ ] Add more input document formats (PDF, HTML)
- [ ] Persistent run history and comparison
- [ ] Configurable agent parameters via API
- [ ] Docker containerization
- [ ] CI/CD pipeline
- [ ] Position sizing model in aggregator

## How to Contribute

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m "Add your feature"`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

Please keep PRs focused on a single change and include a description of what and why.

## License

MIT
