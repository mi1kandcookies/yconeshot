# Hedge Fund Agent Dashboard

Real-time monitoring dashboard for the AI Native Hedge Fund Research System.

## Overview

This dashboard displays the live status of all 15 agents in the hedge fund research workflow:
- Stage 1: Data Integrity (3 agents)
- Stage 2: Thesis Generation (4 agents)
- Stage 3: Evaluation (6 agents)
- Stage 4: Blind Judgment (judges)
- Stage 5: Aggregation (1 agent)

## Setup

### 1. Install Python Dependencies

```bash
cd yconeshot
pip install -r requirements.txt
```

### 2. Install Dashboard Dependencies

```bash
cd agent-dashboard
npm install
```

## Running the System

### Step 1: Start the API Server

The API server exposes real-time agent status from the hedge fund system:

```bash
cd yconeshot
python run_api_server.py
```

The server will start on `http://localhost:5000`

### Step 2: Start the Dashboard

In a **separate terminal**:

```bash
cd agent-dashboard
npm run dev
```

The dashboard will be available at `http://localhost:5173`

### Step 3: Run the Hedge Fund Workflow (Optional)

To see agents update in real-time, run a research workflow in a **third terminal**:

```bash
cd yconeshot
python -m src.main <your_source_documents.json>
```

As agents execute, you'll see their status change in the dashboard:
- **Idle** (gray) - Agent not started
- **Running** (green) - Agent currently executing
- **Completed** (blue) - Agent finished successfully
- **Error** (red) - Agent encountered an error

## Agent Status Colors

- 🟢 **Running** - Agent is actively processing
- 🔵 **Completed** - Agent finished its task
- ⚫ **Idle** - Agent waiting or not started
- 🔴 **Error** - Agent encountered an issue

## API Endpoints

- `GET /api/status` - Get current status of all agents
- `POST /api/reset` - Reset all agents to idle
- `GET /api/health` - Health check

## Architecture

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│  React Dashboard│◄────────│  Flask API       │◄────────│  LangGraph      │
│  (localhost:5173)│         │  (localhost:5000)│         │  Workflow       │
└─────────────────┘         └──────────────────┘         └─────────────────┘
                                     │
                                     ▼
                            ┌──────────────────┐
                            │ Status Tracker   │
                            │ (In-Memory +     │
                            │  JSON File)      │
                            └──────────────────┘
```

## Troubleshooting

### Dashboard shows "Disconnected"
- Make sure the API server is running on port 5000
- Check that Flask and flask-cors are installed: `pip install flask flask-cors`
- Verify the API is accessible: `curl http://localhost:5000/api/status`

### Agents not updating
- Ensure you're running a hedge fund workflow in a separate terminal
- Check that the status tracker is being imported correctly in `graph.py`
- Look for errors in the API server terminal

### Port conflicts
- If port 5000 is in use, modify `run_api_server.py` to use a different port
- Update the `API_URL` in `agent-dashboard/src/components/AgentDashboard.jsx` accordingly

## Development

The dashboard auto-refreshes agent status every second. To change the polling interval, modify `POLL_INTERVAL` in `AgentDashboard.jsx`.

To add new agents:
1. Add them to `status_tracker.py` in the `agents` dictionary
2. Wrap the agent node in `graph.py` with `with_status_tracking()`
3. The dashboard will automatically display the new agent
