"""Demo script to test QuBit agentic workflow"""

from app.models import BusinessVertical
from app.agents.graph import QuBitAgentGraph

def main():
    """Run a demo scenario"""
    print("=" * 60)
    print("QuBit Agentic Framework Demo")
    print("=" * 60)
    print()
    
    # Initialize the graph
    print("Initializing agent graph...")
    graph = QuBitAgentGraph()
    print("✓ Graph initialized\n")
    
    # Run a demo scenario
    vertical = BusinessVertical.PAYMENT_INTEGRITY
    scenario = "Detect suspicious payment patterns in provider claims. Multiple high-value transactions from the same provider in a short time period."
    
    print(f"Running scenario in {vertical.value.replace('_', ' ').title()} vertical...")
    print(f"Scenario: {scenario}\n")
    
    result = graph.run_scenario(
        vertical=vertical,
        scenario_text=scenario,
        dry_run=True
    )
    
    print("=" * 60)
    print("Results:")
    print("=" * 60)
    print(f"Scenario ID: {result.scenario_id}")
    print(f"Risk Signals: {len(result.risk_signals)}")
    print(f"Fused Signals: {len(result.fused_signals)}")
    print(f"Recommended Actions: {len(result.recommended_actions)}")
    print(f"\nExplanation:\n{result.explanation}\n")
    
    if result.risk_signals:
        print("\nRisk Signals:")
        for signal in result.risk_signals:
            print(f"  - {signal.signal_type}: {signal.severity} (confidence: {signal.confidence:.2f})")
    
    if result.recommended_actions:
        print("\nRecommended Actions:")
        for action in result.recommended_actions[:3]:  # Show top 3
            print(f"  - {action.action_type} via {action.channel} (priority: {action.priority})")
    
    print("\n" + "=" * 60)
    print("Demo completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()

