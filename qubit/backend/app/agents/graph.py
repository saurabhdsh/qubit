"""LangGraph orchestration for multi-agent workflow"""

from typing import Dict, Any, TypedDict
from langgraph.graph import StateGraph, END
import uuid
from datetime import datetime

from ..models import BusinessVertical, ScenarioResult, RiskSignal, FusedSignal, RecommendedAction
from .supervising_agent import SupervisingAgent
from .insight_agents import SurfaceRiskSignalsAgent, DetectAnomalousBehaviourAgent, ReferenceRelevanceContextAgent
from .signal_agents import SignalFusionPrioritizationAgent, CohortingSimulationAgent, PolicyChecksSLAAgent
from .action_agents import ChannelToolSelectionAgent, ContentAssemblyTemplatesAgent, ExecutionOrchestrationAgent
from .feedback_agents import LogInterventionCaptureOutcomeAgent, UpdatePoliciesAgent, EnrichEnterpriseKnowledgeGraphAgent
from .rule_based_agents import RuleBasedInsightAgent, RuleBasedSignalAgent, RuleBasedActionAgent
from ..intelligence.tools import Evaluator
from ..data_governance.storage import SecurityAudit, InMemoryKnowledgeGraph, InMemoryCaseMemory


class AgentState(TypedDict):
    """State passed through the agent graph"""
    scenario_id: str
    scenario_text: str
    vertical: str
    dry_run: bool
    risk_signals: list
    fused_signals: list
    recommended_actions: list
    reference_context: dict
    selected_channels: list
    selected_tools: list
    policy_checks: list
    cohort_id: str
    intervention: dict
    policy_updates: dict
    execution_status: str
    execution_trace: list  # Track agent execution
    metadata: dict


