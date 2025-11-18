#!/usr/bin/env python3
"""Test the rule-based pipeline"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.agents.graph import QuBitAgentGraph
from app.models import BusinessVertical

def test_rule_pipeline():
    """Test the rule-based pipeline"""
    print("=" * 60)
    print("Testing Rule-Based Pipeline (YAML Rules)")
    print("=" * 60)
    print()
    
    # Initialize graph
    graph = QuBitAgentGraph()
    
    # Test scenario with provider data
    scenario = """
    Provider: ABC Medical Group
    Denial Rate: 28%
    Spend per Claim: $650
    Volume: 50
    CPT Pattern: 99214/99215
    Remark Pattern: Non-covered service
    """
    
    print("Running scenario:")
    print(scenario)
    print()
    
    # Run scenario
    result = graph.run_scenario(
        vertical=BusinessVertical.PROVIDER_NETWORK,
        scenario_text=scenario,
        dry_run=True
    )
    
    # Display results
    print("=" * 60)
    print("RESULTS")
    print("=" * 60)
    print()
    
    print(f"Scenario ID: {result.scenario_id}")
    vertical = result.vertical.value if hasattr(result.vertical, 'value') else result.vertical
    print(f"Vertical: {vertical}")
    print()
    
    # Insights
    insights = result.risk_signals
    print(f"📊 Insights Generated: {len(insights)}")
    for i, insight in enumerate(insights[:5], 1):
        if isinstance(insight, dict):
            sig = insight
        else:
            sig = insight.model_dump() if hasattr(insight, 'model_dump') else insight.dict()
        print(f"  {i}. [{sig.get('severity', 'medium').upper()}] {sig.get('description', '')[:80]}...")
    print()
    
    # Signals
    signals = result.fused_signals
    print(f"🔗 Signals Generated: {len(signals)}")
    for i, signal in enumerate(signals[:5], 1):
        if isinstance(signal, dict):
            sig = signal
        else:
            sig = signal.model_dump() if hasattr(signal, 'model_dump') else signal.dict()
        print(f"  {i}. Priority {sig.get('priority', 0)} - Risk: {sig.get('risk_score', 0):.2f}")
        metadata = sig.get('metadata', {})
        if metadata.get('description'):
            print(f"     {metadata['description'][:70]}...")
    print()
    
    # Actions
    actions = result.recommended_actions
    print(f"⚡ Actions Generated: {len(actions)}")
    for i, action in enumerate(actions[:5], 1):
        if isinstance(action, dict):
            act = action
        else:
            act = action.model_dump() if hasattr(action, 'model_dump') else action.dict()
        print(f"  {i}. {act.get('action_type', 'unknown')} - {act.get('content_template', '')[:60]}...")
    print()
    
    # Execution trace
    trace = result.metadata.get("execution_trace", []) if result.metadata else []
    print(f"🔄 Execution Steps: {len(trace)}")
    for step in trace:
        print(f"  Step {step.get('step', 0)}: {step.get('agent_id', 'unknown')} ({step.get('agent_type', 'unknown')})")
    print()
    
    print("=" * 60)
    print("✅ Pipeline test completed!")
    print("=" * 60)

if __name__ == "__main__":
    test_rule_pipeline()

