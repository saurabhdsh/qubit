"""Signal Agents: Fusion, Prioritization, Cohorting, Policy Checks"""

from typing import Dict, Any, List
import uuid
from ..models import FusedSignal
from ..intelligence.tools import Evaluator, RuleEngine
from ..data_governance.storage import SecurityAudit


class SignalFusionPrioritizationAgent:
    """Signal Fusion & Prioritisation agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "signal_fusion_prioritize"
        self.evaluator = evaluator
        self.audit = audit
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Fuse and prioritize signals"""
        self.audit.log_agent_call(self.agent_id, "fuse_prioritize", state)
        
        risk_signals = state.get("risk_signals", [])
        
        # Group signals by type
        signals_by_type: Dict[str, List[Dict[str, Any]]] = {}
        for signal in risk_signals:
            sig_type = signal.get("signal_type", "unknown")
            if sig_type not in signals_by_type:
                signals_by_type[sig_type] = []
            signals_by_type[sig_type].append(signal)
        
        # Create fused signals
        fused_signals = []
        priority = 1
        
        for sig_type, signals in signals_by_type.items():
            # Calculate aggregate risk score
            total_confidence = sum(s.get("confidence", 0.5) for s in signals)
            avg_confidence = total_confidence / len(signals) if signals else 0.5
            
            # Determine severity
            max_severity = max(
                (self._severity_to_num(s.get("severity", "low")) for s in signals),
                default=1
            )
            
            fused_signal = FusedSignal(
                signal_id=str(uuid.uuid4()),
                priority=priority,
                risk_score=avg_confidence,
                source_signals=[s.get("signal_id") for s in signals],
                metadata={
                    "signal_type": sig_type,
                    "signal_count": len(signals),
                    "max_severity": self._num_to_severity(max_severity)
                }
            )
            fused_signals.append(fused_signal)
            priority += 1
        
        # Sort by risk score descending
        fused_signals.sort(key=lambda x: x.risk_score, reverse=True)
        # Reassign priorities
        for i, signal in enumerate(fused_signals, 1):
            signal.priority = i
        
        state["fused_signals"] = [s.model_dump() if hasattr(s, 'model_dump') else s.dict() for s in fused_signals]
        self.evaluator.log("info", f"Fused {len(risk_signals)} signals into {len(fused_signals)} fused signals")
        
        return state
    
    def _severity_to_num(self, severity: str) -> int:
        """Convert severity to number for comparison"""
        mapping = {"low": 1, "medium": 2, "high": 3, "critical": 4}
        return mapping.get(severity.lower(), 1)
    
    def _num_to_severity(self, num: int) -> str:
        """Convert number back to severity"""
        mapping = {1: "low", 2: "medium", 3: "high", 4: "critical"}
        return mapping.get(num, "low")


class CohortingSimulationAgent:
    """Cohorting & Simulation agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "signal_cohorting_simulation"
        self.evaluator = evaluator
        self.audit = audit
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Perform cohorting and simulation"""
        self.audit.log_agent_call(self.agent_id, "cohort_simulate", state)
        
        fused_signals = state.get("fused_signals", [])
        vertical = state.get("vertical", "")
        
        # Assign cohort IDs based on vertical and signal types
        cohort_id = f"cohort_{vertical}_{len(fused_signals)}"
        
        for signal in fused_signals:
            signal["cohort_id"] = cohort_id
        
        # TODO: Run simulations
        # Stub: add simulation results to metadata
        state["cohort_id"] = cohort_id
        self.evaluator.log("info", f"Assigned cohort {cohort_id}")
        
        return state


class PolicyChecksSLAAgent:
    """Policy Checks & SLA / Gates agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "signal_policy_checks_sla"
        self.evaluator = evaluator
        self.audit = audit
        self.rule_engine = RuleEngine()
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Perform policy checks and SLA validation"""
        self.audit.log_agent_call(self.agent_id, "policy_checks_sla", state)
        
        fused_signals = state.get("fused_signals", [])
        vertical = state.get("vertical", "")
        
        # Evaluate rules
        context = {
            "vertical": vertical,
            "signal_count": len(fused_signals),
            "max_risk": max((s.get("risk_score", 0) for s in fused_signals), default=0)
        }
        matched_rules = self.rule_engine.evaluate(context)
        
        # Add policy checks to signals
        for signal in fused_signals:
            signal["policy_checks"] = [r["rule_id"] for r in matched_rules]
            signal["sla_status"] = "compliant" if signal.get("risk_score", 0) < 0.7 else "review_required"
        
        state["policy_checks"] = matched_rules
        self.evaluator.log("info", f"Performed {len(matched_rules)} policy checks")
        
        return state

