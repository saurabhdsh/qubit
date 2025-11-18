"""Action Agents: Channel Selection, Content Assembly, Execution"""

from typing import Dict, Any, List
import uuid
from ..models import RecommendedAction
from ..intelligence.tools import Evaluator
from ..data_governance.storage import SecurityAudit


class ChannelToolSelectionAgent:
    """Channel & Tool Selection agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "action_channel_tool_selection"
        self.evaluator = evaluator
        self.audit = audit
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Select appropriate channels and tools"""
        self.audit.log_agent_call(self.agent_id, "select_channel_tool", state)
        
        fused_signals = state.get("fused_signals", [])
        vertical = state.get("vertical", "")
        
        # Determine channels and tools based on signal priority and vertical
        channels = []
        tools = []
        
        for signal in fused_signals[:3]:  # Top 3 signals
            risk_score = signal.get("risk_score", 0)
            if risk_score > 0.7:
                channels.append("urgent_notification")
                tools.append("alert_system")
            elif risk_score > 0.5:
                channels.append("standard_workflow")
                tools.append("workflow_engine")
            else:
                channels.append("monitoring")
                tools.append("monitoring_dashboard")
        
        state["selected_channels"] = list(set(channels))
        state["selected_tools"] = list(set(tools))
        
        self.evaluator.log("info", f"Selected channels: {state['selected_channels']}, tools: {state['selected_tools']}")
        
        return state


class ContentAssemblyTemplatesAgent:
    """Content Assembly / Templates agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "action_content_assembly"
        self.evaluator = evaluator
        self.audit = audit
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Assemble content and templates"""
        self.audit.log_agent_call(self.agent_id, "assemble_content", state)
        
        fused_signals = state.get("fused_signals", [])
        scenario_text = state.get("scenario_text", "")
        vertical = state.get("vertical", "")
        
        # Generate action templates
        actions = []
        
        for i, signal in enumerate(fused_signals[:5], 1):  # Top 5 signals
            action = RecommendedAction(
                action_id=str(uuid.uuid4()),
                action_type="investigation" if signal.get("risk_score", 0) > 0.7 else "monitoring",
                channel=state.get("selected_channels", ["standard_workflow"])[0],
                tool=state.get("selected_tools", ["workflow_engine"])[0],
                content_template=f"Action required for {vertical}: {signal.get('metadata', {}).get('signal_type', 'unknown')} signal detected",
                parameters={
                    "signal_id": signal.get("signal_id"),
                    "risk_score": signal.get("risk_score"),
                    "priority": signal.get("priority")
                },
                priority=signal.get("priority", i),
                estimated_impact="high" if signal.get("risk_score", 0) > 0.7 else "medium",
                metadata={
                    "vertical": vertical,
                    "scenario_summary": scenario_text[:100]
                }
            )
            actions.append(action)
        
        state["recommended_actions"] = [a.model_dump() if hasattr(a, 'model_dump') else a.dict() for a in actions]
        self.evaluator.log("info", f"Assembled {len(actions)} recommended actions")
        
        return state


class ExecutionOrchestrationAgent:
    """Execution & Orchestration agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "action_execution_orchestration"
        self.evaluator = evaluator
        self.audit = audit
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute and orchestrate actions"""
        self.audit.log_agent_call(self.agent_id, "execute_orchestrate", state)
        
        recommended_actions = state.get("recommended_actions", [])
        dry_run = state.get("dry_run", False)
        
        if dry_run:
            # In dry-run mode, just log what would be executed
            for action in recommended_actions:
                self.evaluator.log("info", f"[DRY RUN] Would execute: {action.get('action_type')} via {action.get('channel')}")
            state["execution_status"] = "dry_run_completed"
        else:
            # TODO: Execute actual actions
            # Stub: mark as executed
            for action in recommended_actions:
                action["execution_status"] = "pending"
                action["execution_timestamp"] = None
            state["execution_status"] = "actions_queued"
        
        self.evaluator.log("info", f"Orchestrated {len(recommended_actions)} actions (dry_run={dry_run})")
        
        return state

