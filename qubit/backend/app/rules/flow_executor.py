"""Flow Executor - Execute Insight → Signal → Lead → Action pipeline"""

from typing import Dict, Any, List, Optional
from .rule_loader import RuleLoader
from .rule_engine import RuleEngine
import uuid
from datetime import datetime


class FlowExecutor:
    """Execute the rule-based flow pipeline"""
    
    def __init__(self, rule_file: Optional[str] = None):
        """Initialize flow executor"""
        self.rule_loader = RuleLoader(rule_file)
        self.rule_loader.load()
        self.rule_engine = RuleEngine(self.rule_loader)
        
        # Cache agent definitions
        self.insight_agents = {agent["id"]: agent for agent in self.rule_loader.get_insight_agents()}
        self.signal_agents = {agent["id"]: agent for agent in self.rule_loader.get_signal_agents()}
        self.lead_agents = {agent["id"]: agent for agent in self.rule_loader.get_lead_agents()}
        self.action_agents = {agent["id"]: agent for agent in self.rule_loader.get_action_agents()}
    
    def execute_flow(
        self,
        context: Dict[str, Any],
        flow_id: str = "default_flow",
        phases: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Execute a flow with given context
        
        Args:
            context: Evaluation context
            flow_id: Flow ID to execute
            phases: Optional list of phases to execute (e.g., ['insights', 'signals'])
                    If None, executes all phases
        """
        # Get flow definition
        flows = self.rule_loader.get_flows()
        flow = None
        for f in flows:
            if f.get("id") == flow_id:
                flow = f
                break
        
        if not flow:
            raise ValueError(f"Flow '{flow_id}' not found")
        
        # Set context (merge with existing if any)
        existing_context = self.rule_engine.context.copy() if self.rule_engine.context else {}
        existing_context.update(context)
        self.rule_engine.set_context(existing_context)
        
        # Execute sequence
        sequence = flow.get("sequence", [])
        results = {
            "flow_id": flow_id,
            "timestamp": datetime.now().isoformat(),
            "insights": [],
            "signals": [],
            "leads": [],
            "actions": []
        }
        
        # Determine which phases to execute
        if phases is None:
            phases = ["insights", "signals", "leads", "actions"]
        
        # Step 1: Execute Insights
        insight_agent_ids = []
        if "insights" in phases:
            for step in sequence:
                if "insights" in step:
                    insight_agent_ids = step["insights"]
                    break
        
        if "insights" in phases:
            for agent_id in insight_agent_ids:
                if agent_id in self.insight_agents:
                    triggered = self.rule_engine.evaluate_insight_triggers(self.insight_agents[agent_id])
                    for trigger in triggered:
                        results["insights"].append({
                            "insight_id": str(uuid.uuid4()),
                            "agent_id": agent_id,
                            "agent_name": trigger["agent_name"],
                            "trigger_id": trigger["trigger_id"],
                            "severity": trigger["severity"],
                            "description": trigger["output"],
                            "timestamp": datetime.now().isoformat()
                        })
        
        # Update context with insights
        if results["insights"]:
            self.rule_engine.update_context({
                "insights": results["insights"],
                "insight_count": len(results["insights"])
            })
        
        # Step 2: Execute Signals
        signal_agent_ids = []
        if "signals" in phases:
            for step in sequence:
                if "signals" in step:
                    signal_agent_ids = step["signals"]
                    break
        
        if "signals" in phases:
            for agent_id in signal_agent_ids:
                if agent_id in self.signal_agents:
                    triggered = self.rule_engine.evaluate_signal_triggers(self.signal_agents[agent_id])
                    for trigger in triggered:
                        signal_result = {
                            "signal_id": str(uuid.uuid4()),
                            "agent_id": agent_id,
                            "agent_name": trigger["agent_name"],
                            "trigger_id": trigger["trigger_id"],
                            "priority": trigger["priority"],
                            "description": trigger["output"],
                            "timestamp": datetime.now().isoformat()
                        }
                        results["signals"].append(signal_result)
                        
                        # Update context with signal info for lead evaluation
                        # Keep the last signal agent for lead evaluation
                        self.rule_engine.update_context({
                            "signal_agent": agent_id,
                            "signal_id": signal_result["signal_id"]
                        })
        
        # Update context with signals
        if results["signals"]:
            self.rule_engine.update_context({
                "signals": results["signals"],
                "signal_count": len(results["signals"])
            })
        
        # Step 3: Execute Leads
        lead_agent_ids = []
        if "leads" in phases:
            for step in sequence:
                if "leads" in step:
                    lead_agent_ids = step["leads"]
                    break
        
        if "leads" in phases:
            for agent_id in lead_agent_ids:
                if agent_id in self.lead_agents:
                    triggered = self.rule_engine.evaluate_lead_triggers(self.lead_agents[agent_id])
                    for trigger in triggered:
                        lead_result = {
                            "lead_id": str(uuid.uuid4()),
                            "agent_id": agent_id,
                            "persona": trigger["persona"],
                            "trigger_id": trigger["trigger_id"],
                            "recommendation": trigger["recommendation"],
                            "reason": trigger["reason"],
                            "timestamp": datetime.now().isoformat()
                        }
                        results["leads"].append(lead_result)
                        
                        # Update context with lead info for action evaluation
                        self.rule_engine.update_context({
                            "lead_agent": agent_id,
                            "lead_id": trigger["trigger_id"]
                        })
        
        # Update context with leads
        if results["leads"]:
            self.rule_engine.update_context({
                "leads": results["leads"],
                "lead_count": len(results["leads"])
            })
        
        # Step 4: Execute Actions
        action_agent_ids = []
        if "actions" in phases:
            for step in sequence:
                if "actions" in step:
                    action_agent_ids = step["actions"]
                    break
        
        if "actions" in phases:
            for agent_id in action_agent_ids:
                if agent_id in self.action_agents:
                    triggered = self.rule_engine.evaluate_action_triggers(self.action_agents[agent_id])
                    for trigger in triggered:
                        action_result = {
                            "action_id": str(uuid.uuid4()),
                            "agent_id": agent_id,
                            "persona": trigger["persona"],
                            "trigger_id": trigger["trigger_id"],
                            "actions": trigger["actions"],
                            "timestamp": datetime.now().isoformat()
                        }
                        results["actions"].append(action_result)
        
        # Update context with actions
        if results["actions"]:
            self.rule_engine.update_context({
                "actions": results["actions"],
                "action_count": len(results["actions"])
            })
        
        return results

