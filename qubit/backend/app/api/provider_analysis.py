"""Provider Proforma Analysis endpoints using QuBit agentic workflow"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List, Optional
from ..models import BusinessVertical
from ..agents.graph import QuBitAgentGraph
from datetime import datetime

router = APIRouter(prefix="/api/provider-analysis", tags=["provider-analysis"])

# Initialize agent graph
agent_graph = QuBitAgentGraph()


def analyze_provider_data(provider_data: Dict[str, Any]) -> str:
    """Convert provider data to scenario text for analysis"""
    scenario_parts = []
    
    # Add provider name
    if provider_data.get("name"):
        scenario_parts.append(f"Provider: {provider_data['name']}")
    
    # Add key metrics
    if provider_data.get("denial_rate"):
        scenario_parts.append(f"Denial Rate: {provider_data['denial_rate']}%")
    
    if provider_data.get("spend_per_claim"):
        scenario_parts.append(f"Spend per Claim: ${provider_data['spend_per_claim']}")
    
    if provider_data.get("volume"):
        scenario_parts.append(f"Volume: {provider_data['volume']} claims")
    
    if provider_data.get("digital_maturity"):
        scenario_parts.append(f"Digital Maturity: {provider_data['digital_maturity']}")
    
    if provider_data.get("platform"):
        scenario_parts.append(f"Platform: {provider_data['platform']}")
    
    # Add opportunity if significant
    if provider_data.get("opportunity") and provider_data['opportunity'] > 0:
        opp_m = provider_data['opportunity'] / 1000000
        scenario_parts.append(f"Opportunity: ${opp_m:.2f}M")
    
    # Build scenario text
    scenario = "Analyze provider performance data: " + ", ".join(scenario_parts)
    
    # Add anomaly detection context
    scenario += ". Detect anomalies in denial rates, spend patterns, and performance metrics. "
    scenario += "Identify root causes for any deviations from expected patterns."
    
    return scenario


@router.post("/analyze")
async def analyze_provider(
    provider_data: Dict[str, Any],
    vertical: Optional[str] = "provider_network",
    dry_run: bool = False
):
    """Analyze provider proforma data using QuBit agentic workflow"""
    try:
        # Convert provider data to scenario
        scenario_text = analyze_provider_data(provider_data)
        
        # Determine vertical
        try:
            vertical_enum = BusinessVertical(vertical.lower())
        except ValueError:
            vertical_enum = BusinessVertical.PROVIDER_NETWORK
        
        # Run agentic workflow
        result = agent_graph.run_scenario(
            vertical=vertical_enum,
            scenario_text=scenario_text,
            dry_run=dry_run
        )
        
        # Extract anomalies (from risk signals)
        anomalies = []
        for signal in result.risk_signals:
            # Handle both dict and RiskSignal object
            if isinstance(signal, dict):
                signal_dict = signal
            else:
                signal_dict = signal.model_dump() if hasattr(signal, 'model_dump') else signal.dict() if hasattr(signal, 'dict') else {}
            
            anomalies.append({
                "anomaly_id": signal_dict.get("signal_id", ""),
                "type": signal_dict.get("signal_type", ""),
                "severity": signal_dict.get("severity", "medium"),
                "description": signal_dict.get("description", "Anomaly detected"),
                "confidence": signal_dict.get("confidence", 0.5),
                "detected_by": "Signal Agents"
            })
        
        # Extract reasons (from insight agents - explanation in signals)
        reasons = []
        scenario_text_lower = scenario_text.lower()
        
        for signal in result.risk_signals:
            # Handle both dict and RiskSignal object
            if isinstance(signal, dict):
                signal_dict = signal
            else:
                signal_dict = signal.model_dump() if hasattr(signal, 'model_dump') else signal.dict() if hasattr(signal, 'dict') else {}
            
            # Check metadata for root cause
            metadata = signal_dict.get("metadata", {}) or {}
            root_cause = metadata.get("root_cause") or metadata.get("reason")
            
            # If no root cause in metadata, infer from scenario context or anomaly type
            if not root_cause:
                anomaly_type = signal_dict.get("type", "")
                description_lower = signal_dict.get("description", "").lower()
                
                # First, check anomaly type for specific patterns (check most specific first)
                if anomaly_type == "low_volume_high_spend" or ("fraud" in description_lower) or ("low volume" in description_lower and "high spend" in description_lower):
                    root_cause = "Low volume with high spend pattern may indicate fraud, coding manipulation, or billing errors"
                elif anomaly_type == "high_denial_rate" or ("denial" in description_lower and "rate" in description_lower):
                    # Check for code change indicators in scenario
                    if "code" in scenario_text_lower or "coding" in scenario_text_lower or "change" in scenario_text_lower:
                        root_cause = "Provider code change detected - billing codes may have been updated, causing increased denials"
                    else:
                        root_cause = "High denial rate may indicate billing code changes, claim submission errors, or policy updates"
                elif anomaly_type == "high_spend_per_claim" or ("spend" in description_lower and "claim" in description_lower and "high" in description_lower):
                    root_cause = "High spend per claim may indicate coding changes, procedure mix shifts, or pricing updates"
                elif anomaly_type == "pattern_change":
                    root_cause = "Pattern change detected - may indicate system updates, policy changes, or provider behavior shifts"
                # Check for system/platform changes in scenario
                elif "platform" in scenario_text_lower or "system" in scenario_text_lower:
                    root_cause = "Platform or system change may have affected claim processing"
                # Check for policy changes in scenario
                elif "policy" in scenario_text_lower or "rule" in scenario_text_lower:
                    root_cause = "Policy or rule change may have impacted denial rates"
                else:
                    # Generic root cause for any anomaly
                    root_cause = "Anomaly detected - may be due to code changes, system updates, policy changes, or data quality issues"
            
            # Always add a reason for each anomaly
            if root_cause:
                reasons.append({
                    "anomaly_id": signal_dict.get("signal_id", ""),
                    "reason": root_cause,
                    "explained_by": "Insight Agents"
                })
        
        # Extract actions (from recommended actions)
        actions = []
        for action in result.recommended_actions:
            # Handle both dict and RecommendedAction object
            if isinstance(action, dict):
                action_dict = action
            else:
                action_dict = action.model_dump() if hasattr(action, 'model_dump') else action.dict() if hasattr(action, 'dict') else {}
            
            # Build description from available fields
            description_parts = []
            if action_dict.get("action_type"):
                description_parts.append(f"Action: {action_dict['action_type']}")
            if action_dict.get("content_template"):
                description_parts.append(action_dict["content_template"])
            if not description_parts:
                description_parts.append("Recommended action based on detected anomalies")
            
            actions.append({
                "action_id": action_dict.get("action_id", ""),
                "type": action_dict.get("action_type", ""),
                "description": " ".join(description_parts),
                "channel": action_dict.get("channel", ""),
                "tool": action_dict.get("tool", ""),
                "priority": action_dict.get("priority", 0),
                "estimated_impact": action_dict.get("estimated_impact"),
                "generated_by": "Action Agents"
            })
        
        # Get execution trace
        execution_trace = result.metadata.get("execution_trace", []) if result.metadata else []
        
        return {
            "analysis_id": result.scenario_id,
            "provider_name": provider_data.get("name", "Unknown"),
            "timestamp": result.timestamp.isoformat() if isinstance(result.timestamp, datetime) else str(result.timestamp),
            "anomalies": anomalies,
            "reasons": reasons,
            "actions": actions,
            "execution_trace": execution_trace,
            "summary": result.explanation,
            "dry_run": dry_run
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing provider: {str(e)}")


@router.post("/analyze-batch")
async def analyze_providers_batch(
    providers: List[Dict[str, Any]],
    vertical: Optional[str] = "provider_network",
    dry_run: bool = False
):
    """Analyze multiple providers in batch"""
    results = []
    
    for provider in providers:
        try:
            analysis = await analyze_provider(provider, vertical, dry_run)
            results.append(analysis)
        except Exception as e:
            results.append({
                "provider_name": provider.get("name", "Unknown"),
                "error": str(e)
            })
    
    return {
        "total_providers": len(providers),
        "analyzed": len([r for r in results if "error" not in r]),
        "errors": len([r for r in results if "error" in r]),
        "results": results
    }

