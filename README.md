# QuBit - Integrated Intelligence Agentic Framework

An end-to-end Integrated Intelligence Agentic Framework based on LangChain & LangGraph, featuring multi-agent orchestration, intelligence tools, and a modern Operational Command Center (OCC) web UI.

## Project Structure

```
qubit/
├── backend/
│   ├── app/
│   │   ├── agents/          # LangGraph agentic layer
│   │   ├── intelligence/     # Tools, chains, models
│   │   ├── data_governance/ # Storage abstractions
│   │   ├── api/             # FastAPI endpoints
│   │   └── models.py        # Pydantic models
│   └── cli/                 # QuBit CLI
└── occ-ui/                  # React OCC web UI
```

## Quick Start

### Backend Setup

1. Navigate to backend directory:
```bash
cd qubit/backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Run the FastAPI server:
```bash
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### CLI Setup

From the backend directory:
```bash
# List all agents
python -m cli.main agents

# Run a scenario
python -m cli.main run --vertical payment_integrity --scenario "Detect suspicious payment activity"

# View outcomes
python -m cli.main outcomes
```

### React UI Setup

1. Navigate to UI directory:
```bash
cd qubit/occ-ui
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The UI will be available at `http://localhost:3000`

## Features

### Agentic Layer

- **Supervising Agents**: Per business vertical (Payment Integrity, Provider & Network, Clinical, Claims & Appeals, Experience & Service, Product & Sales)
- **Insight Agents**: Surface Risk Signals, Detect Anomalous Behaviour, Reference Relevance Context
- **Signal Agents**: Signal Fusion & Prioritisation, Cohorting & Simulation, Policy Checks & SLA
- **Action Agents**: Channel & Tool Selection, Content Assembly / Templates, Execution & Orchestration
- **Feedback Agents**: Log Intervention & Capture Outcome, Update Policies, Enrich Enterprise Knowledge Graph

### Intelligence Layer

- Feature Engineering & Retrieval
- Predictive & Forecasting Models (stubbed)
- Rule Engine interface
- LLM Reasoning + RAG chains
- Workflow Orchestration helpers
- Evaluation & Observability
- Anomaly / Fraud Detection (stubbed)

### Data & Governance Layer

- Ingestion & Integration jobs (stub interfaces)
- Event Mesh wrapper (Kafka/EventHub interface)
- Semantic Layer + Identity / Preference / Reference Graph
- Feature Store + Vector Store integration
- Knowledge Graph & Case Memory interface
- Security & Audit hooks

### API Layer

- FastAPI REST endpoints
- CORS enabled for React UI
- Structured request/response models

### CLI

- Rich terminal UI with tables and panels
- Commands for agents, scenarios, and outcomes
- Colorful output and spinners

### OCC Web UI

- Modern React interface
- Business vertical selection
- Multiple dashboard panels
- Scenario execution sandbox
- Action approval/override interface
- Outcomes & learning panel

## Business Verticals

- Payment Integrity
- Provider & Network
- Clinical
- Claims & Appeals
- Experience & Service
- Product & Sales

## Development Notes

- All integrations are stubbed with in-memory implementations for demo purposes
- Replace stubs with real implementations (feature stores, vector DBs, knowledge graphs, etc.)
- Add LangChain LLM configuration for production use
- Configure API keys and external service connections as needed

## License

MIT

