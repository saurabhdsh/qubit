"""Feedback Agents: Log Intervention, Update Policies, Enrich Knowledge Graph"""

from typing import Dict, Any
from datetime import datetime
import uuid
from ..models import Intervention
from ..intelligence.tools import Evaluator
from ..data_governance.storage import SecurityAudit, InMemoryKnowledgeGraph, InMemoryCaseMemory


class LogInterventionCaptureOutcomeAgent:
    """Log Intervention & Capture Outcome agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "feedback_log_intervention"
        self.evaluator = evaluator
        self.audit = audit
        self.interventions: list = []  # In-memory storage
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Log intervention and capture outcome"""
        self.audit.log_agent_call(self.agent_id, "log_intervention", state)
        
        scenario_id = state.get("scenario_id", str(uuid.uuid4()))
        vertical = state.get("vertical", "unknown")
        recommended_actions = state.get("recommended_actions", [])
        dry_run = state.get("dry_run", False)
        
        # Create intervention record
        # recommended_actions are already dictionaries from action_agents
        actions_taken = []
        for a in recommended_actions:
            if isinstance(a, dict):
                actions_taken.append(a)
            else:
                # If it's a Pydantic model, convert to dict
                actions_taken.append(a.model_dump() if hasattr(a, 'model_dump') else a.dict() if hasattr(a, 'dict') else a)
        
        intervention = Intervention(
            intervention_id=str(uuid.uuid4()),
            scenario_id=scenario_id,
            vertical=vertical,
            timestamp=datetime.now(),
            actions_taken=actions_taken,
            outcome="completed" if not dry_run else "dry_run",
            success=True,  # TODO: Determine from actual execution results
            learning_notes=f"Processed scenario in {vertical} vertical with {len(recommended_actions)} actions",
            metadata={
                "risk_signals_count": len(state.get("risk_signals", [])),
                "fused_signals_count": len(state.get("fused_signals", [])),
                "dry_run": dry_run
            }
        )
        
        self.interventions.append(intervention)
        # Use model_dump() for Pydantic v2, fallback to dict() for v1
        state["intervention"] = intervention.model_dump() if hasattr(intervention, 'model_dump') else intervention.dict()
        
        self.evaluator.log("info", f"Logged intervention {intervention.intervention_id}")
        
        return state
    
    def get_recent_interventions(self, limit: int = 100) -> list:
        """Get recent interventions (for API)"""
        return [i.model_dump() if hasattr(i, 'model_dump') else i.dict() for i in self.interventions[-limit:]]


class UpdatePoliciesAgent:
    """Update Policies agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "feedback_update_policies"
        self.evaluator = evaluator
        self.audit = audit
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Update policies based on outcomes"""
        self.audit.log_agent_call(self.agent_id, "update_policies", state)
        
        intervention = state.get("intervention", {})
        policy_checks = state.get("policy_checks", [])
        
        # TODO: Implement policy update logic
        # Stub: log policy update opportunity
        if policy_checks:
            self.evaluator.log("info", f"Policy update opportunity identified for {len(policy_checks)} rules")
        
        state["policy_updates"] = {
            "rules_reviewed": len(policy_checks),
            "update_recommended": len(policy_checks) > 0
        }
        
        return state


class EnrichEnterpriseKnowledgeGraphAgent:
    """Enrich Enterprise Knowledge Graph agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit, knowledge_graph: InMemoryKnowledgeGraph, case_memory: InMemoryCaseMemory):
        self.agent_id = "feedback_enrich_kg"
        self.evaluator = evaluator
        self.audit = audit
        self.knowledge_graph = knowledge_graph
        self.case_memory = case_memory
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich knowledge graph with new information"""
        self.audit.log_agent_call(self.agent_id, "enrich_kg", state)
        
        scenario_id = state.get("scenario_id", str(uuid.uuid4()))
        vertical = state.get("vertical", "unknown")
        intervention = state.get("intervention", {})
        
        # Add scenario as entity
        self.knowledge_graph.add_entity(
            entity_id=f"scenario_{scenario_id}",
            entity_type="scenario",
            properties={
                "vertical": vertical,
                "timestamp": datetime.now().isoformat(),
                "risk_signals_count": len(state.get("risk_signals", [])),
                "actions_count": len(state.get("recommended_actions", []))
            }
        )
        
        # Add intervention as entity
        if intervention:
            intervention_id = intervention.get("intervention_id", str(uuid.uuid4()))
            self.knowledge_graph.add_entity(
                entity_id=f"intervention_{intervention_id}",
                entity_type="intervention",
                properties=intervention
            )
            
            # Link scenario to intervention
            self.knowledge_graph.add_relationship(
                source_id=f"scenario_{scenario_id}",
                target_id=f"intervention_{intervention_id}",
                relationship_type="resulted_in"
            )
        
        # Store case in case memory
        self.case_memory.store_case(
            case_id=scenario_id,
            case_data={
                "scenario": state.get("scenario_text", ""),
                "vertical": vertical,
                "outcome": intervention.get("outcome", "unknown"),
                "timestamp": datetime.now().isoformat()
            }
        )
        
        self.evaluator.log("info", f"Enriched knowledge graph with scenario {scenario_id}")
        
        return state

