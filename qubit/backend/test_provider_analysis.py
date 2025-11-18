"""Test script to validate Provider Analysis integration"""

import requests
import json
from typing import Dict, Any

API_BASE_URL = "http://localhost:8000"

def test_provider_analysis(provider_data: Dict[str, Any]) -> None:
    """Test provider analysis endpoint"""
    print("=" * 60)
    print("Testing Provider Analysis Integration")
    print("=" * 60)
    print()
    
    print(f"Provider Data: {json.dumps(provider_data, indent=2)}")
    print()
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/provider-analysis/analyze",
            json=provider_data,
            timeout=30
        )
        response.raise_for_status()
        result = response.json()
        
        print("✅ Analysis Successful!")
        print()
        
        # Display Anomalies (Signal Agents)
        anomalies = result.get("anomalies", [])
        print(f"📊 Anomalies Detected by Signal Agents: {len(anomalies)}")
        for i, anomaly in enumerate(anomalies, 1):
            print(f"  {i}. [{anomaly['severity'].upper()}] {anomaly['description']}")
            print(f"     Confidence: {anomaly['confidence']:.0%}, Type: {anomaly['type']}")
        print()
        
        # Display Root Causes (Insight Agents)
        reasons = result.get("reasons", [])
        print(f"💡 Root Causes Identified by Insight Agents: {len(reasons)}")
        for i, reason in enumerate(reasons, 1):
            print(f"  {i}. {reason['reason']}")
            print(f"     Explained by: {reason['explained_by']}")
        print()
        
        # Display Actions (Action Agents)
        actions = result.get("actions", [])
        print(f"⚡ Actions Recommended by Action Agents: {len(actions)}")
        for i, action in enumerate(actions, 1):
            print(f"  {i}. {action['description']}")
            print(f"     Channel: {action['channel']}, Tool: {action['tool']}, Priority: {action['priority']}")
            if action.get('estimated_impact'):
                print(f"     Impact: {action['estimated_impact']}")
        print()
        
        # Display Execution Trace
        trace = result.get("execution_trace", [])
        print(f"🔄 Agent Execution Flow: {len(trace)} steps")
        for step in trace:
            outputs = []
            if step.get("signals_extracted", 0) > 0:
                outputs.append(f"{step['signals_extracted']} signal(s)")
            if step.get("fused_signals", 0) > 0:
                outputs.append(f"{step['fused_signals']} fused signal(s)")
            if step.get("actions_generated", 0) > 0:
                outputs.append(f"{step['actions_generated']} action(s)")
            
            output_str = ", ".join(outputs) if outputs else "Processing..."
            print(f"  Step {step['step']}: {step['agent_id']} ({step['agent_type']}) - {output_str}")
        print()
        
        print("=" * 60)
        print("✅ All Tests Passed!")
        print("=" * 60)
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        print("\nMake sure the backend is running:")
        print("  cd qubit/backend")
        print("  source venv/bin/activate")
        print("  python run_server.py")
        return False
    
    return True


if __name__ == "__main__":
    # Test Case 1: High Denial Rate Provider
    print("\n🧪 Test Case 1: High Denial Rate Provider\n")
    test_provider_analysis({
        "name": "High Denial Provider",
        "denial_rate": 25.5,
        "spend_per_claim": 400,
        "volume": 1000,
        "digital_maturity": "Low",
        "platform": "TOPS"
    })
    
    print("\n" + "=" * 60 + "\n")
    
    # Test Case 2: Fraud Pattern Provider
    print("\n🧪 Test Case 2: Potential Fraud Pattern\n")
    test_provider_analysis({
        "name": "Suspicious Provider",
        "denial_rate": 12.0,
        "spend_per_claim": 550,
        "volume": 45,  # Low volume
        "digital_maturity": "Low",
        "platform": "TOPS"
    })
    
    print("\n" + "=" * 60 + "\n")
    
    # Test Case 3: High Spend Provider
    print("\n🧪 Test Case 3: High Spend Provider\n")
    test_provider_analysis({
        "name": "High Spend Provider",
        "denial_rate": 10.0,
        "spend_per_claim": 650,  # High spend
        "volume": 500,
        "digital_maturity": "Medium",
        "platform": "Cosmos"
    })

