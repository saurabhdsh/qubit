"""Insight Agents: Surface Risk Signals, Detect Anomalies, Reference Relevance"""

from typing import Dict, Any, List
import uuid
from ..models import RiskSignal
from ..intelligence.tools import FeatureEngineer, AnomalyDetector, RAGChain, Evaluator
from ..data_governance.storage import SecurityAudit, InMemoryCaseMemory


class SurfaceRiskSignalsAgent:
    """Surface Risk Signals agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "insight_surface_risk"
        self.evaluator = evaluator
        self.audit = audit
        self.feature_engineer = FeatureEngineer()
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Surface risk signals from scenario"""
        self.audit.log_agent_call(self.agent_id, "surface_risk", state)
        
        scenario_text = state.get("scenario_text", "")
        features = self.feature_engineer.extract_features(scenario_text, state)
        
        # Generate risk signals
        risk_signals = []
        
        # Check for high-risk keywords
        high_risk_keywords = ["fraud", "anomaly", "suspicious", "unusual", "error", "violation"]
        for keyword in high_risk_keywords:
            if keyword.lower() in scenario_text.lower():
                risk_signals.append(RiskSignal(
                    signal_id=str(uuid.uuid4()),
                    signal_type="keyword_match",
                    severity="high" if keyword in ["fraud", "violation"] else "medium",
                    description=f"Detected high-risk keyword: {keyword}",
                    confidence=0.75,
                    metadata={"keyword": keyword, "features": features}
                ))
        
        # Add feature-based signal
        if features.get("word_count", 0) > 200:
            risk_signals.append(RiskSignal(
                signal_id=str(uuid.uuid4()),
                signal_type="complexity",
                severity="medium",
                description="Complex scenario detected",
                confidence=0.6,
                metadata={"features": features}
            ))
        
        # For provider analysis: Add root cause analysis
        scenario_text = state.get("scenario_text", "")
        if "Provider:" in scenario_text or "denial" in scenario_text.lower():
            # Analyze potential root causes
            root_causes = []
            
            # Check for code change indicators
            if "code" in scenario_text.lower() or "coding" in scenario_text.lower() or "change" in scenario_text.lower():
                root_causes.append({
                    "reason": "Provider code change detected - billing codes may have been updated",
                    "confidence": 0.8,
                    "category": "billing_change"
                })
            
            # Check for system/platform changes
            if "platform" in scenario_text.lower() or "system" in scenario_text.lower():
                root_causes.append({
                    "reason": "Platform or system change may have affected claim processing",
                    "confidence": 0.75,
                    "category": "system_change"
                })
            
            # Check for policy changes
            if "policy" in scenario_text.lower() or "rule" in scenario_text.lower():
                root_causes.append({
                    "reason": "Policy or rule change may have impacted denial rates",
                    "confidence": 0.7,
                    "category": "policy_change"
                })
            
            # Add root cause signals
            for cause in root_causes:
                # Find related risk signal to attach root cause
                for signal in risk_signals:
                    if signal.signal_type in ["anomaly", "high_denial_rate", "pattern_change"]:
                        if not signal.metadata:
                            signal.metadata = {}
                        signal.metadata["root_cause"] = cause["reason"]
                        signal.metadata["root_cause_category"] = cause["category"]
                        signal.metadata["root_cause_confidence"] = cause["confidence"]
                        break
        
        state["risk_signals"] = [s.model_dump() if hasattr(s, 'model_dump') else s.dict() for s in risk_signals]
        self.evaluator.log("info", f"Surfaced {len(risk_signals)} risk signals")
        
        return state


