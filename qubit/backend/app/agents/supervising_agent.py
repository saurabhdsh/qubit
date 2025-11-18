"""Supervising Agents per business vertical"""

from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
from ..models import BusinessVertical, ScenarioRequest
from ..intelligence.tools import Evaluator
from ..data_governance.storage import SecurityAudit


class SupervisingAgent:
    """Supervising agent for a business vertical"""
    
    def __init__(self, vertical: BusinessVertical, evaluator: Evaluator, audit: SecurityAudit):
        self.vertical = vertical
        self.evaluator = evaluator
        self.audit = audit
        self.agent_id = f"supervisor_{vertical.value}"
    
    def route(self, state: Dict[str, Any]) -> str:
        """Route to appropriate sub-agents based on state"""
        # TODO: Implement intelligent routing logic
        # For now, always go through the full pipeline
        return "insight"
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute supervising logic"""
        self.audit.log_agent_call(
            self.agent_id,
            "supervise",
            {"vertical": self.vertical.value, "scenario": state.get("scenario_text", "")}
        )
        
        self.evaluator.log("info", f"Supervising agent {self.agent_id} processing scenario")
        
        # Add vertical context to state
        state["vertical"] = self.vertical.value
        state["supervisor"] = self.agent_id
        
        return state

