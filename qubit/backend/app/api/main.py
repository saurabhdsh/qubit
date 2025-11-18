"""FastAPI main application"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import logging
import sys

from ..models import (
    ScenarioRequest, ScenarioResult, AgentInfo, OutcomeSummary, BusinessVertical
)
from ..agents.graph import QuBitAgentGraph
from .dashboard import router as dashboard_router
from .provider_analysis import router as provider_analysis_router
from .spark_analysis import router as spark_analysis_router

app = FastAPI(
    title="QuBit API",
    description="Integrated Intelligence Agentic Framework",
    version="0.1.0"
)

# Configure logging to catch errors
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Note: FastAPI already handles exceptions, but we add logging
# Global exception handler would interfere with FastAPI's error handling
# Instead, we rely on try-catch in individual endpoints

# CORS middleware for React UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:5000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:5000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the agent graph (singleton)
agent_graph = QuBitAgentGraph()

# Include dashboard router
app.include_router(dashboard_router)

# Include provider analysis router
app.include_router(provider_analysis_router)

# Include Spark analysis router
app.include_router(spark_analysis_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "QuBit API",
        "version": "0.1.0",
        "status": "operational"
    }


@app.post("/api/qubit/run-scenario", response_model=ScenarioResult)
async def run_scenario(request: ScenarioRequest) -> ScenarioResult:
    """Run a scenario through the agentic workflow"""
    try:
        result = agent_graph.run_scenario(
            vertical=request.vertical,
            scenario_text=request.scenario_text,
            dry_run=request.dry_run
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running scenario: {str(e)}")


@app.get("/api/qubit/agents", response_model=List[AgentInfo])
async def list_agents() -> List[AgentInfo]:
    """List all available agents"""
    agents = []
    
    # Supervising agents
    for vertical in BusinessVertical:
        agents.append(AgentInfo(
            agent_id=f"supervisor_{vertical.value}",
            agent_type="supervising",
            vertical=vertical.value,
            description=f"Supervising agent for {vertical.value.replace('_', ' ').title()}",
            capabilities=["routing", "orchestration", "vertical_specialization"]
        ))
    
    # Insight agents
    insight_agents = [
        ("insight_surface_risk", "Surface Risk Signals"),
        ("insight_detect_anomaly", "Detect Anomalous Behaviour"),
        ("insight_reference_relevance", "Reference Relevance Context")
    ]
    for agent_id, description in insight_agents:
        agents.append(AgentInfo(
            agent_id=agent_id,
            agent_type="insight",
            description=description,
            capabilities=["risk_detection", "anomaly_detection", "context_retrieval"]
        ))
    
    # Signal agents
    signal_agents = [
        ("signal_fusion_prioritize", "Signal Fusion & Prioritisation"),
        ("signal_cohorting_simulation", "Cohorting & Simulation"),
        ("signal_policy_checks_sla", "Policy Checks & SLA")
    ]
    for agent_id, description in signal_agents:
        agents.append(AgentInfo(
            agent_id=agent_id,
            agent_type="signal",
            description=description,
            capabilities=["signal_processing", "prioritization", "policy_enforcement"]
        ))
    
    # Action agents
    action_agents = [
        ("action_channel_tool_selection", "Channel & Tool Selection"),
        ("action_content_assembly", "Content Assembly / Templates"),
        ("action_execution_orchestration", "Execution & Orchestration")
    ]
    for agent_id, description in action_agents:
        agents.append(AgentInfo(
            agent_id=agent_id,
            agent_type="action",
            description=description,
            capabilities=["channel_selection", "content_generation", "execution"]
        ))
    
    # Feedback agents
    feedback_agents = [
        ("feedback_log_intervention", "Log Intervention & Capture Outcome"),
        ("feedback_update_policies", "Update Policies"),
        ("feedback_enrich_kg", "Enrich Enterprise Knowledge Graph")
    ]
    for agent_id, description in feedback_agents:
        agents.append(AgentInfo(
            agent_id=agent_id,
            agent_type="feedback",
            description=description,
            capabilities=["logging", "policy_updates", "knowledge_enrichment"]
        ))
    
    return agents


@app.get("/api/qubit/outcomes", response_model=List[OutcomeSummary])
async def get_outcomes(limit: int = 50) -> List[OutcomeSummary]:
    """Fetch recent intervention outcomes"""
    try:
        interventions = agent_graph.get_interventions(limit=limit)
        outcomes = [
            OutcomeSummary(
                intervention_id=interv.get("intervention_id", ""),
                vertical=interv.get("vertical", "unknown"),
                timestamp=interv.get("timestamp"),
                outcome=interv.get("outcome", "unknown"),
                success=interv.get("success", False)
            )
            for interv in interventions
        ]
        return outcomes
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching outcomes: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

