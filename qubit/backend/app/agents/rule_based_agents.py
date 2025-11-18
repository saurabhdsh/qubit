"""Rule-Based Agents using YAML rules"""

from typing import Dict, Any, List, Optional
from ..rules.flow_executor import FlowExecutor
from ..intelligence.ml_models import AnomalyDetectorML
from ..intelligence.tools import Evaluator
from ..data_governance.storage import SecurityAudit
import uuid


class RuleBasedInsightAgent:
    """Insight Agent using YAML rules"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit, rule_file: Optional[str] = None):
        """Initialize rule-based insight agent"""
        self.agent_id = "rule_based_insight"
        self.evaluator = evaluator
        self.audit = audit
        self.flow_executor = FlowExecutor(rule_file)
        self.anomaly_detector = AnomalyDetectorML()
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute rule-based insights"""
        self.audit.log_agent_call(self.agent_id, "rule_based_insight", state)
        
        # Extract context from state
        scenario_text = state.get("scenario_text", "")
        context = self._extract_context_from_scenario(scenario_text, state)
        
        # Run ML anomaly detection
        anomaly_flags = self.anomaly_detector.detect_anomalies(context)
        context.update(anomaly_flags)
        
        # Execute flow to get insights
        flow_results = self.flow_executor.execute_flow(context, flow_id="default_flow")
        
        # Convert insights to risk signals
        risk_signals = state.get("risk_signals", [])
        
        for insight in flow_results.get("insights", []):
            from ..models import RiskSignal
            
            risk_signals.append(RiskSignal(
                signal_id=insight["insight_id"],
                signal_type="insight",
                severity=insight["severity"],
                description=insight["description"],
                confidence=0.8 if insight["severity"] == "high" else 0.6,
                metadata={
                    "agent_id": insight["agent_id"],
                    "agent_name": insight["agent_name"],
                    "trigger_id": insight["trigger_id"],
                    "rule_based": True
                }
            ))
        
        state["risk_signals"] = [s.model_dump() if hasattr(s, 'model_dump') else s.dict() for s in risk_signals]
        state["rule_flow_results"] = flow_results
        
        self.evaluator.log("info", f"Generated {len(flow_results.get('insights', []))} rule-based insights")
        
        return state
    
    def _extract_context_from_scenario(self, scenario_text: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Extract context from scenario text"""
        context = {}
        
        # Parse provider data
        if "Provider:" in scenario_text:
            # Split by lines or commas
            parts = scenario_text.replace("\n", ",").split(",")
            for part in parts:
                part = part.strip()
                if "Denial Rate:" in part:
                    try:
                        denial_rate = float(part.split(":")[1].strip().replace("%", ""))
                        context["denial_rate"] = denial_rate
                        # Calculate change (assume current is the rate, estimate change)
                        context["denial_rate_change_pct"] = denial_rate - 10  # Estimate baseline as 10%
                    except:
                        pass
                elif "Spend per Claim:" in part or "Spend:" in part:
                    try:
                        value = part.split("$")[1].strip() if "$" in part else part.split(":")[1].strip()
                        spend = float(value)
                        context["spend_per_claim"] = spend
                        # Calculate change (estimate based on spend)
                        context["med_spend_change_pct"] = (spend - 300) / 300 * 100  # Estimate baseline as $300
                    except:
                        pass
                elif "Volume:" in part:
                    try:
                        context["volume"] = int(part.split(":")[1].strip().split()[0])
                    except:
                        pass
                elif "CPT Pattern:" in part or "CPT:" in part:
                    try:
                        cpt = part.split(":")[1].strip()
                        context["cpt_pattern"] = cpt
                    except:
                        pass
                elif "Remark Pattern:" in part or "Remark:" in part:
                    try:
                        remark = part.split(":")[1].strip()
                        context["remark_pattern"] = remark
                    except:
                        pass
        
        # Set defaults for rule evaluation (ensure all required fields exist)
        context.setdefault("med_spend_change_pct", 0.0)
        context.setdefault("denial_rate_change_pct", 0.0)
        context.setdefault("business_category", "Payment Integrity")
        context.setdefault("cpt_pattern", "99214/99215")
        context.setdefault("remark_pattern", "Non-covered service")
        context.setdefault("provider_tin", "UNKNOWN")
        context.setdefault("signal_impact_med_spend_dollars", 0)
        context.setdefault("forecasted_med_spend_change_pct", 0.0)
        context.setdefault("target_budget_change_pct", 5.0)
        context.setdefault("anomaly_summary", "Anomalies detected")
        context.setdefault("signal_summary", "Signals generated")
        context.setdefault("anomaly_med_spend_flag", False)
        context.setdefault("anomaly_denial_flag", False)
        
        return context


class RuleBasedSignalAgent:
    """Signal Agent using YAML rules"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit, rule_file: Optional[str] = None):
        """Initialize rule-based signal agent"""
        self.agent_id = "rule_based_signal"
        self.evaluator = evaluator
        self.audit = audit
        self.flow_executor = FlowExecutor(rule_file)
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute rule-based signals"""
        self.audit.log_agent_call(self.agent_id, "rule_based_signal", state)
        
        # Get context from previous insights
        context = state.get("rule_context", {})
        
        # Execute flow to get signals (signals phase, context has insights from previous step)
        flow_results = self.flow_executor.execute_flow(context, flow_id="default_flow", phases=["insights", "signals"])
        
        # Store flow results
        state["rule_flow_results"] = flow_results
        
        # Convert signals to fused signals
        fused_signals = state.get("fused_signals", [])
        
        for signal in flow_results.get("signals", []):
            from ..models import FusedSignal
            
            # Map priority to risk score
            priority_map = {"high": 0.9, "medium": 0.6, "low": 0.3}
            risk_score = priority_map.get(signal["priority"], 0.5)
            
            fused_signals.append(FusedSignal(
                signal_id=signal["signal_id"],
                priority=1 if signal["priority"] == "high" else (2 if signal["priority"] == "medium" else 3),
                risk_score=risk_score,
                source_signals=[signal["signal_id"]],
                metadata={
                    "agent_id": signal["agent_id"],
                    "agent_name": signal["agent_name"],
                    "trigger_id": signal["trigger_id"],
                    "description": signal["description"],
                    "rule_based": True
                }
            ))
        
        state["fused_signals"] = [s.model_dump() if hasattr(s, 'model_dump') else s.dict() for s in fused_signals]
        
        self.evaluator.log("info", f"Generated {len(flow_results.get('signals', []))} rule-based signals")
        
        return state


class RuleBasedActionAgent:
    """Action Agent using YAML rules"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit, rule_file: Optional[str] = None):
        """Initialize rule-based action agent"""
        self.agent_id = "rule_based_action"
        self.evaluator = evaluator
        self.audit = audit
        self.flow_executor = FlowExecutor(rule_file)
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute rule-based actions"""
        self.audit.log_agent_call(self.agent_id, "rule_based_action", state)
        
        # Get context and flow results
        context = state.get("rule_context", {})
        flow_results = state.get("rule_flow_results", {})
        
        # Update context with leads from previous step
        leads = flow_results.get("leads", [])
        if leads:
            for lead in leads:
                context["lead_agent"] = lead.get("agent_id")
                context["lead_id"] = lead.get("trigger_id")
                break
        
        # Execute flow to get leads and actions (all remaining phases)
        if not flow_results.get("leads") or not flow_results.get("actions"):
            flow_results = self.flow_executor.execute_flow(context, flow_id="default_flow", phases=["insights", "signals", "leads", "actions"])
            state["rule_flow_results"] = flow_results
        
        # Convert actions to recommended actions
        recommended_actions = state.get("recommended_actions", [])
        
        # Process action groups
        for action_group in flow_results.get("actions", []):
            # action_group is a dict with "actions" list
            action_items = action_group.get("actions", [])
            for action_item in action_items:
                from ..models import RecommendedAction
                
                recommended_actions.append(RecommendedAction(
                    action_id=str(uuid.uuid4()),
                    action_type=action_item.get("type", "unknown"),
                    channel=action_group.get("persona", "standard_workflow"),
                    tool=action_item.get("target_system", "workflow_engine"),
                    content_template=action_item.get("payload", ""),
                    parameters={
                        "persona": action_group.get("persona"),
                        "agent_id": action_group.get("agent_id")
                    },
                    priority=1 if "high" in action_item.get("type", "").lower() else 2,
                    estimated_impact="high" if action_group.get("persona") == "Program Integrity Team" else "medium",
                    metadata={
                        "rule_based": True,
                        "action_group": action_group.get("agent_id")
                    }
                ))
        
        state["recommended_actions"] = [a.model_dump() if hasattr(a, 'model_dump') else a.dict() for a in recommended_actions]
        
        self.evaluator.log("info", f"Generated {len(flow_results.get('actions', []))} rule-based action groups")
        
        return state