class DetectAnomalousBehaviourAgent:
    """Detect Anomalous Behaviour agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        self.agent_id = "insight_detect_anomaly"
        self.evaluator = evaluator
        self.audit = audit
        self.anomaly_detector = AnomalyDetector()
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Detect anomalous behaviour"""
        self.audit.log_agent_call(self.agent_id, "detect_anomaly", state)
        
        scenario_text = state.get("scenario_text", "")
        risk_signals = state.get("risk_signals", [])
        
        # Parse provider data from scenario
        provider_data = {}
        if "Provider:" in scenario_text:
            # Extract provider metrics from scenario
            lines = scenario_text.split(",")
            for line in lines:
                if "Denial Rate:" in line:
                    try:
                        provider_data["denial_rate"] = float(line.split(":")[1].strip().replace("%", ""))
                    except:
                        pass
                elif "Spend per Claim:" in line:
                    try:
                        provider_data["spend_per_claim"] = float(line.split("$")[1].strip())
                    except:
                        pass
                elif "Volume:" in line:
                    try:
                        provider_data["volume"] = int(line.split(":")[1].strip().split()[0])
                    except:
                        pass
        
        # Detect anomalies in provider data
        anomalies = []
        
        # Anomaly 1: High denial rate (>15%)
        if provider_data.get("denial_rate", 0) > 15:
            anomalies.append({
                "type": "high_denial_rate",
                "severity": "high",
                "description": f"Denial rate of {provider_data['denial_rate']}% exceeds threshold of 15%",
                "confidence": 0.85,
                "metric": "denial_rate",
                "value": provider_data["denial_rate"],
                "threshold": 15
            })
        
        # Anomaly 2: Very high spend per claim (>$500)
        if provider_data.get("spend_per_claim", 0) > 500:
            anomalies.append({
                "type": "high_spend_per_claim",
                "severity": "medium",
                "description": f"Spend per claim ${provider_data['spend_per_claim']} exceeds typical range",
                "confidence": 0.75,
                "metric": "spend_per_claim",
                "value": provider_data["spend_per_claim"],
                "threshold": 500
            })
        
        # Anomaly 3: Low volume with high spend (potential fraud pattern)
        if provider_data.get("volume", 0) < 100 and provider_data.get("spend_per_claim", 0) > 400:
            anomalies.append({
                "type": "low_volume_high_spend",
                "severity": "high",
                "description": f"Low volume ({provider_data['volume']} claims) with high spend per claim (${provider_data['spend_per_claim']}) - potential fraud pattern",
                "confidence": 0.9,
                "metric": "volume_spend_ratio",
                "value": f"{provider_data['volume']} claims, ${provider_data['spend_per_claim']}/claim"
            })
        
        # Anomaly 4: Sudden change in patterns (would need historical data)
        # For now, detect based on scenario keywords
        if "sudden" in scenario_text.lower() or "change" in scenario_text.lower() or "spike" in scenario_text.lower():
            anomalies.append({
                "type": "pattern_change",
                "severity": "medium",
                "description": "Detected pattern change or spike in provider behavior",
                "confidence": 0.7,
                "metric": "pattern_analysis"
            })
        
        # Convert anomalies to risk signals
        for anomaly in anomalies:
            risk_signals.append({
                "signal_id": str(uuid.uuid4()),
                "signal_type": anomaly.get("type", "anomaly"),
                "severity": anomaly.get("severity", "medium"),
                "description": anomaly.get("description", "Anomaly detected"),
                "confidence": anomaly.get("confidence", 0.7),
                "metadata": {
                    "anomaly": anomaly,
                    "detected_by": "DetectAnomalousBehaviourAgent"
                }
            })
        
        state["risk_signals"] = risk_signals
        self.evaluator.log("info", f"Detected {len(anomalies)} anomalies in provider data")
        
        return state


class ReferenceRelevanceContextAgent:
    """Reference Relevance Context agent"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit, case_memory: InMemoryCaseMemory):
        self.agent_id = "insight_reference_relevance"
        self.evaluator = evaluator
        self.audit = audit
        self.case_memory = case_memory
        self.rag_chain = RAGChain()
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Find relevant context and references"""
        self.audit.log_agent_call(self.agent_id, "reference_relevance", state)
        
        scenario_text = state.get("scenario_text", "")
        
        # Retrieve similar cases
        similar_cases = self.case_memory.find_similar_cases(
            {"scenario": scenario_text},
            limit=3
        )
        
        # Retrieve RAG context
        context = self.rag_chain.retrieve_context(scenario_text, top_k=3)
        
        # Add relevance-based risk signal if similar cases found
        risk_signals = state.get("risk_signals", [])
        if similar_cases:
            risk_signals.append({
                "signal_id": str(uuid.uuid4()),
                "signal_type": "similar_case",
                "severity": "medium",
                "description": f"Found {len(similar_cases)} similar historical cases",
                "confidence": 0.8,
                "metadata": {
                    "similar_cases": similar_cases,
                    "context": context
                }
            })
        
        state["reference_context"] = {
            "similar_cases": similar_cases,
            "rag_context": context
        }
        self.evaluator.log("info", f"Retrieved {len(similar_cases)} similar cases and {len(context)} context items")
        
        return state

