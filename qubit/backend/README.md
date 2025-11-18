# QuBit Backend

Integrated Intelligence Agentic Framework backend built with FastAPI, LangChain, and LangGraph.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables (optional):
```bash
export QUBIT_API_URL=http://localhost:8000
```

3. Run the FastAPI server:
```bash
python -m app.main
# or
uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `GET /` - Root endpoint
- `POST /api/qubit/run-scenario` - Run a scenario through the agentic workflow
- `GET /api/qubit/agents` - List all available agents
- `GET /api/qubit/outcomes` - Fetch recent intervention outcomes

## CLI

Run the QuBit CLI:
```bash
python -m cli.main agents
python -m cli.main run --vertical payment_integrity --scenario "Detect fraud in payment processing"
python -m cli.main outcomes
```

### Scaffolding System 🚀

Generate agents, RAG implementations, integrations, and UI components rapidly:

```bash
# Generate an agent
python -m cli.main scaffold agent fraud_detection --type insight

# Generate RAG implementation
python -m cli.main scaffold rag document_qa --vector-store chroma --llm openai

# Generate hyperscaler integration
python -m cli.main scaffold hyperscaler aws s3_storage

# Generate UI page
python -m cli.main scaffold ui analytics_dashboard --type page

# List all generated components
python -m cli.main scaffold list
```

**📖 See [SCAFFOLDING_README.md](./SCAFFOLDING_README.md) for complete documentation.**

## Architecture

- **Agentic Layer**: Multi-agent orchestration using LangGraph
- **Intelligence Layer**: Tools, chains, and models
- **Data & Governance Layer**: Storage abstractions and security
- **API Layer**: FastAPI REST endpoints