class QuBitAgentGraph:
    """Main LangGraph orchestration for QuBit agents"""
    
    def __init__(self):
        # Initialize shared services
        self.evaluator = Evaluator()
        self.audit = SecurityAudit()
        self.knowledge_graph = InMemoryKnowledgeGraph()
        self.case_memory = InMemoryCaseMemory()
        
        # Initialize supervising agents for each vertical
        self.supervisors = {
            vertical: SupervisingAgent(vertical, self.evaluator, self.audit)
            for vertical in BusinessVertical
        }
        
        # Initialize insight agents
        self.surface_risk_agent = SurfaceRiskSignalsAgent(self.evaluator, self.audit)
        self.detect_anomaly_agent = DetectAnomalousBehaviourAgent(self.evaluator, self.audit)
        self.reference_relevance_agent = ReferenceRelevanceContextAgent(
            self.evaluator, self.audit, self.case_memory
        )
        
        # Initialize rule-based agents (YAML rules)
        self.rule_based_insight_agent = RuleBasedInsightAgent(self.evaluator, self.audit)
        self.rule_based_signal_agent = RuleBasedSignalAgent(self.evaluator, self.audit)
        self.rule_based_action_agent = RuleBasedActionAgent(self.evaluator, self.audit)
        
        # Initialize signal agents
        self.fusion_prioritize_agent = SignalFusionPrioritizationAgent(self.evaluator, self.audit)
        self.cohorting_agent = CohortingSimulationAgent(self.evaluator, self.audit)
        self.policy_checks_agent = PolicyChecksSLAAgent(self.evaluator, self.audit)
        
        # Initialize action agents
        self.channel_tool_agent = ChannelToolSelectionAgent(self.evaluator, self.audit)
        self.content_assembly_agent = ContentAssemblyTemplatesAgent(self.evaluator, self.audit)
        self.execution_agent = ExecutionOrchestrationAgent(self.evaluator, self.audit)
        
        # Initialize feedback agents
        self.log_intervention_agent = LogInterventionCaptureOutcomeAgent(self.evaluator, self.audit)
        self.update_policies_agent = UpdatePoliciesAgent(self.evaluator, self.audit)
        self.enrich_kg_agent = EnrichEnterpriseKnowledgeGraphAgent(
            self.evaluator, self.audit, self.knowledge_graph, self.case_memory
        )
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("supervise", self._supervise_node)
        
        # Rule-based pipeline (YAML rules)
        workflow.add_node("rule_insight", self._rule_insight_node)
        workflow.add_node("rule_signal", self._rule_signal_node)
        workflow.add_node("rule_action", self._rule_action_node)
        
        # Original agents (still available)
        workflow.add_node("insight_surface_risk", self._insight_surface_risk_node)
        workflow.add_node("insight_detect_anomaly", self._insight_detect_anomaly_node)
        workflow.add_node("insight_reference", self._insight_reference_node)
        workflow.add_node("signal_fusion", self._signal_fusion_node)
        workflow.add_node("signal_cohorting", self._signal_cohorting_node)
        workflow.add_node("signal_policy", self._signal_policy_node)
        workflow.add_node("action_channel_tool", self._action_channel_tool_node)
        workflow.add_node("action_content", self._action_content_node)
        workflow.add_node("action_execution", self._action_execution_node)
        workflow.add_node("feedback_log", self._feedback_log_node)
        workflow.add_node("feedback_policies", self._feedback_policies_node)
        workflow.add_node("feedback_kg", self._feedback_kg_node)
        
        # Define edges - Use rule-based pipeline (YAML rules)
        workflow.set_entry_point("supervise")
        workflow.add_edge("supervise", "rule_insight")  # Start with rule-based insights
        workflow.add_edge("rule_insight", "rule_signal")  # Then signals
        workflow.add_edge("rule_signal", "rule_action")  # Then actions
        workflow.add_edge("rule_action", "feedback_log")  # Then feedback
        workflow.add_edge("feedback_log", "feedback_policies")
        workflow.add_edge("feedback_policies", "feedback_kg")
        workflow.add_edge("feedback_kg", END)
        
        # Original pipeline still available but not used by default
        # Can be enabled by changing edges above
        
        return workflow.compile()
    
    # Rule-based node wrappers
    def _rule_insight_node(self, state: AgentState) -> AgentState:
        """Rule-based insight node"""
        result = self.rule_based_insight_agent.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "rule_insight",
            "agent_id": "rule_based_insight",
            "agent_type": "insight",
            "step": len(state.get("execution_trace", [])) + 1,
            "signals_extracted": len(result.get("risk_signals", [])) - len(state.get("risk_signals", [])),
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _rule_signal_node(self, state: AgentState) -> AgentState:
        """Rule-based signal node"""
        result = self.rule_based_signal_agent.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "rule_signal",
            "agent_id": "rule_based_signal",
            "agent_type": "signal",
            "step": len(state.get("execution_trace", [])) + 1,
            "signals_extracted": 0,
            "fused_signals": len(result.get("fused_signals", [])) - len(state.get("fused_signals", [])),
            "actions_generated": 0
        }]
        return result
    
    def _rule_action_node(self, state: AgentState) -> AgentState:
        """Rule-based action node"""
        result = self.rule_based_action_agent.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "rule_action",
            "agent_id": "rule_based_action",
            "agent_type": "action",
            "step": len(state.get("execution_trace", [])) + 1,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": len(result.get("recommended_actions", [])) - len(state.get("recommended_actions", []))
        }]
        return result
    
    # Node wrappers with execution tracking
    def _supervise_node(self, state: AgentState) -> AgentState:
        vertical = BusinessVertical(state["vertical"])
        supervisor = self.supervisors[vertical]
        result = supervisor.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "supervise",
            "agent_id": f"supervisor_{vertical.value}",
            "agent_type": "supervising",
            "step": 1,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _insight_surface_risk_node(self, state: AgentState) -> AgentState:
        signals_before = len(state.get("risk_signals", []))
        result = self.surface_risk_agent.execute(state)
        signals_after = len(result.get("risk_signals", []))
        signals_extracted = signals_after - signals_before
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "insight_surface_risk",
            "agent_id": "insight_surface_risk",
            "agent_type": "insight",
            "step": 2,
            "signals_extracted": signals_extracted,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _insight_detect_anomaly_node(self, state: AgentState) -> AgentState:
        signals_before = len(state.get("risk_signals", []))
        result = self.detect_anomaly_agent.execute(state)
        signals_after = len(result.get("risk_signals", []))
        signals_extracted = signals_after - signals_before
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "insight_detect_anomaly",
            "agent_id": "insight_detect_anomaly",
            "agent_type": "insight",
            "step": 3,
            "signals_extracted": signals_extracted,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _insight_reference_node(self, state: AgentState) -> AgentState:
        signals_before = len(state.get("risk_signals", []))
        result = self.reference_relevance_agent.execute(state)
        signals_after = len(result.get("risk_signals", []))
        signals_extracted = signals_after - signals_before
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "insight_reference",
            "agent_id": "insight_reference_relevance",
            "agent_type": "insight",
            "step": 4,
            "signals_extracted": signals_extracted,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _signal_fusion_node(self, state: AgentState) -> AgentState:
        fused_before = len(state.get("fused_signals", []))
        result = self.fusion_prioritize_agent.execute(state)
        fused_after = len(result.get("fused_signals", []))
        fused_created = fused_after - fused_before
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "signal_fusion",
            "agent_id": "signal_fusion_prioritize",
            "agent_type": "signal",
            "step": 5,
            "signals_extracted": 0,
            "fused_signals": fused_created,
            "actions_generated": 0
        }]
        return result
    
    def _signal_cohorting_node(self, state: AgentState) -> AgentState:
        result = self.cohorting_agent.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "signal_cohorting",
            "agent_id": "signal_cohorting_simulation",
            "agent_type": "signal",
            "step": 6,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _signal_policy_node(self, state: AgentState) -> AgentState:
        result = self.policy_checks_agent.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "signal_policy",
            "agent_id": "signal_policy_checks_sla",
            "agent_type": "signal",
            "step": 7,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _action_channel_tool_node(self, state: AgentState) -> AgentState:
        actions_before = len(state.get("recommended_actions", []))
        result = self.channel_tool_agent.execute(state)
        actions_after = len(result.get("recommended_actions", []))
        actions_generated = actions_after - actions_before
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "action_channel_tool",
            "agent_id": "action_channel_tool_selection",
            "agent_type": "action",
            "step": 8,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": actions_generated
        }]
        return result
    
    def _action_content_node(self, state: AgentState) -> AgentState:
        actions_before = len(state.get("recommended_actions", []))
        result = self.content_assembly_agent.execute(state)
        actions_after = len(result.get("recommended_actions", []))
        actions_generated = actions_after - actions_before
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "action_content",
            "agent_id": "action_content_assembly",
            "agent_type": "action",
            "step": 9,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": actions_generated
        }]
        return result
    
    def _action_execution_node(self, state: AgentState) -> AgentState:
        result = self.execution_agent.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "action_execution",
            "agent_id": "action_execution_orchestration",
            "agent_type": "action",
            "step": 10,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _feedback_log_node(self, state: AgentState) -> AgentState:
        result = self.log_intervention_agent.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "feedback_log",
            "agent_id": "feedback_log_intervention",
            "agent_type": "feedback",
            "step": 11,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _feedback_policies_node(self, state: AgentState) -> AgentState:
        result = self.update_policies_agent.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "feedback_policies",
            "agent_id": "feedback_update_policies",
            "agent_type": "feedback",
            "step": 12,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def _feedback_kg_node(self, state: AgentState) -> AgentState:
        result = self.enrich_kg_agent.execute(state)
        result["execution_trace"] = state.get("execution_trace", []) + [{
            "agent": "feedback_kg",
            "agent_id": "feedback_enrich_kg",
            "agent_type": "feedback",
            "step": 13,
            "signals_extracted": 0,
            "fused_signals": 0,
            "actions_generated": 0
        }]
        return result
    
    def run_scenario(self, vertical: BusinessVertical, scenario_text: str, dry_run: bool = False) -> ScenarioResult:
        """Run a scenario through the agent graph"""
        scenario_id = str(uuid.uuid4())
        
        # Initialize state
        initial_state: AgentState = {
            "scenario_id": scenario_id,
            "scenario_text": scenario_text,
            "vertical": vertical.value,
            "dry_run": dry_run,
            "risk_signals": [],
            "fused_signals": [],
            "recommended_actions": [],
            "reference_context": {},
            "selected_channels": [],
            "selected_tools": [],
            "policy_checks": [],
            "cohort_id": "",
            "intervention": {},
            "policy_updates": {},
            "execution_status": "",
            "execution_trace": [],
            "metadata": {}
        }
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        # Build result
        result = ScenarioResult(
            scenario_id=scenario_id,
            vertical=vertical.value,
            timestamp=datetime.now(),
            risk_signals=[
                RiskSignal(**s) if isinstance(s, dict) else s
                for s in final_state.get("risk_signals", [])
            ],
            fused_signals=[
                FusedSignal(**s) if isinstance(s, dict) else s
                for s in final_state.get("fused_signals", [])
            ],
            recommended_actions=[
                RecommendedAction(**a) if isinstance(a, dict) else a
                for a in final_state.get("recommended_actions", [])
            ],
            explanation=f"Processed scenario in {vertical.value} vertical. "
                       f"Detected {len(final_state.get('risk_signals', []))} risk signals, "
                       f"fused into {len(final_state.get('fused_signals', []))} signals, "
                       f"and recommended {len(final_state.get('recommended_actions', []))} actions.",
            dry_run=dry_run,
            metadata={
                **final_state.get("metadata", {}),
                "execution_trace": final_state.get("execution_trace", [])
            }
        )
        
        return result
    
    def get_interventions(self, limit: int = 100) -> list:
        """Get recent interventions"""
        return self.log_intervention_agent.get_recent_interventions(limit)

