#!/usr/bin/env python3
"""Test QuBit with Apache Spark data"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.data_sources.spark_setup import SparkDataLoader
from app.data_sources.connectors import SparkConnector
from app.agents.graph import QuBitAgentGraph
from app.models import BusinessVertical
import argparse


def main():
    parser = argparse.ArgumentParser(description="Test QuBit with Apache Spark")
    parser.add_argument("--table-name", "-t", default="qubit_data", help="Spark table name (default: qubit_data)")
    parser.add_argument("--master", "-m", default="local[*]", help="Spark master URL (default: local[*])")
    parser.add_argument("--vertical", "-v", default="provider_network", help="Business vertical (default: provider_network)")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("QuBit - Apache Spark Integration Test")
    print("=" * 60)
    print()
    
    # Initialize Spark loader
    print("1. Initializing Spark...")
    loader = SparkDataLoader(master=args.master, app_name="QuBit-Test")
    if not loader.initialize_spark():
        print("✗ Failed to initialize Spark")
        return 1
    
    # Check if table exists
    print(f"\n2. Checking table '{args.table_name}'...")
    tables = loader.list_tables()
    if args.table_name not in tables:
        print(f"✗ Table '{args.table_name}' not found!")
        print(f"  Available tables: {', '.join(tables) if tables else 'None'}")
        print(f"  Load data first with: python scripts/load_csv_to_spark.py <csv_file> -t {args.table_name}")
        loader.stop()
        return 1
    
    # Get table schema
    schema = loader.get_table_schema(args.table_name)
    if schema:
        print(f"✓ Table found: {schema['row_count']:,} rows, {len(schema['columns'])} columns")
        print(f"  Columns: {', '.join([col['name'] for col in schema['columns'][:5]])}...")
    
    # Query sample data
    print(f"\n3. Loading sample data from '{args.table_name}'...")
    sample_df = loader.query_table(args.table_name, limit=10)
    if sample_df is None:
        print("✗ Failed to query table")
        loader.stop()
        return 1
    
    print(f"✓ Loaded {len(sample_df)} sample rows")
    print("\nSample data:")
    print(sample_df.head().to_string())
    
    # Create Spark connector for QuBit
    print(f"\n4. Creating QuBit Spark connector...")
    spark_connector = SparkConnector()
    spark_config = {
        "master": args.master,
        "app_name": "QuBit"
    }
    
    # Reuse existing Spark session if possible
    # For now, we'll create a new connection
    if spark_connector.connect(spark_config):
        print("✓ Spark connector ready")
    else:
        print("⚠ Spark connector configured (PySpark may not be installed)")
    
    # Run QuBit analysis
    print(f"\n5. Running QuBit analysis on '{args.table_name}'...")
    
    try:
        vertical_enum = BusinessVertical(args.vertical.lower())
    except ValueError:
        print(f"✗ Invalid vertical: {args.vertical}")
        print(f"  Valid options: {', '.join([v.value for v in BusinessVertical])}")
        loader.stop()
        return 1
    
    # Create scenario from data summary
    scenario_text = f"""
    Analyzing Apache Spark table '{args.table_name}':
    - Rows: {schema['row_count']:,}
    - Columns: {len(schema['columns'])}
    - Column names: {', '.join([col['name'] for col in schema['columns'][:10]])}
    
    Sample data shows provider performance metrics. Detect anomalies in denial rates,
    spend patterns, and performance metrics. Identify root causes for any deviations.
    """
    
    print(f"\n6. Executing QuBit agentic workflow...")
    print(f"   Vertical: {vertical_enum.value}")
    print(f"   Scenario: Analyzing Spark table data")
    
    agent_graph = QuBitAgentGraph()
    result = agent_graph.run_scenario(
        vertical=vertical_enum,
        scenario_text=scenario_text.strip(),
        dry_run=True
    )
    
    # Display results
    print("\n" + "=" * 60)
    print("QuBit Analysis Results")
    print("=" * 60)
    print()
    
    print(f"Scenario ID: {result.scenario_id}")
    print(f"Vertical: {result.vertical.value}")
    print(f"Timestamp: {result.timestamp}")
    print()
    
    # Risk Signals
    risk_signals = result.risk_signals
    if risk_signals:
        print(f"📊 Risk Signals Detected: {len(risk_signals)}")
        for i, signal in enumerate(risk_signals[:5], 1):
            if isinstance(signal, dict):
                sig = signal
            else:
                sig = signal.model_dump() if hasattr(signal, 'model_dump') else signal.dict()
            print(f"  {i}. [{sig.get('severity', 'medium').upper()}] {sig.get('signal_type', 'unknown')}")
            print(f"     {sig.get('description', '')[:60]}...")
        print()
    
    # Fused Signals
    fused_signals = result.fused_signals
    if fused_signals:
        print(f"🔗 Fused Signals: {len(fused_signals)}")
        for i, signal in enumerate(fused_signals[:3], 1):
            if isinstance(signal, dict):
                sig = signal
            else:
                sig = signal.model_dump() if hasattr(signal, 'model_dump') else signal.dict()
            print(f"  {i}. Priority {sig.get('priority', 0)} - Risk Score: {sig.get('risk_score', 0):.2f}")
        print()
    
    # Recommended Actions
    actions = result.recommended_actions
    if actions:
        print(f"⚡ Recommended Actions: {len(actions)}")
        for i, action in enumerate(actions[:3], 1):
            if isinstance(action, dict):
                act = action
            else:
                act = action.model_dump() if hasattr(action, 'model_dump') else action.dict()
            print(f"  {i}. {act.get('action_type', 'unknown')} - {act.get('content_template', '')[:50]}...")
        print()
    
    print("=" * 60)
    print("✓ QuBit analysis completed successfully!")
    print("=" * 60)
    
    # Cleanup
    loader.stop()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

